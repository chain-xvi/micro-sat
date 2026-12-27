## Build guide

### 01 / Print and dry-fit

Use the [CAD folder](https://github.com/chain-xvi/micro-sat/tree/main/cad). Print two each of mast and wing, four angles and one each of body, back, foot, join and cap. Use PETG, 0.2 mm layers, four perimeters and 25% infill. Increase foot infill to 80%. Print as exported, with a brim on upright mast sections and local support under horizontal holes if needed. File socket faces for a slip fit. Regenerate with `openscad -D 'part="wing"' -o wing.stl cad/sat.scad` from the project root.

Join the two 120 mm mast halves end to end inside the sleeve, 21 mm per side. Seat in foot and inverted cap. Centre the cap plate under the shell. Dry-fit, then epoxy the joints square. Bond the foot to a heavy, wider tile. Check stability with simulated payload and a loose cable before installing the battery. Keep away from edges.

### 02 / Fit the wings

Orient both trays with recesses forward and narrow slotted tabs inward. Butt tabs against the sides of the body at mid-depth, centred vertically. Bond two L angles per side behind the tabs, one above and one below the wire path. The inside of each angle fits around the tab-to-wall corner. Leave the middle 20 mm free. After full cure, check each side with a 65 g dummy load over padding.

Solder short leads to covered panel pads, route through the large openings and side holes and relieve strain with tape. Pad the hole edges. Bond the panel rims on thin outdoor foam tape without covering cells or loading solder joints. Label the left positive from the front. Aim the active faces at the brightest safe window. Keep heat and direct sun off the cell.

### 03 / Assemble and inspect

Wire from the table. Use a protected 1S 4.2 V full-charge pack only. Leave the 1 A jumper intact for the specified 2500 mAh cell (standard 0.5C = 1.25 A, [cell sheet](https://www.kiwi-electronics.com/image/catalog/pdf/LP785060%202500mAh%203.7V%2020220705%5B75%5D.pdf)). Never solder on the pouch or modify its protection. Check for shorts and diode direction. With the MCU disconnected, test charger USB-C from a regulated 5 V source rated at least 1.5 A. Confirm load ≤4.5 V and correct polarity. Remove power before reconnecting.

Pass the HAT header through the front opening. Mount the 65 × 30 mm PCB on insulating tape bridges at its ends, adding plastic backing strips if needed. Avoid glass pressure. Fit the LED through the roof. Place mic and AHT20 behind opposite vent banks away from the regulator. Secure the MCU on an insulated inner side and charger by the rear cable slot with USB-C accessible. Keep metal clear of the antenna. Fit the pack in a loose, insulated 70 × 56 mm pocket across the inner rear cover, clear of the plug and hot parts. Provide slack, expansion space and a smooth divider. Route a short USB-C plug through the slot before closing if needed. Fasten the cover with removable tape after testing.

### 04 / Flash and commission

Install [PlatformIO Core](https://docs.platformio.org/en/latest/core/installation/index.html). From the repository root run `pio run`, then `pio run -t upload` via the ItsyBitsy Micro-B data port. Use `pio device monitor -b 115200`. The generic ESP32 target uses explicit ItsyBitsy pins and only the first 4 MB of flash. Disconnect the power harness for initial programming. With no battery reading the code sleeps immediately.

Unplug programming USB. Check JST polarity, connect the charged cell last, then reset. Confirm 3.3 V at the sensors, two flashes and a full refresh. Verify A4 ≈ half cell voltage and A5 ≈ one quarter left-panel voltage. Compare displayed readings to a meter. Adjust each scale in src/main.cpp by multiplying it by measured/displayed at a stable midrange voltage. ADC values near darkness can read incorrectly. If the screen stays white verify V4 mono, BUSY, RST and harness order. Dashes indicate AHT20 communication or CRC failure.

Test one wing at a time outdoors briefly with the enclosure shaded, covering the other. On a partly charged cell check VIN, orange charging LED and positive net battery current with an inline JST meter. Never put a meter in current mode across a cell. Cover both panels and repeat on charger USB-C. Stop for a red fault, warmth at the pouch, swelling or damage. Charge attended at room temperature on a nonflammable surface. The two-wire pack provides no external temperature signal. The charger stops after six continuous hours of charging. Check the pack and remove all input power before a fresh supervised session.

### 05 / Read the data

Each wake adds one short burst of 2048 microphone samples to a 60-bar RTC history. Speak during startup and compare against a quiet reset-free cycle. Adjust the mic trimmer if bars saturate. Bar height uses logarithmic RMS after removing DC. The scale is relative, with no SPL calibration or audio storage. Cold starts clear history. PV shows left-panel voltage only. It cannot establish charging current.

After refreshing, the controller hibernates and ESP32 sleeps for five minutes. Below a 3.60 V battery reading it skips refresh and checks again after 30 minutes. The screen can therefore show stale data. Recharge promptly and disconnect the pack for storage. Protection is a last resort.

**0 mW applies to image retention alone.** Measure sleep and active current at the pack with both inputs dark. For example, 80 mA for 4 s plus 1 mA for 300 s averages 2.04 mA, about 49 mAh/day. These are assumptions. The mic, HAT, regulators and 0.2 mA battery divider still draw power. The pair is rated around 400 mA combined at peak sun before losses. Indoor lighting may supply very little. Use USB-C whenever daily harvest falls short.

### No printer

Use a 100 × 90 × 60 mm vented ABS project box, a 240 mm hardwood dowel fixed into a weighted wood base and a drilled wood block bonded under the enclosure. Cut two 136 × 72 mm plastic trays with wire slots, fix with right-angle brackets and tape panels to the trays. Drill and deburr before fitting any electronics. Insulate screw ends and keep all fasteners away from the battery. Soldering and electrical checks remain the same.
