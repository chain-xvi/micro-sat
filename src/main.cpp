#include <Arduino.h>
#include <Wire.h>
#include <SPI.h>
#include <GxEPD2_BW.h>
#include <esp_sleep.h>

// Adafruit ItsyBitsy ESP32 (original), physical GPIO numbers.
constexpr int mic=38, cell=37, panel=36, beacon=13;
constexpr int period=300;
GxEPD2_BW<GxEPD2_213_B74,250> epd(GxEPD2_213_B74(32,33,14,25));
RTC_DATA_ATTR uint8_t history[60]={};
constexpr float batteryScale=2.0f, solarScale=4.0f;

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
  Wire.begin(15,27,100000);
  Wire.setTimeOut(40);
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

uint8_t level(){
  // Online variance removes microphone bias. Retain only a bar height.
  double mean=0,m2=0;
  for(int n=1;n<=2048;n++){
    double x=analogRead(mic),d=x-mean;
    mean+=d/n;
    m2+=d*(x-mean);
    delayMicroseconds(100);
  }
  float db=20*log10f(max(1.f,float(sqrt(m2/2048))));
  return constrain(int(db-18),1,38);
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
  float bat=volts(cell,batteryScale),pv=volts(panel,solarScale);
  Serial.printf("BAT %.2f V   PV-L %.2f V\n",bat,pv);
  if(bat<3.60f){ Serial.flush();sleepFor(1800); }
  float t=0,h=0;
  bool valid=climate(t,h);
  memmove(history,history+1,sizeof(history)-1);
  history[59]=level();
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
    epd.setTextSize(2);epd.setCursor(164,10);
    if(valid)epd.printf("%.0f%% RH",h);else epd.print("--% RH");
    epd.setCursor(5,37);epd.setTextSize(1);
    epd.print("SOUND / RELATIVE                 5 MIN");
    for(int i=0;i<60;i++)
      if(history[i])epd.fillRect(5+4*i,88-history[i],3,history[i],GxEPD_BLACK);
    epd.drawFastHLine(5,91,240,GxEPD_BLACK);
    epd.setCursor(5,100);epd.setTextSize(2);
    epd.printf("BAT %.2fV  PV %.2fV",bat,pv);
  }while(epd.nextPage());
  epd.hibernate();
  sleepFor(period);
}
void loop(){}
