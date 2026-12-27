## Wiring

**Soldering required.** Cover both panels, take out the cell and unplug both USB cables before wiring. Solder only to holder leads, pads and component legs. Insulate every joint. Keep B− isolated from OUT− so that the charger can interrupt discharge. Use the printed labels on the specified boards.

~~~text
Left +  ── D1 1N5822 ──┐
                        ├── SOLAR switch ── IN+   TP4056
Right + ── D2 1N5822 ──┘
Both negatives ──────────────────────────── IN−
           Bands face right, toward SOLAR.

5 V USB-A to USB-C → same TP4056, SOLAR off
                      B+   B−  ⇄  holder + and −
                      OUT− ────── GND for C3 and all loads
                      OUT+ ── RUN switch ── RUN → C3 5V/VBUS
                                         └─ 4k7 ─ GPIO0 ─ 4k7 ─ GND

C3 3V3 ── 10k NTC ─────────── GPIO3 ─ 4k7 ─ GND
C3 3V3 ── GL5528 ── 4k7 ───── GPIO1 ─ 4k7 ─ GND
GPIO10 ── 4 parallel 4k7 ──── LED anode → cathode → GND
C3 3V3 / GND / GPIO6 / GPIO7 → OLED VCC / GND / SDA / SCL
~~~

| Connection | Destination | Check |
|---|---|---|
| Left and right panel + | One 1N5822 anode per panel | Unbanded ends face panels |
| Both diode bands | Join at SOLAR switch common | Use a separate SS22G08 |
| SOLAR switched lug | TP4056 IN+ | Positive pad beside charger USB-C |
| Both panel negatives | TP4056 IN− | Negative pad beside charger USB-C |
| Holder + and − | TP4056 B+ and B− | One bare flat-top cell in holder only |
| OUT− | C3 GND | Ground for every load and divider |
| OUT+ | RUN switch common | Use continuity mode to identify contacts |
| Matching outer lug | RUN to C3 5V and battery divider | Insulate all unused lugs |
| RUN via R1 | GPIO0 with R2 to GND | Half cell voltage when running |
| 3V3 via NTC | GPIO3 with R3 to GND | About 1.06 V at 25 °C |
| 3V3 via GL5528 then R4 | GPIO1 with R5 to GND | Brighter gives higher voltage, up to 1.65 V |
| GPIO10 via R6–R9 in parallel | LED long lead | Short lead goes to GND |
| 3V3 and GND | OLED VCC and GND | Use 3.3 V only |
| GPIO6 and GPIO7 | OLED SDA and SCL | I²C address 0x3C |

All nine fixed resistors are 4.7 kΩ. Join the four LED resistors **in parallel** by bundling all four left leads together and all four right leads together. The resulting 1.175 kΩ limits current to roughly 1 mA. One resistor stays spare.

**Use one supply at a time.** IN+ and IN− may be marked simply + and − near the USB socket. Confirm polarity with a meter. Connect panels in parallel only through their individual diodes. Never route panel power to B±, OUT± or the ESP32. Verify each switch with continuity mode and insulate unused terminals.

**Both switches OFF for USB charging or programming.** Unplug both USB cables before enabling solar. Leave RUN off throughout charging. The two diodes protect the panel branches from backfeed. They do not isolate USB VBUS from the charger input pads. The C3's 5V pad shares USB VBUS. Never connect programming USB with RUN on. The divider senses RUN and cannot measure the cell during programming. The battery feeds the board through its input diode and regulator. Never connect it to 3V3. Check regulator headroom under radio load before relying on readings.

[C3 schematic](https://catalog.tinytronics.nl/product_files/007204_schematic_of_the_ESP32-C3_Supermini_plus.jpg) · [Thermistor table](https://catalog.tinytronics.nl/product_files/000762_pdf_Hefei_MF58.pdf) · [Cell specifications](https://catalog.tinytronics.nl/product_files/006011_BAK-N18650CL29-datasheetpdf.pdf)
