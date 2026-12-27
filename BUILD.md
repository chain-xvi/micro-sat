## Build guide

### 01 / A skewer and a scrap base

Use a soldering iron, cutters, multimeter and a small drill or awl. Make a 90 × 50 × 7 mm base from a flat wood offcut. Fix a 150 mm long, 3 mm thick bamboo skewer upright in a snug blind hole, centred 12 mm from the front edge. Trim the point first. Tape the 38 × 12 mm display board directly to the top by the back of its PCB, keeping pressure off the glass. The two sensors hang on opposite sides in open air. Put the LED above the middle, pointing away from the light sensor.

Run short insulated wires down the rear of the stick, with tape for strain relief. Reuse thin signal wire and thicker short power leads. The LED lights only after the light measurement. Mount the wired holder across the back of the base. Put the ESP32-C3 at front left, switch at centre and charger at front right with its USB-C port slightly over the edge. Leave air around the charger, keep its hot parts clear of the battery and face the C3 antenna away from the metal cell. Insulate board undersides. Keep holder terminals and bare joints covered. Test stability with the USB cable attached and no cell fitted.

No printer is necessary. For an optional printable version see [CAD and STL files](https://github.com/chain-xvi/micro-sat/tree/main/cad). Print the deck flat, the saddle as exported and use the skewer or the stick model. Use 0.2 mm layers, three walls and a brim if printing the upright rod. The saddle fits behind the display. Dry-fit and glue the joints.

### 02 / Power and charging

**Use the protected-output TP4056 in the list.** The BAK cell itself is unprotected. Its standard charge current is 1.375 A and its discharge rating is 8.25 A. This charger supplies up to 1 A at a 4.2 V limit. There is no cell temperature probe or separate load-sharing path. Never short the holder, solder to the cell, use a damaged wrapper or fit the cell backwards. Keep the leads from the holder to B+ and B− as short and protected as possible.

With everything disconnected, check switch continuity and check for shorts. Verify the holder polarity by tracing each contact. Insert the cell with the switch OFF and confirm polarity at OUT+ relative to OUT−. Charge using **a 5 V USB-A supply rated at least 1 A and a USB-A to USB-C cable** at the charger. This specific board lacks USB-C CC resistors, so a C-to-C cable may supply no power. The indicator near R2 shows charging and the one near R1 indicates full. Charge attended at room temperature on a nonflammable surface. Disconnect immediately for swelling, odour or unusual cell heating.

Unplug the charging cable before switching on. Verify RUN follows the cell and the 3V3 rail stays close to 3.3 V throughout a radio burst. The 3.80 V cutoff reserves margin for the board diode and regulator and leaves some capacity unused. If the rail sags or the board resets, switch off and check wiring. Do not rely on the firmware cutoff as cell protection. Always switch off before connecting either USB cable. Never use both ports at once.

### 03 / Program and test

Install [PlatformIO Core](https://docs.platformio.org/en/latest/core/installation/index.html). With battery power disconnected, plug a USB-C data cable into the ESP32-C3. Run `pio run` then `pio run -t upload` from the repository root. If needed hold BOOT, tap RESET and release BOOT to enter download mode. The firmware uses the C3 USB serial interface at 115200 baud. The divider reads the USB rail while programming. Ignore battery telemetry until USB is unplugged. Unplug USB before connecting the battery.

Start on a charged cell. Expect an LED flash every two seconds and a white-on-black screen. If blank, check the 3.3 V rail, shared ground, SDA/SCL order, display address 0x3C and polarity. If it resets during radio activity, disconnect and check the cell voltage under load, contacts and supply wiring. Never bridge the protection circuit.

### 04 / Light and charge history

LIT is relative brightness, BAT is a voltage-based estimate. Each line shows 80 samples, about 160 seconds, with the newest point at right. History resets after power loss. Shade and uncover the photoresistor to check the upper line. The lower line can stay flat for several minutes. Both use a 0–100% scale. Disconnect when idle to conserve charge and limit OLED wear.

Calibrate the battery divider by multiplying batteryScale in src/main.cpp by meter volts divided by displayed volts, then flash again. Usable charge percentage uses a rough linear scale of 3.80–4.20 V. Expect errors due to cell chemistry and voltage sag. The firmware blanks the OLED and enters deep sleep below 3.80 V. Turn the switch OFF promptly, as hardware still draws current. After charging unplug USB and switch back on. The 10 kΩ thermistor uses B = 3950 K. For a closer temperature estimate, enter the measured rail in millivolts as railMV. Its 5% tolerance limits accuracy.

### 05 / Bluetooth and Wi-Fi

Nearby BLE scanners can see the public service data. Look for UUID `478145da-2a19-4df7-8fd5-579b61033fb2`. The seven bytes following the UUID are version (u8), charge percent (u8), hundredths °C (signed 16-bit, −32768 if invalid), millivolts (u16) and brightness percent (u8), in little-endian order. Try `python tools/receive.py --hex "03 44 d4 08 e8 0f 49"` to decode a sample.

To enable Wi-Fi, copy src/local.h.example to src/local.h. Enter a private 2.4 GHz network and your receiver's LAN IP, then rebuild and upload. Never publish local.h or a binary containing credentials. Allow local UDP on port 4210 and run `python tools/receive.py` on that computer. The C3 sends one JSON packet per sample while connected. Use a trusted network. UDP is unencrypted and delivery is best effort. The website simulator uses synthetic readings only.
