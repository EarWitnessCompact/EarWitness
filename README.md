<div align="center">

# Earwitness compact

**A smaller, simpler recorder board in the spirit of the reSpeaker Clip.<br>Bluetooth, two microphones, a microSD card, and nothing you don't need.**

<a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-0f1012?style=flat-square"></a>
<img alt="Status: design, not built yet" src="https://img.shields.io/badge/status-design%2C%20not%20built%20yet-b45309?style=flat-square">
<img alt="KiCad 10" src="https://img.shields.io/badge/KiCad-10-0f1012?style=flat-square">
<img alt="nRF5340" src="https://img.shields.io/badge/MCU-nRF5340-0f1012?style=flat-square">

[Website](https://earwitnesscompact.github.io/EarWitness/) · [Build one](build/ASSEMBLY.md) · [What's on the board](#whats-on-the-board) · [Status](#status) · [Rebuild the files](#rebuild-the-files) · [日本語](README.ja.md)

<br>

<img src="docs/media/board-top.png" width="300" alt="Earwitness compact, top side: the nRF5340 module footprint at the top, USB-C socket in a notch on the left edge, power parts at the bottom right">
<img src="docs/media/board-bottom.png" width="300" alt="Earwitness compact, bottom side: two microphones at the top corners, microSD socket at the bottom, battery socket at the bottom right">

<sub>KiCad renders of the 33 × 33 mm board, top and bottom. Parts without a 3D model in KiCad (the module, the microphones, the microSD socket, the USB-C socket, the battery connector) show as bare pads.</sub>

</div>

Earwitness compact is a circuit board for an all-day voice recorder you wear. It keeps the core of [Seeed Studio's reSpeaker Clip](https://github.com/Seeed-Studio/reSpeaker_Clip): an nRF5340, two digital microphones, recording to a microSD card, and Bluetooth to the phone. It leaves out the Wi-Fi chip, the display, the vibration motor and the power-management IC. What remains is a 4-layer board that standard PCB assembly services can build, a 59 × 37.2 × 7.0 mm case that clips to clothing or sticks to steel with magnets, and a patch that cuts the official firmware down to match. The [assembly guide](build/ASSEMBLY.md) ([日本語](build/ASSEMBLY.ja.md)) takes you from ordering the board to the finished device.

> [!IMPORTANT]
> **This is a design. Nothing has been built yet.** The board passes every design check, the firmware compiles, and the files are ready to quote. No board has been made, and no measurement on real hardware exists. Numbers below are labeled as datasheet values, calculations or estimates.

## Features

- **Same brain as the Clip.** An nRF5340 module (Raytac MDBT53-1M) that comes with radio certification, so the board itself needs no RF design beyond keeping the antenna area clear.
- **Two microphones on one bus.** Two TDK InvenSense T3902 PDM microphones share a clock and data line, split into left and right channels.
- **Records to microSD.** The card sits on its own switched power rail. Its switch has a discharge function, so turning the card off really resets it.
- **Simple power.** A linear charger (TI BQ25101, about 90 mA), a 3.3 V buck converter (TI TPS628438) and three load switches, one each for the card, the microphones and the flash. A thermistor, linked to the side of the battery by a gap pad, stops charging when the cell gets too hot or too cold.
- **Built the normal way.** 4 layers, 0.8 mm thick, through-hole vias only, smallest passive 0402. No microvias and no via-in-pad, so it fits JLCPCB's standard assembly.
- **Generated, not drawn.** The placement, the schematic, the panel and the fab files all come from Python scripts. Change one and run it again.

### What's left out, compared with the reSpeaker Clip

Dropping these parts loses features. Here is what goes:

| Removed | What you lose | What's left |
|---|---|---|
| Wi-Fi (nRF7002) | Fast file sync over Wi-Fi, LAN streaming, the Wi-Fi AT commands | Bluetooth (slower) and USB mass storage |
| OLED display | All on-screen status | Two LEDs (red and green) |
| Vibration motor | Haptic feedback | — |
| nPM1300 PMIC | Coulomb-counting fuel gauge, ship mode | Battery level from voltage (less accurate); nRF5340 System OFF instead of ship mode |

## What's on the board

| | Part | Notes |
|---|---|---|
| **MCU and radio** | Raytac MDBT53-1M (nRF5340) | Customer supplied: bought from DigiKey and sent to the assembler |
| **Microphones** | 2 × TDK InvenSense T3902 (PDM) | Bottom port, sound holes through the board |
| **Storage** | microSD socket (SPI) and 8 MB NOR flash (W25Q64) | Each on its own load switch |
| **Charging** | TI BQ25101, about 90 mA (R4 = 1.5 kΩ, 0.5 C) | Thermistor (10 kΩ, B 3380) linked to the battery's side by a gap pad |
| **3.3 V** | TI TPS628438 buck, 1 µH | Footprint for an optional LDO on the microphone rail, not fitted |
| **Load switches** | 3 × TI TPS22916 | The microSD one has quick output discharge |
| **USB and power in** | USB-C (Amphenol 12401948E412A, mid-mount), 5 V sink only: 5.1 kΩ on CC1 and CC2, no USB PD. 0.5 A fuse, 6 V ESD diode (Littelfuse SP1005) | Replaced the pogo pads on 2026-12-21 |
| **Battery** | EEMB LP402030 (31 × 20.5 × 4.3 mm max, 180 mAh min), on a polarised Molex Pico-EZmate 2-pin socket | Cannot be plugged in backwards |
| **Other** | One top-push button (pressed through the case), two LEDs, 32.768 kHz crystal (7 pF), test pads for SWD | |

| Board | |
|---|---|
| Size | 33 × 33 mm, corner radius 3 mm. **This is the board, not the finished device.** |
| Stackup | 4 layers, 0.8 mm: signal / GND / 3.3 V / signal |
| Rules | 0.10 mm tracks and gaps, 0.3 / 0.5 mm vias |
| Antenna area | Full board width × 3.7 mm kept free of copper on every layer (per Raytac) |
| Assembly | Both sides. Panel of 2 × 2 with mouse bites, 82 × 82 mm |
| Finished device | 59.0 × 37.2 × 7.0 mm, the battery beside the board (stack-up, not measured) |

## Status

| Check | Result |
|---|---|
| KiCad DRC | 0 violations, 0 unconnected |
| Schematic vs. board | 0 differences |
| ERC | 0 errors |
| JLCPCB manufacturing rules (board, and 2 × 2 panel) | 0 / 0 |
| Footprints of the module, the flash and the microphones | Checked against each manufacturer's drawing |
| Circuit review | Each part's pins and support circuit checked against its datasheet or reference design |
| Firmware | Compiles with NCS v3.3.0, no warnings. **Not run on hardware.** |
| Online DFM check and quotes from assemblers | Done, 20 Dec 2026 (see below) |
| Case | Front cover, back shell, clip plate and keeper, STL in `docs/stl/`. No part touches the KiCad model (3D check); **not printed or test-fitted** |
| Re-check after the B1 layout | DRC, ERC, copper, interference, thermal, acoustic, magnets: [`earwitness/b1_20261221/`](earwitness/b1_20261221/再検証_B1_20261221.md) (Japanese) |

**Quotes for 8 assembled boards (20 Dec 2026).** Nothing has been ordered. These quotes are for the board before the 21 Dec changes (USB-C, battery connector, B1 layout); it has not been re-quoted. The cost per device is broken down in [build/BOM.md](build/BOM.md).

| Assembler | Quote | Conditions |
|---|---:|---|
| JLCPCB | $371.19 | PCB $84.45, parts $110.13, assembly $164.11, DHL $12.50 (estimate). Excludes the radio module and its placement |
| PCBWay | $198.52 + parts | Parts priced after their review |
| NextPCB | $421.50 + shipping | Parts included, radio module excluded. Under review |

Before the quotes, my own estimate for JLCPCB was $385–492 with the module supplied by the customer; see [the estimate](earwitness/sourcing/estimate/estimate_20261220.md).

## Case

The B1 layout puts the battery beside the board, not behind it: 59.0 × 37.2 × 7.0 mm, about 17 g (estimated). The microphones are at the top edge, USB-C opens on the left side and the microSD slot on the bottom edge. Two 8 × 2 mm magnets in the flat back hold it on steel, on a clip plate (a spring leaf for pockets and plackets), or to a keeper on the other side of the fabric.

| Part | File | Print |
|---|---|---|
| Front cover, with a flexing tongue over the button | `docs/stl/earwitness_compact_front_cover.stl` | face down, PETG |
| Back shell, with magnet pockets | `docs/stl/earwitness_compact_back_shell.stl` | back down |
| Clip plate | `docs/stl/earwitness_compact_clip.stl` | on its side |
| Keeper | `docs/stl/earwitness_compact_keeper.stl` | flat |

All four come from `docs/src/case.py`, which also checks them against the KiCad model and renders the pictures. The earlier stacked concepts (A–D, 37.2 × 37.2 × 11.95 mm) and why B1 was chosen are in [the shape study](earwitness/fix_20261221/形状検討_20261221.md) and [report/decision_log.md](report/decision_log.md).

### Firmware settings that the board depends on

If any of these is missing, the board won't work properly. They're also listed in [`firmware_scope_20261220.md`](earwitness/firmware_scope_20261220.md), section 7.

1. **32 kHz crystal load capacitance: 7 pF, internal.** There are no external load capacitors. Without this setting, Zephyr assumes external ones and the crystal runs fast. It's set in two places: [`trial_earwitness.overlay`](earwitness/firmware/trial_earwitness.overlay) (`load-capacitance-picofarad = <7>`) and [`trial_earwitness.conf`](earwitness/firmware/trial_earwitness.conf) (`CONFIG_CLIP_LFXO_INTCAP=2`, because the Clip application rewrites INTCAP after boot).
2. Internal pull-ups on the charge-status and button pins.
3. ADC acquisition time of at least 20 µs for the battery voltage (the divider is high-impedance).
4. Wait at least 10 ms after turning off the microSD power before turning it back on.
5. While the microSD card or the flash is powered off, drive its signal lines low or leave them as inputs.
6. No PWM on the LEDs.

## Rebuild the files

You need [KiCad 10](https://www.kicad.org/), [Freerouting 2.6](https://github.com/freerouting/freerouting) and a Java 25 runtime (Freerouting 2.6 needs class file version 69). Put Freerouting in `earwitness/hw/tools/`. Run the scripts with KiCad's own Python.

```sh
cd earwitness/hw
PY=<KiCad's python3>      # macOS: KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
$PY gen_pcb.py place pcb/earwitness_placed.kicad_pcb                                   # parts, nets, zones, keep-outs
$PY gen_pcb.py dsn   pcb/earwitness_placed.kicad_pcb pcb/earwitness.dsn --in1-static         # export for the autorouter
java -jar tools/freerouting-2.6.0.jar -de pcb/earwitness.dsn -do pcb/earwitness.ses -mp 60 -mt 4
$PY gen_pcb.py ses   pcb/earwitness_placed.kicad_pcb pcb/earwitness.ses pcb/earwitness.kicad_pcb   # import the routes
# what the autorouter leaves open (2026-12-21: TS, CHG_N): grid router, then add
$PY gen_pcb.py obstacles pcb/earwitness.kicad_pcb pcb/obstacles.json
VIACOST=120 python3 grid_route.py pcb/obstacles.json '[{"net":"TS","a":["B",16.71,12.8],"b":["F",26.8,24.4]},{"net":"CHG_N","a":["F",13.4,6.75],"b":["F",26.8,24.8]}]' pcb/hand_routes.json
# (the committed hand_routes.json has CHG_N's first via moved by hand, clear of U1 pad 7)
$PY gen_pcb.py hand  pcb/earwitness.kicad_pcb pcb/hand_routes.json pcb/earwitness.kicad_pcb
$PY gen_sch.py sch   pcb/earwitness.kicad_pcb pcb/earwitness.kicad_sch                       # schematic from the board
kicad-cli sch export netlist --format kicadsexpr -o pcb/earwitness_sch.net pcb/earwitness.kicad_sch
$PY gen_sch.py paths pcb/earwitness.kicad_pcb pcb/earwitness_sch.net                         # link symbols and footprints
kicad-cli pcb drc --schematic-parity --refill-zones --save-board pcb/earwitness.kicad_pcb
$PY gen_panel.py pcb/earwitness.kicad_pcb dfm/panel/earwitness_panel.kicad_pcb               # 2 x 2 panel
$PY gen_fab.py   dfm/panel/earwitness_panel.kicad_pcb dfm/out                          # Gerbers, drill, BOM, CPL
```

The firmware is a patch on the [official reSpeaker Clip firmware](https://github.com/Seeed-Studio/reSpeaker_Clip):

```sh
git clone https://github.com/Seeed-Studio/reSpeaker_Clip earwitness/firmware/src
cd earwitness/firmware/src && patch -p1 < ../patches/earwitness-feature-cut.patch && cd ..
NCS_TOOLCHAIN=<folder with ncs-v3.3.0, zephyr-sdk-0.17.0 and venv> \
  ./build_trial.sh earwitness clip/nrf5340/cpuapp \
  -DEXTRA_CONF_FILE=$PWD/trial_earwitness.conf -DEXTRA_DTC_OVERLAY_FILE=$PWD/trial_earwitness.overlay \
  -Dmcuboot_EXTRA_CONF_FILE=$PWD/mcuboot_earwitness.conf -Dmcuboot_EXTRA_DTC_OVERLAY_FILE=$PWD/mcuboot_earwitness.overlay
```

The patch applies cleanly to upstream commit `ea4e9f2` (2026-12-18). If a later upstream change breaks it, run `git checkout ea4e9f2` first.

## Known limitations

- Nothing has been built or measured. Battery life, audio quality and the crystal's accuracy are all unknown until a prototype exists.
- The firmware builds for the reSpeaker Clip board with an overlay that stands in for Earwitness compact. A proper Earwitness compact board definition still has to be written.
- The LED status display replaces the Clip's OLED screen. It has only been compiled, not run.
- While charging, the thermistor reads 2–3 K warmer than the cell (simulated), so the cold cut-off acts late. Don't charge below about 5 °C.
- With no Wi-Fi, getting recordings off the device means Bluetooth (slow) or USB.
- One of the parts, the microSD load switch with discharge (TPS22916CYFPR), had only 27 in stock at JLCPCB on 2026-12-20.
- The case has not been printed. The front cover is a press fit with no snap or screw.
- Recording time is about 15 hours by calculation; nothing is measured. The full list is in [build/SAFETY.md](build/SAFETY.md).
- The design notes are in Japanese.

## Repository layout

| Path | What |
|---|---|
| `earwitness/hw/gen_pcb.py` | The board: parts, nets, placement, zones and rules, plus autorouter import and export |
| `earwitness/hw/gen_sch.py` | Schematic generated from the board, and the links between them |
| `earwitness/hw/gen_panel.py`, `gen_fab.py`, `make_upload_kits.py` | 2 × 2 panel, fab files, and upload sets for JLCPCB, PCBWay and NextPCB |
| `earwitness/hw/pcb/` | KiCad project: board, schematic (also as PDF), custom footprints, check reports |
| `earwitness/hw/dfm/` | JLCPCB rule file, Gerbers, BOM and pick-and-place |
| `earwitness/hw/verify/` | Inner-layer analysis and helper scripts |
| `earwitness/firmware/` | Firmware patch, overlay, Kconfig fragment and build script |
| `earwitness/sourcing/` | Part lookups (JLCPCB, 2026-12-20) and the cost estimate |
| `earwitness/*.md` | Design notes: circuit, routing, pre-production checks, firmware scope (Japanese) |
| `earwitness/verification_20261221/`, `earwitness/fix_20261221/`, `earwitness/b1_20261221/` | Verification of the design, the fixes made from it, and the re-check after the B1 layout, with the check scripts (Japanese) |
| `build/` | Assembly guide (English and Japanese), parts and cost, safety and known limits, licenses |
| `report/` | Formal report of the study (Japanese) and a log of decisions and dead ends |
| `docs/` | The website (GitHub Pages); `docs/stl/` case parts, `docs/src/case.py` the script that makes the case, its renders and the exploded view |

## Credits

- [reSpeaker Clip](https://github.com/Seeed-Studio/reSpeaker_Clip) by Seeed Studio (Apache-2.0): the firmware this project cuts down, and the product it follows.
- [Omi](https://github.com/BasedHardware/omi) by Based Hardware (MIT): the simplified power design (charger, buck and load switches) is borrowed from Omi's open hardware.
- [KiCad](https://www.kicad.org/) and its libraries, and [Freerouting](https://github.com/freerouting/freerouting).

This project isn't affiliated with or endorsed by Seeed Studio. reSpeaker is a trademark of Seeed Technology.

## License

Hardware and documentation: [MIT](LICENSE) © 2026 Takuma Masuda. The firmware patches in `earwitness/firmware/patches/` are Apache-2.0, like the code they modify. Details, and what comes from the reSpeaker Clip: [build/LICENSES.md](build/LICENSES.md).
