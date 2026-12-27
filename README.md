# Micro-Sat v3

An open €17.50 desk sensor on a single bamboo skewer. A 0.91″ white OLED shows temperature and cell voltage above two rolling graphs for relative brightness and estimated charge. A green LED blinks at every sample. The ESP32-C3 broadcasts readings over Bluetooth LE and can send them over Wi-Fi to a computer on your LAN.

[Live simulator](https://micro-sat.chain-48a.workers.dev/) · [Dutch shopping list](BOM.md) · [Wiring](WIRING.md) · [Build guide](BUILD.md) · [Firmware](src/main.cpp) · [Optional CAD](cad/)

![Micro-Sat v3 concept render](site/satellite.webp)

**Soldering required.** This is a prototype. Firmware compilation, simulator checks and CAD mesh validation do not establish physical fit, battery safety, analog accuracy, wireless range or runtime. Test before regular use.

## Standing hardware and robotics rule

Keep every hardware or robotics project at or below €20 total, including Dutch VAT and excluding shipping. Price whole purchase units and include every required new part. Use the cheapest functional low-level parts from TinyTronics.nl, Bits & Parts or HobbyElectronica.nl. Never use Amazon, expensive kits, or premium Adafruit or Waveshare boards where €1–€5 equivalents exist. Prefer simple DIY construction, reused materials, low-cost LCD or OLED displays and USB-C rechargeable power. Verify stock, prices and compatibility before recommending a build. Report a budget gap explicitly if a safe functional basket cannot be verified.

## Build

1. Read the [battery precautions](BUILD.md) first. Charge with an existing USB-A to USB-C cable, switch OFF. C-to-C charging is unsupported. Use the specified 1S protection and a cell holder. Never solder onto a cell.
2. Follow the [pin map](WIRING.md). Use a scrap base and a stick, or print the optional parts. The illustration simplifies wire routes, PCB details and insulation.
3. Install PlatformIO Core. Run `pio run` and `pio run -t upload` via the C3 USB-C data connector with the battery circuit disconnected. Wi-Fi setup is optional. BLE works without a password.
4. Check the [receiver](tools/receive.py) and calibrate the readings against a meter. The OLED needs continuous power while visible.

## Files and reproduction

Edit [parts.csv](parts.csv) after checking live listings. Run `python -m pip install Markdown` and `python site/build.py` from the repository root. The build totals the complete basket, refuses totals above €20 and generates BOM.md, site/index.html and the standalone Cloudflare module site/worker.mjs. Serve locally with `python -m http.server 8000 -d site`. Upload worker.mjs as an ES module to the existing micro-sat Worker to publish.

Render with Blender 4.3 on Linux with DejaVu Sans Mono installed. Run `blender -b -t 4 -P cad/render.py`, then `convert site/satellite.png -quality 95 site/satellite.webp` and rebuild. For CAD, open [sat.scad](cad/sat.scad) in OpenSCAD. The translucent board volumes are placement references. Generate individual parts with e.g. `openscad -D 'part="deck"' -o cad/deck.stl cad/sat.scad`.
