## Build guide

### 01 / Make the open frame

Use the [CAD folder](https://github.com/chain-xvi/micro-sat/tree/main/cad). Print one frame, one socket, one light tab, one foot, two spacers and two identical wing rails. Use PETG, 0.2 mm layers, four perimeters and 40% infill. Print parts as exported, flat face down. Regenerate a part with `openscad -D 'part="wing"' -o wing.stl cad/sat.scad` from the root.

Use a straight 8 mm × 240 mm hardwood stick. The optional stick STL shows its dimensions and can be printed solid on its side with supports. Dry-fit both 8.4 mm holes. Bond the flat side of the socket vertically to the centre rear of the 66 × 31 mm frame, hole down. Centre the socket between the cable slots. Epoxy the stick into the socket and foot. Anchor the 58 mm disc to a clean smooth desk using structural mounting tape over its whole underside. It needs that bond for stability. Tug-test gently with dummy loads over padding before adding electronics.

### 02 / Attach wings and display

With the frame facing you, place a horizontal rail on the back of each side. Its solid inner end overlaps 12 mm of frame. Centre both rails vertically and epoxy. Keep wiring slots clear. Each covered wing gets short soldered leads with strain relief. On the front of each rail, start the panel 10 mm beyond the frame edge. Centre vertically and use outdoor mounting tape on solid lands. Keep terminals clear and leave the cells uncovered. Overall span is 312 mm. Bond the light tab vertically behind the right rail, flush with its top, leaving 12 mm visible below the panel. Attach the BH1750 with its optical window facing forward below the panel edge.

Bond the narrow spacers along the two outer vertical edges of the frame front. Check the actual HAT rear header and harness for clearance. Shim if necessary. Thread leads through the cutouts and tape the HAT to the spacers by its PCB ends without stressing the glass or flex cable. Use a short insulated LED lead at the frame's top centre. Secure the AHT20 in shaded free air near the left wing tip. Fit the charger and INA260 behind the left rail and the ESP32 behind the right on insulated pads. Keep the antenna end beyond conductive surfaces and ports accessible. Shield exposed solder joints. Run the JST extension along the stick rear with loose insulating ties. Rest the battery in a separate smooth, ventilated, nonconductive holder on the desk in shade, with no compression or cable tension. Keep it away from direct sun. The render omits rear wiring and the remote battery.

### 03 / Assemble and inspect

Wire from the table. Use a protected 1S 4.2 V full-charge pack only. Leave the 1 A jumper intact for the specified 2500 mAh cell (standard 0.5C = 1.25 A, [cell sheet](https://www.kiwi-electronics.com/image/catalog/pdf/LP785060%202500mAh%203.7V%2020220705%5B75%5D.pdf)). Never solder on the pouch or modify its protection. Check for shorts and diode direction. With the MCU disconnected, test charger USB-C from a regulated 5 V source rated at least 1.5 A. Confirm load ≤4.5 V and correct polarity. Remove power before reconnecting.


### 04 / Flash and commission

Install [PlatformIO Core](https://docs.platformio.org/en/latest/core/installation/index.html). From the repository root run `pio run`, then `pio run -t upload` via the ItsyBitsy Micro-B data port. Use `pio device monitor -b 115200`. The generic ESP32 target uses explicit ItsyBitsy pins and only the first 4 MB of flash. Disconnect the power harness for initial programming. With no battery reading the code sleeps immediately.

Unplug programming USB. Check JST and extension polarity, connect the charged cell last, then reset. Confirm 3.3 V at the sensors, two flashes and a full refresh. Verify A4 ≈ half cell voltage. Compare displayed readings to a meter. Adjust batteryScale in src/main.cpp by multiplying it by meter volts divided by serial BAT volts at a stable midrange voltage. If the screen stays white verify V4 mono, BUSY, RST and harness order. Dashes indicate AHT20 communication or CRC failure.

Test one wing at a time outdoors briefly with the battery and electronics shaded, covering the other. On a partly charged cell check VIN, orange charging LED and positive net battery current with an inline JST meter. Never put a meter in current mode across a cell. Cover both panels and repeat on charger USB-C. Stop for a red fault, warmth at the pouch, swelling or damage. Charge attended at room temperature on a nonflammable surface. The two-wire pack provides no external temperature signal. The charger stops after six continuous hours of charging. Check the pack and remove all input power before a fresh supervised session.

### 05 / Solar and light

After each wake the ESP32 reads AHT20 temperature, measures INA260 bus voltage and signed current, and samples BH1750 light. Both diodes feed one high-side shunt. The displayed mW equal volts × positive mA entering the solar input before charger losses. USB and battery current bypass this sensor. Expect near zero even in bright light if the charger draws little. The 1.25 mA current step limits readings indoors. The BH1750 uses measurement time register 32 to extend its range to roughly 118,000 lx. Saturation or a sensor error displays dashes.

Upper bars show power and the lower line shows light. Each uses log(1 + reading), full scale 2500 mW and 120,000 lx respectively. Newest samples enter at right. The 60-sample history spans roughly five hours and resets on power loss. Shade only the light window, then only the panels, between cycles to check each trace independently. Compare the power reading to an inline meter on the solar feed with USB removed.

The battery percentage is a rough linear voltage estimate between 3.50 and 4.20 V. Charging and radio bursts affect it. Each cycle includes a double flash, e-paper refresh, radio burst and 300 seconds of deep sleep. Below 3.60 V the device skips updates and retries after 30 minutes. Recharge promptly if the image stops updating. Disconnect for storage.

**0 mW applies only to image retention.** The INA260 uses triggered conversions and the BH1750 uses single measurements. Measure actual standby current with USB removed. The divider alone draws about 0.2 mA. At an illustrative 100 mA for 6 s and 1 mA for 300 s, consumption is about 71 mAh/day. Wi-Fi can increase this considerably. Expect USB top-ups indoors.

### 06 / Bluetooth and Wi-Fi

BLE advertising runs for 2.4 seconds after each refresh. Start a BLE scanner before waking the board. Look for service data UUID `478145da-2a19-4df7-8fd5-579b61033fb2`. The 31-byte advertisement has no room for a name. The 10 bytes after the UUID are little-endian version (u8), battery percent (u8), hundredths °C (i16), mW (u16), lux (i32). Invalid values are −32768, 65535 and −1 respectively. Try `python tools/receive.py --hex "02 4e d4 08 ac 02 58 48 00 00"` for a sample decode.

For optional Wi-Fi, copy src/local.h.example to src/local.h and enter your 2.4 GHz credentials and computer's LAN IP. Keep that ignored file private. Rebuild and upload. Run `python tools/receive.py` on that computer and allow local UDP port 4210. After BLE shuts down the board attempts Wi-Fi for up to eight seconds and sends one JSON packet with version, battery, centiC, mW and lux. Missing mW becomes −1. UDP delivery is best effort. Use a trusted LAN. BLE readings are public to nearby scanners and UDP is unencrypted. The website simulator runs independently.

### No printer

Cut a 66 × 31 mm insulating backplate, drill cable holes and add two 13 mm nylon spacers at the sides. Bond two 126 × 18 mm hardwood strips across the back with the same overlaps. Glue the stick to the rear centre and seat it in a drilled wood disc bonded to the desk. Use a strip of plastic for the light tab. Check stability and insulation before fitting the electronics. Soldering is still required.
