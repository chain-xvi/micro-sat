# Micro-Sat v2

A solar-assisted desk satellite with twin Voltaic wings, a single 8 mm stick and a 2.13-inch monochrome e-paper display. The screen fills the front of a 66 × 31 mm open frame. INA260 measures combined solar input, BH1750 tracks ambient light, and AHT20 provides temperature. A voltage-based battery estimate, paired five-hour graphs and a double-flash beacon complete the display.

**[Website and telemetry simulator](https://micro-sat.chain-48a.workers.dev)** · [Buy parts](BOM.md) · [Wire it](WIRING.md) · [Build and test](BUILD.md) · [Print files](cad/) · [Firmware](src/main.cpp)

![Blender concept render of Micro-Sat](site/satellite.webp)

**Prototype design. Soldering required.** Firmware compiled and STL volumes checked. Physical fit, stability, charging, power draw and sensor readings await bench tests. The render illustrates the design with rear electronics, cables and the desk-level battery omitted. Follow the print files for dimensions.

## Quick start

1. Read the [assembly and LiPo precautions](BUILD.md). Use only the specified protected cell with verified polarity. The USB-C input is on the charger. Program through the MCU’s separate Micro-B connector.
2. Print the frame and mounts in the quantities listed or use the no-printer instructions. Follow the [pin map](WIRING.md).
3. From this directory run `pio run` and `pio run -t upload` with PlatformIO Core. Check readings at 115200 baud. The ESP32 sleeps if the battery sense lead is absent.
4. Test each wing and USB-C independently. E-paper needs zero power to retain the image. Budget for standby loads and expect USB top-ups indoors.

## Reproduce the site

Run `python -m pip install Markdown` and `python site/build.py` from the root to embed the three Markdown guides in site/index.html and generate the self-contained Cloudflare module site/worker.mjs. Serve site locally with `python -m http.server 8000 -d site`. Upload worker.mjs as an ES module to a Cloudflare Worker and enable its workers.dev route. The simulator runs locally in the browser.

For the illustration use Blender 4.3 on Linux with DejaVu Sans installed. Run `blender -b -t 4 -P cad/render.py` then `convert site/satellite.png -quality 91 site/satellite.webp` and rebuild. The CAD source is OpenSCAD.

## Telemetry architecture

Two parallel wings → individual blocking diodes → INA260 → bq25185 with USB-C backup and protected 1S pack → ItsyBitsy ESP32. The solar feed is metered upstream of charging. Ambient light is measured independently. The 60 points in RTC memory survive deep sleep.

The ESP32 sends a non-connectable BLE advertisement each update. Optional 2.4 GHz Wi-Fi sends a UDP JSON snapshot to a local receiver. See [radio setup](BUILD.md#06--bluetooth-and-wi-fi), [example config](src/local.h.example) and [Python receiver](tools/receive.py). Keep credentials out of Git. The simulator uses synthetic readings.

**Mechanical change** — the small adhesive foot must be bonded to the desk. The protected battery sits separately in shade at desk level. The illustration omits cabling and the battery. The estimated parts basket is €125.28 before shipping and workshop materials.
