## Wiring

**Soldering required.** Unplug both USB cables and the battery, cover the wings and keep the pouch away from the workbench. Use a common G return. Verify labels and polarity before applying power. Insulate exposed conductors individually.

~~~text
LEFT +  ── 1N4001 ──┐
                     ├─ VIN+ [INA260] VIN− ── VIN [bq25185] 4.5V ── Itsy BAT
RIGHT + ── 1N4001 ──┘                               │   │
                              5 V USB-C backup ─────┘   JST ⇄ protected cell
                                    charger BAT pad ── 10k ── A4 ── 10k ── G

Itsy 3V3 ── HAT + AHT20 + INA260 logic + BH1750
Itsy SDA/SCL ── AHT20 (38) + INA260 (40) + BH1750 (23)   [hex]
~~~

| From | To | Detail |
|---|---|---|
| Both panel negatives | G | Common with Itsy, display, sensors and charger |
| Each panel + | Separate 1N4001 anode | Striped ends join at INA260 VIN+ |
| INA260 VIN− | Charger VIN | Only solar path. Leave VB jumper closed to sense VIN+ |
| Protected cell | Charger JST via 50 cm extension | Check polarity through extension with meter |
| Charger 4.5V load | Itsy BAT | 4.5 V maximum, follows cell on battery |
| Charger EN | G | Disable unused buck. Leave 3V and VU open |
| Charger BAT pad | 10 kΩ → A4 (37) → 10 kΩ → G | Sense only |
| Itsy 3.3V | HAT VCC, AHT20 VIN, INA260 VCC, BH1750 VIN | Never connect solar VIN+ to logic |
| Itsy G | All module grounds | Include HAT |
| Itsy SCK (19), MOSI (21) | HAT CLK, DIN | 4-wire SPI, MISO unused |
| D32, D33 | HAT CS, DC | In that order |
| D14, A0 (25) | HAT RST, BUSY | BUSY is an MCU input |
| SDA (15), SCL (27) | All three sensor SDA, SCL in parallel | 100 kHz, factory addresses |
| D13 | 1 kΩ → red LED anode | Short leg / flat side to G |

[ItsyBitsy pinout](https://learn.adafruit.com/adafruit-itsybitsy-esp32/pinouts) · [Charger](https://learn.adafruit.com/adafruit-bq25185-usb-dc-solar-charger-with-3-3v-buck-board/pinouts) · [INA260](https://learn.adafruit.com/adafruit-ina260-current-voltage-power-sensor-breakout/pinouts) · [BH1750](https://learn.adafruit.com/adafruit-bh1750-ambient-light-sensor/pinouts) · [Waveshare V4](https://www.waveshare.com/wiki/2.13inch_e-Paper_HAT_Manual)
