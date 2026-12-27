#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_SSD1306.h>
#include <BLEDevice.h>
#include <WiFi.h>
#include <WiFiUdp.h>
#include <esp_sleep.h>
#if __has_include("local.h")
#include "local.h"
#else
const char *ssid="", *password="";
IPAddress receiver(0,0,0,0);
#endif

// ESP32-C3 SuperMini Plus. GPIO numbers, not pin positions.
constexpr int sdaPin=6, sclPin=7, batPin=0, lightPin=1, tempPin=3, ledPin=10;
constexpr int beta=3950;
constexpr float railMV=3300, batteryScale=2.0f;
constexpr uint32_t sampleMs=2000;
constexpr int points=80;
Adafruit_SSD1306 oled(128,32,&Wire,-1,100000,100000);
uint8_t lightHistory[points], batteryHistory[points];
int used=0;
BLEAdvertising *adv=nullptr;
bool oledOK=false;
WiFiUDP udp;

// The first byte identifies the v3 layout. All multibyte fields little-endian.
struct __attribute__((packed)) Sample {
  uint8_t version, battery;
  int16_t centiC;
  uint16_t millivolts;
  uint8_t light;
};
static_assert(sizeof(Sample)==7,"Check BLE encoding");

int millivolts(int pin){
  analogReadMilliVolts(pin);
  delay(2);
  uint32_t sum=0;
  for(int i=0;i<32;i++){
    sum+=analogReadMilliVolts(pin);
    delayMicroseconds(180);
  }
  return (sum+16)/32;
}
int16_t temperature(){
  // NTC on the high side, fixed 4.7k to ground.
  float mv=millivolts(tempPin);
  if(mv<60 || mv>=2450)return INT16_MIN;
  float ratio=0.47f*(railMV/mv-1);
  return lroundf(100*(1/(1/298.15f+logf(ratio)/beta)-273.15f));
}
Sample readSample(){
  int mv=lroundf(millivolts(batPin)*batteryScale);
  int percent=constrain((mv-3800)*100/400,0,100);
  // LDR + series 4.7k above the tap, 4.7k below. Relative brightness only.
  int light=constrain(int(lroundf(200*millivolts(lightPin)/railMV)),0,100);
  return {3,uint8_t(percent),temperature(),uint16_t(mv),uint8_t(light)};
}
void record(uint8_t *a,uint8_t pct){
  memmove(a,a+1,points-1);
  a[points-1]=(pct*9+50)/100;
}
void plot(const uint8_t *a,int bottom){
  int start=points-used;
  for(int i=start;i<points;i++){
    if(i==start)oled.drawPixel(48+i,bottom-a[i],SSD1306_WHITE);
    else oled.drawLine(47+i,bottom-a[i-1],48+i,bottom-a[i],SSD1306_WHITE);
  }
}
void displaySample(const Sample &s){
  record(lightHistory,s.light);
  record(batteryHistory,s.battery);
  if(used<points)used++;
  if(!oledOK)return;
  oled.clearDisplay();
  oled.setCursor(0,0);
  if(s.centiC==INT16_MIN)oled.print("--.- C");
  else oled.printf("%.1f C",s.centiC/100.0);
  oled.setCursor(62,0);
  oled.printf("%.2f V",s.millivolts*.001);
  oled.setCursor(0,12);oled.printf("LIT%3u%%",s.light);
  oled.setCursor(0,24);oled.printf("BAT%3u%%",s.battery);
  plot(lightHistory,19);plot(batteryHistory,31);
  oled.display();
}
void broadcast(const Sample &s){
  if(adv){
    static bool advertising=false;
    if(advertising){adv->stop();delay(35);}
    BLEAdvertisementData ad;
    ad.setFlags(0x06);
    ad.setServiceData(BLEUUID("478145da-2a19-4df7-8fd5-579b61033fb2"),
                      std::string(reinterpret_cast<const char*>(&s),sizeof(s)));
    adv->setAdvertisementData(ad);
    delay(45);
    adv->start();
    advertising=true;
  }
  if(ssid[0] && WiFi.status()==WL_CONNECTED && udp.beginPacket(receiver,4210)){
    udp.printf("{\"version\":3,\"battery\":%u,\"centiC\":%d,\"millivolts\":%u,\"light\":%u}",
               s.battery,s.centiC,s.millivolts,s.light);
    udp.endPacket();
  }
}
void stopLow(){
  digitalWrite(ledPin,LOW);
  if(oledOK){
    oled.clearDisplay();oled.setCursor(0,10);oled.print("LOW - SWITCH OFF");
    oled.display();delay(1500);oled.ssd1306_command(SSD1306_DISPLAYOFF);
  }
  if(adv){adv->stop();BLEDevice::deinit(true);}
  if(ssid[0])WiFi.mode(WIFI_OFF);
  // No timer. Resume by reset or reinserting a charged cell.
  esp_deep_sleep_start();
}
void setup(){
  pinMode(ledPin,OUTPUT);
  digitalWrite(ledPin,LOW);
  Serial.begin(115200);
  analogSetAttenuation(ADC_11db);
  Wire.begin(sdaPin,sclPin,100000);
  Wire.setTimeOut(40);
  Wire.beginTransmission(0x3c);
  oledOK=Wire.endTransmission()==0 && oled.begin(SSD1306_SWITCHCAPVCC,0x3c,false,false);
  if(oledOK){
    oled.setTextColor(SSD1306_WHITE);oled.setTextWrap(false);oled.dim(true);
  }
  if(millivolts(batPin)*batteryScale<3800)stopLow();
  BLEDevice::init("Micro-Sat");
  adv=BLEDevice::getAdvertising();
  if(adv){
    adv->setAdvertisementType(ADV_TYPE_NONCONN_IND);
    adv->setScanResponse(false);
    adv->setMinInterval(320);adv->setMaxInterval(400);
  }
  if(ssid[0]){
    WiFi.persistent(false);
    WiFi.mode(WIFI_STA);
    WiFi.begin(ssid,password);
  }
}
void loop(){
  static uint32_t last=millis()-sampleMs;
  uint32_t elapsed=millis()-last;
  if(elapsed<sampleMs){delay(min(uint32_t(50),sampleMs-elapsed));return;}
  last=millis();
  Sample s=readSample();
  Serial.printf("%u mV  %u%%  %d centiC  light %u%%\n",s.millivolts,s.battery,s.centiC,s.light);
  if(s.millivolts<3800)stopLow();
  displaySample(s);
  digitalWrite(ledPin,HIGH);delay(65);digitalWrite(ledPin,LOW);
  broadcast(s);
}
