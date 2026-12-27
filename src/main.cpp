#include <Arduino.h>
#include <Wire.h>
#include <SPI.h>
#include <GxEPD2_BW.h>
#include <esp_sleep.h>

// Adafruit ItsyBitsy ESP32 (original), physical GPIO numbers.
constexpr int cell=37, beacon=13;
constexpr int period=300;
GxEPD2_BW<GxEPD2_213_B74,250> epd(GxEPD2_213_B74(32,33,14,25));
RTC_DATA_ATTR uint8_t powerBars[60]={}, lightDots[60]={};
constexpr float batteryScale=2.0f;

float volts(int pin,float scale){
  analogReadMilliVolts(pin);
  delay(3);
  uint32_t sum=0;
  for(int n=0;n<64;n++){
    sum+=analogReadMilliVolts(pin);
    delayMicroseconds(400);
  }
  return sum*scale/64000.f;
}

// AHT20 single measurement with bounded wait and CRC-8.
bool climate(float& t,float& h){
  delay(45);
  const uint8_t init[]={0xbe,8,0}, measure[]={0xac,0x33,0};
  for(auto cmd:{init,measure}){
    Wire.beginTransmission(0x38);
    Wire.write(cmd,3);
    if(Wire.endTransmission())return false;
    delay(cmd==init?15:100);
  }
  uint8_t b[7],crc=255;
  if(Wire.requestFrom(uint8_t(0x38),uint8_t(7))!=7)return false;
  for(int i=0;i<7;i++){
    b[i]=Wire.read();
    if(i<6){
      crc^=b[i];
      for(int j=0;j<8;j++)crc=(crc<<1)^((crc&128)?0x31:0);
    }
  }
  if(crc!=b[6] || (b[0]&0x88)!=8)return false;
  h=((b[1]<<12)|(b[2]<<4)|(b[3]>>4))*100.f/1048576;
  t=(((b[3]&15)<<16)|(b[4]<<8)|b[5])*200.f/1048576-50;
  return true;
}

#include <BLEDevice.h>
#include <WiFi.h>
#include <WiFiUdp.h>
#if __has_include("local.h")
#include "local.h"
#else
const char *ssid="", *password="";
IPAddress receiver(0,0,0,0);
#endif

bool sendByte(uint8_t addr,uint8_t v){
  Wire.beginTransmission(addr);
  Wire.write(v);
  return Wire.endTransmission()==0;
}
bool readPair(uint8_t addr,uint16_t &v){
  if(Wire.requestFrom(addr,uint8_t(2))!=2)return false;
  v=(Wire.read()<<8);
  v|=Wire.read();
  return true;
}
bool inaConfig(uint16_t word){
  Wire.beginTransmission(0x40);
  Wire.write(0);
  Wire.write(word>>8);
  Wire.write(word&255);
  return Wire.endTransmission()==0;
}
bool reg(uint8_t index,uint16_t &value){
  return sendByte(0x40,index)&&readPair(0x40,value);
}
// INA260 signed current × bus voltage. One-shot, 16 averages, 1.1 ms each.
int harvest(){
  uint16_t status,i,v;
  if(!inaConfig(0x6523))return -1;
  delay(60);
  if(!reg(6,status)||!(status&8)||!reg(1,i)||!reg(2,v))return -1;
  Serial.printf("Solar %.3f V %.2f mA\n",v*.00125,int16_t(i)*1.25);
  return max(0,int(lroundf(int16_t(i)*1.25f*v*.00125f)));
}
// BH1750 one-shot high resolution with MTreg 32 for sunlight.
int light(){
  uint16_t raw;
  if(!sendByte(0x23,1)||!sendByte(0x23,0x41)||
     !sendByte(0x23,0x60)||!sendByte(0x23,0x20))return -1;
  delay(100);
  if(!readPair(0x23,raw)||raw==65535)return -1;
  return lroundf(raw*69.f/(32*1.2f));
}

