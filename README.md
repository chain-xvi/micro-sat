# Micro-Sat v4

A €23.40 desk sensor with two 68 × 37 mm solar wings on a bamboo skewer. A 0.91″ white OLED shows temperature and cell voltage above two rolling graphs for relative brightness and estimated charge. A green LED blinks at every sample. The ESP32-C3 broadcasts readings over Bluetooth LE and can send them over Wi-Fi to a computer on your LAN.

[Live simulator](https://micro-sat.chain-48a.workers.dev/) · [Dutch shopping list](BOM.md) · [Wiring](WIRING.md) · [Build guide](BUILD.md) · [Firmware](src/main.cpp) · [Optional CAD](cad/)

![Micro-Sat v4 concept render](site/satellite.webp)

**Soldering required.** This is a prototype. Firmware compilation, simulator checks and CAD mesh validation do not establish physical fit, battery safety, analog accuracy, wireless range or runtime. Test before regular use.

## Standing hardware and robotics rule

Keep every hardware or robotics project at or below €20 total, including Dutch VAT and excluding shipping. Price whole purchase units and include every required new part. Use the cheapest functional low-level parts from TinyTronics.nl, Bits & Parts or HobbyElectronica.nl. Never use Amazon, expensive kits, or premium Adafruit or Waveshare boards where €1–€5 equivalents exist. Prefer simple DIY construction, reused materials, low-cost LCD or OLED displays and USB-C rechargeable power. Verify stock, prices and compatibility before recommending a build. Report a budget gap explicitly if a safe functional basket cannot be verified.

**Local exception for v4.** The €17.50 base retains its €20 cap. Two panels (€5), two 1N5822 Schottky diodes (€0.30) and one isolation switch (€0.60) bring the complete wing build to €23.40 under its approved €25 cap. Dutch VAT included, shipping excluded. Reuse the wood, wire, tools and cable listed in the [BOM](BOM.md).

## Charging

USB-C is primary. Turn both switches OFF before connecting USB. For supervised solar top-ups, unplug both cables, leave RUN off and turn SOLAR on. Parallel panels feed the protected TP4056 input through individual Schottky diodes. Their nominal 120 mA combined limit is far below the charger’s 1 A setting. Window light may produce no useful charging. See [solar checks](BUILD.md#04--check-the-window-supply) before use. The v3 firmware and packet format remain compatible. The photoresistor measures relative light, not charging power.

## Build

1. Read the [battery precautions](BUILD.md) first. Charge with an existing USB-A to USB-C cable, both switches OFF. C-to-C charging is unsupported. Use the specified 1S protection and a cell holder. Never solder onto a cell.
2. Follow the [pin map](WIRING.md). Use a scrap base and a stick, or print the optional parts. The illustration simplifies wire routes, PCB details and insulation.
3. Install PlatformIO Core. Run `pio run` and `pio run -t upload` via the C3 USB-C data connector with the battery circuit disconnected. Wi-Fi setup is optional. BLE works without a password.
4. Check the [receiver](tools/receive.py) and calibrate the readings against a meter. The OLED needs continuous power while visible.

## Files and reproduction

Edit [parts.csv](parts.csv) after checking live listings. Run `python -m pip install Markdown` and `python site/build.py` from the repository root. The build totals the complete basket, checks the €20 base and €25 wing limits and generates BOM.md, site/index.html and the standalone Cloudflare module site/worker.mjs. Serve locally with `python -m http.server 8000 -d site`. Upload worker.mjs as an ES module to the existing micro-sat Worker to publish.

Render with Blender 4.3 on Linux with DejaVu Sans Mono installed. Run `blender -b -t 4 -P cad/render.py`, then `convert site/satellite.png -quality 89 site/satellite.webp` and rebuild. For CAD, open [sat.scad](cad/sat.scad) in OpenSCAD. The translucent board volumes are placement references. Generate individual parts with e.g. `openscad -D 'part="deck"' -o cad/deck.stl cad/sat.scad`.
