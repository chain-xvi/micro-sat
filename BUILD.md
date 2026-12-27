## Build guide

### 01 / A skewer and a scrap base

Use a soldering iron, cutters, multimeter and a small drill or awl. Make a 90 × 50 × 7 mm base from a flat wood offcut. Fix a 150 mm long, 3 mm thick bamboo skewer upright in a snug blind hole, centred 12 mm from the front edge. Trim the point first. Tape the 38 × 12 mm display board directly to the top by the back of its PCB, keeping pressure off the glass. The two sensors hang on opposite sides in open air. Put the LED above the middle, pointing away from the light sensor.

Run short insulated wires down the rear of the stick, with tape for strain relief. Reuse thin signal wire and thicker short power leads. The LED lights only after the light measurement. Mount the wired holder across the back of the base. Put the ESP32-C3 at front left, RUN switch at front centre and charger at front right with its USB-C port slightly over the edge. Leave air around the charger, keep its hot parts clear of the battery and face the C3 antenna away from the metal cell. Insulate board undersides. Keep holder terminals and bare joints covered. Test stability with the USB cable attached and no cell fitted.

No printer is necessary. For an optional printable version see [CAD and STL files](https://github.com/chain-xvi/micro-sat/tree/main/cad). Print the deck flat, the saddle as exported and use the skewer or the stick model. Use 0.2 mm layers, three walls and a brim if printing the upright rod. The saddle fits behind the display. Dry-fit and glue the joints.

### 02 / Fit the wings

Reuse a straight 170 × 8 × 3 mm wooden strip or print one rail.stl flat. Bond it horizontally across the rear of the saddle at display height. Lash it to the stick. Centre each 68 × 37 × 2 mm panel 64 mm from the stick, long side horizontal, wires behind. That leaves a 60 mm centre gap and gives a 196 mm span. Use insulating mounting tape on flat backing away from the terminals. Keep the OLED, LED, thermistor and light sensor clear. Anchor the base to the desk with tape. Test balance with the cell removed.

Cover the panels before soldering. Their supplied leads are about 15 cm long. Extend each pair with salvaged insulated wire, stagger and insulate the splices and tie them loosely to the stick. Keep the two 1N5822 diodes at the base with their bands pointing toward the SOLAR switch. Label the original switch RUN and the new one SOLAR. Mount SOLAR behind the stick, clear of the holder. Check the [wiring table](https://github.com/chain-xvi/micro-sat/blob/main/WIRING.md) before inserting the cell.

### 03 / Power and charging

| Mode | RUN | SOLAR | Cable |
|---|---|---|---|
| Use the OLED and radios | ON | OFF | None |
| Charge by USB-C (primary) | OFF | OFF | Charger only |
| Try a sunny window | OFF | ON | Both unplugged |
| Flash firmware | OFF | OFF | C3 data port only, cell removed |
| Storage | OFF | OFF | None, cell removed |

**Never combine solar and USB.** Return both switches to OFF before changing modes. The solar switch disconnects the positive feed. The panel diodes limit reverse current into the wings but cannot stop voltage reaching the charger's USB-C input. Never leave a USB cable attached during solar use, even if its other end is unplugged.

**Use the protected-output TP4056 in the list.** The BAK cell itself is unprotected. Its standard charge current is 1.375 A and its discharge rating is 8.25 A. This charger supplies up to 1 A at a 4.2 V limit. There is no cell temperature probe or separate load-sharing path. Never short the holder, solder to the cell, use a damaged wrapper or fit the cell backwards. Keep the leads from the holder to B+ and B− as short and protected as possible.

With everything disconnected, check both switches for continuity and check for shorts. Verify the holder polarity by tracing each contact. Insert the cell with both switches OFF and confirm polarity at OUT+ relative to OUT−. Charge using **a 5 V USB-A supply rated at least 1 A and a USB-A to USB-C cable** at the charger. This specific board lacks USB-C CC resistors, so a C-to-C cable may supply no power. The indicator near R2 shows charging and the one near R1 indicates full. Charge attended at room temperature on a nonflammable surface. Disconnect immediately for swelling, odour or unusual cell heating.

Unplug the charging cable before switching RUN on. Verify RUN follows the cell and the 3V3 rail stays close to 3.3 V throughout a radio burst. The 3.80 V cutoff reserves margin for the board diode and regulator and leaves some capacity unused. If the rail sags or the board resets, switch off and check wiring. Do not rely on the firmware cutoff as cell protection. Always turn both switches off before connecting either USB cable. Never use both ports at once.

### 04 / Check the window supply

Use the panels only for supervised top-ups. Keep the battery and electronics shaded, cool and dry. With no USB, no cell and SOLAR off, meter the panel positives against IN−, then the joined diode bands. Verify polarity in bright light. If the combined source exceeds 5.5 V, leave SOLAR off. Check both wings separately by shading one at a time.

With both switches off, fit a partly charged cell. Uncover the wings and enable SOLAR only. Verify **4.5–5.5 V under load** at IN+ relative to IN−. Check for stable charging and positive current into the cell using an inline meter in series with the holder lead, installed with power removed. Never place a current meter across a cell. Repeat with each panel shaded, then both exposed. If voltage collapses, charging cycles or current is negligible, switch SOLAR off and use USB instead. No confirmed charge rate is available without a bench test.

The two 60 mA ratings add to an ideal 120 mA at roughly 5 V before losses. Window glass, angle, shade and diode drop reduce that. The stock TP4056 can request up to 1 A and has no solar input regulation or MPPT. Weak sunlight can yield zero useful charge. The charger controls termination at 4.2 V. Do not float the cell indefinitely or bypass the charger. The OLED's light reading is independent of panel current.

### 05 / Program and test

Install [PlatformIO Core](https://docs.platformio.org/en/latest/core/installation/index.html). With battery power disconnected, plug a USB-C data cable into the ESP32-C3. Run `pio run` then `pio run -t upload` from the repository root. If needed hold BOOT, tap RESET and release BOOT to enter download mode. The firmware uses the C3 USB serial interface at 115200 baud. The divider reads the USB rail while programming. Ignore battery telemetry until USB is unplugged. Unplug USB before connecting the battery.

Start on a charged cell. Expect an LED flash every two seconds and a white-on-black screen. If blank, check the 3.3 V rail, shared ground, SDA/SCL order, display address 0x3C and polarity. If it resets during radio activity, disconnect and check the cell voltage under load, contacts and supply wiring. Never bridge the protection circuit.

### 06 / Light and charge history

LIT is relative brightness, BAT is a voltage-based estimate. Each line shows 80 samples, about 160 seconds, with the newest point at right. History resets after power loss. Shade and uncover the photoresistor to check the upper line. The lower line can stay flat for several minutes. Both use a 0–100% scale. Disconnect when idle to conserve charge and limit OLED wear.

Calibrate the battery divider by multiplying batteryScale in src/main.cpp by meter volts divided by displayed volts, then flash again. Usable charge percentage uses a rough linear scale of 3.80–4.20 V. Expect errors due to cell chemistry and voltage sag. The firmware blanks the OLED and enters deep sleep below 3.80 V. Turn both switches OFF promptly, as hardware still draws current. After charging unplug USB and switch back on. The 10 kΩ thermistor uses B = 3950 K. For a closer temperature estimate, enter the measured rail in millivolts as railMV. Its 5% tolerance limits accuracy.

### 07 / Bluetooth and Wi-Fi

Nearby BLE scanners can see the public service data. Look for UUID `478145da-2a19-4df7-8fd5-579b61033fb2`. The seven bytes following the UUID are version (u8), charge percent (u8), hundredths °C (signed 16-bit, −32768 if invalid), millivolts (u16) and brightness percent (u8), in little-endian order. Try `python tools/receive.py --hex "03 44 d4 08 e8 0f 49"` to decode a sample.

To enable Wi-Fi, copy src/local.h.example to src/local.h. Enter a private 2.4 GHz network and your receiver's LAN IP, then rebuild and upload. Never publish local.h or a binary containing credentials. Allow local UDP on port 4210 and run `python tools/receive.py` on that computer. The C3 sends one JSON packet per sample while connected. Use a trusted network. UDP is unencrypted and delivery is best effort. The website simulator uses synthetic readings only.