struct __attribute__((packed)) Sample {
  uint8_t version,percent;
  int16_t centiC;
  uint16_t mW;
  int32_t lux;
};
static_assert(sizeof(Sample)==10,"BLE payload size");
void transmit(const Sample &s){
  BLEDevice::init("Micro-Sat");
  BLEAdvertisementData ad;
  ad.setFlags(0x06);
  ad.setServiceData(BLEUUID("478145da-2a19-4df7-8fd5-579b61033fb2"),
                    std::string(reinterpret_cast<const char*>(&s),sizeof(s)));
  auto adv=BLEDevice::getAdvertising();
  adv->setAdvertisementType(ADV_TYPE_NONCONN_IND);
  adv->setScanResponse(false);
  adv->setMinInterval(160);
  adv->setMaxInterval(192);
  adv->setAdvertisementData(ad);
  delay(50);
  adv->start();
  delay(2400);
  adv->stop();
  BLEDevice::deinit(true);
  if(!ssid[0])return;
  WiFi.persistent(false);
  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid,password);
  for(int n=0;n<80 && WiFi.status()!=WL_CONNECTED;n++)delay(100);
  if(WiFi.status()==WL_CONNECTED){
    WiFiUDP udp;
    if(udp.beginPacket(receiver,4210)){
      udp.printf("{\"version\":2,\"battery\":%u,\"centiC\":%d,\"mW\":%d,\"lux\":%ld}",
                 s.percent,s.centiC,s.mW==65535?-1:int(s.mW),long(s.lux));
      udp.endPacket();
      delay(150);
    }
  }
  WiFi.mode(WIFI_OFF);
}
void appendPoint(uint8_t *a,int value,int top){
  memmove(a,a+1,59);
  // Zero means absent. 1..28 map a logarithmic range including darkness.
  a[59]=value<0?0:1+min(27,int(roundf(27*log1pf(value)/log1pf(top))));
}
void sleepFor(uint32_t seconds){
  esp_sleep_enable_timer_wakeup(seconds*1000000ULL);
  esp_deep_sleep_start();
}
void setup(){
  pinMode(2,OUTPUT);digitalWrite(2,LOW);
  pinMode(beacon,OUTPUT);digitalWrite(beacon,LOW);
  Serial.begin(115200);
  analogSetAttenuation(ADC_11db);
  float bat=volts(cell,batteryScale);
  Serial.printf("BAT %.2f V\n",bat);
  Wire.begin(15,27,100000);
  Wire.setTimeOut(40);
  inaConfig(0x6120); // power down even on low-cell boot
  if(bat<3.60f){ Serial.flush();sleepFor(1800); }
  float t=0,h=0;
  bool valid=climate(t,h);
  int mw=harvest(),lx=light();
  int pct=constrain(int(roundf((bat-3.5f)*100/0.7f)),0,100);
  Serial.printf("%d mW  %d lx  %d%%\n",mw,lx,pct);
  appendPoint(powerBars,mw,2500);
  appendPoint(lightDots,lx,120000);
  for(int n=0;n<2;n++){
    digitalWrite(beacon,HIGH);delay(75);
    digitalWrite(beacon,LOW);delay(105);
  }
  SPI.begin(19,22,21,32);
  epd.init(115200,true,2,false);
  epd.setRotation(1);
  epd.setFullWindow();
  epd.firstPage();
  do{
    epd.fillScreen(GxEPD_WHITE);
    epd.setTextColor(GxEPD_BLACK);
    epd.setTextSize(3);epd.setCursor(5,5);
    if(valid)epd.printf("%.1f C",t);else epd.print("--.- C");
    epd.setTextSize(2);epd.setCursor(144,9);
    epd.printf("BAT %d%%",pct);
    epd.drawFastHLine(5,31,240,GxEPD_BLACK);
    epd.setCursor(5,40);
    if(mw<0)epd.print("-- mW");else epd.printf("%d mW",mw);
    epd.setCursor(132,40);
    if(lx<0)epd.print("-- lx");else epd.printf("%d lx",lx);
    for(int i=0;i<60;i++){
      int x=5+i*4;
      if(powerBars[i])epd.fillRect(x,88-powerBars[i],3,powerBars[i],GxEPD_BLACK);
      if(i && lightDots[i] && lightDots[i-1])
        epd.drawLine(x-4,120-lightDots[i-1],x,120-lightDots[i],GxEPD_BLACK);
      if(lightDots[i])epd.drawPixel(x,120-lightDots[i],GxEPD_BLACK);
    }
  }while(epd.nextPage());
  epd.hibernate();
  transmit({2,uint8_t(pct),int16_t(valid?lroundf(t*100):-32768),uint16_t(mw),lx});
  sleepFor(period);
}
void loop(){}
