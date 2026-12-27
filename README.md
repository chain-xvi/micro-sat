# Micro-Sat

A solar-assisted desk satellite with twin Voltaic wings, a 240 mm mast and a 2.13-inch monochrome e-paper display. Measures temperature, relative humidity, relative sound, battery voltage and left-panel voltage. Double red flash per update. No wireless services or accounts required.

**[Website and telemetry simulator](https://micro-sat.chain-48a.workers.dev)** · [Buy parts](BOM.md) · [Wire it](WIRING.md) · [Build and test](BUILD.md) · [Print files](cad/) · [Firmware](src/main.cpp)

![Blender concept render of Micro-Sat](site/satellite.webp)

**Prototype design. Soldering required.** Firmware compiled and STL volumes checked. Physical fit, stability, charging, power draw and sensor readings await bench tests. The render illustrates the design with optional trim and simplified brackets. Follow the print files for dimensions.

## Quick start

1. Read the [assembly and LiPo precautions](BUILD.md). Use only the specified protected cell with verified polarity. The USB-C input is on the charger. Program through the MCU’s separate Micro-B connector.
2. Print the eight models in the quantities listed or use the no-printer instructions. Follow the [pin map](WIRING.md).
3. From this directory run `pio run` and `pio run -t upload` with PlatformIO Core. Check readings at 115200 baud. The ESP32 sleeps if the battery sense lead is absent.
4. Test each wing and USB-C independently. E-paper needs zero power to retain the image. Budget for standby loads and expect USB top-ups indoors.

## Reproduce the site

Run `python -m pip install Markdown` and `python site/build.py` from the root to embed the three Markdown guides in site/index.html and generate the self-contained Cloudflare module site/worker.mjs. Serve site locally with `python -m http.server 8000 -d site`. Upload worker.mjs as an ES module to a Cloudflare Worker and enable its workers.dev route. The simulator runs locally in the browser.

For the illustration use Blender 4.3 on Linux with DejaVu Sans installed. Run `blender -b -t 4 -P cad/render.py` then `convert site/satellite.png -quality 88 site/satellite.webp` and rebuild. The CAD source is OpenSCAD.
