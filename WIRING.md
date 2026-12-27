## Wiring

**Soldering required.** Disconnect USB and the battery, cover both panels and keep the battery off the bench during fabrication. Follow labels, never wire colours. All GND points share one return. Insulate every splice.

~~~text
LEFT +  ──┬── 1N4001 ──┐   bands toward VIN
          │             ├── VIN ┌───────────────┐
RIGHT + ──┼── 1N4001 ──┘       │ ADA-6092      │
          │           USB-C ────┤ bq25185       ├─ 4.5V ── Itsy BAT
          │           pack ⇄ JST│ power path    │           │
          │                     └── BAT ────────┘        onboard LDO
          │                          │                      │
          └─ 30k ─┬─ A5              └─ 10k ─┬─ A4         3V3
                 10k                        10k             │
                  G                          G         HAT + sensors
~~~

The crossing on RIGHT + has no connection to the vertical left sense lead. Use three 10 kΩ in series for 30 kΩ. Fit dividers near the MCU.

| From | To | Detail |
|---|---|---|
| Both panel negatives | G | Common with Itsy G and charger G |
| Each panel + | Separate diode anode | Join striped cathodes at charger VIN |
| Protected cell | Charger JST-PH | Check + and − with meter against BAT and G |
| Charger 4.5V load | Itsy BAT | 4.5 V maximum, follows cell on battery |
| Charger EN | G | Disable unused buck and green lamp. Leave 3V and VU open |
| Charger BAT pad | 10 kΩ → A4 (37) → 10 kΩ → G | Sense only |
| Left + before diode | 30 kΩ → A5 (36) → 10 kΩ → G | Panel terminal voltage |
| Itsy 3.3V / G | VCC / GND of HAT and MAX4466, VIN / GND of AHT20 | 3.3 V signals only |
| Itsy SCK (19), MOSI (21) | HAT CLK, DIN | 4-wire SPI, MISO unused |
| D32, D33 | HAT CS, DC | In that order |
| D14, A0 (25) | HAT RST, BUSY | BUSY is an MCU input |
| SDA (15), SCL (27) | AHT20 SDA, SCL | I²C address 0x38 |
| A3 (38) | MAX4466 OUT | Short lead with ground |
| D13 | 1 kΩ → red LED anode | Short leg / flat side to G |

[ItsyBitsy pinout](https://learn.adafruit.com/adafruit-itsybitsy-esp32/pinouts) · [Charger pinout](https://learn.adafruit.com/adafruit-bq25185-usb-dc-solar-charger-with-3-3v-buck-board/pinouts) · [Waveshare V4](https://www.waveshare.com/wiki/2.13inch_e-Paper_HAT_Manual)
