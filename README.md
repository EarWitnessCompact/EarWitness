<div align="center">

# Demi Clip

**A smaller, simpler recorder board in the spirit of the reSpeaker Clip.<br>Bluetooth, two microphones, a microSD card, and nothing you don't need.**

<a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-0f1012?style=flat-square"></a>
<img alt="Status: design, not built yet" src="https://img.shields.io/badge/status-design%2C%20not%20built%20yet-b45309?style=flat-square">
<img alt="KiCad 10" src="https://img.shields.io/badge/KiCad-10-0f1012?style=flat-square">
<img alt="nRF5340" src="https://img.shields.io/badge/MCU-nRF5340-0f1012?style=flat-square">

[Website](https://fialuxe.github.io/demi-clip/) · [What's on the board](#whats-on-the-board) · [Status](#status) · [Rebuild the files](#rebuild-the-files) · [日本語](README.ja.md)

<br>

<img src="docs/media/board-top.png" width="300" alt="Demi Clip, top side: the nRF5340 module footprint at the top, USB-C socket in a notch on the left edge, power parts at the bottom right">
<img src="docs/media/board-bottom.png" width="300" alt="Demi Clip, bottom side: two microphones at the top corners, microSD socket at the bottom, battery socket at the bottom right">

<sub>KiCad renders of the 33 × 33 mm board, top and bottom. Parts without a 3D model in KiCad (the module, the microphones, the microSD socket, the USB-C socket, the battery connector) show as bare pads.</sub>

</div>

Demi Clip is a circuit board for an all-day voice recorder you wear. It keeps the core of [Seeed Studio's reSpeaker Clip](https://github.com/Seeed-Studio/reSpeaker_Clip): an nRF5340, two digital microphones, recording to a microSD card, and Bluetooth to the phone. It leaves out the Wi-Fi chip, the display, the vibration motor and the power-management IC. What remains is a 4-layer board that standard PCB assembly services can build, plus a patch that cuts the official firmware down to match.

> [!IMPORTANT]
> **This is a design. Nothing has been built yet.** The board passes every design check, the firmware compiles, and the files are ready to quote. No board has been made, and no measurement on real hardware exists. Numbers below are labeled as datasheet values, calculations or estimates.

## Features

- **Same brain as the Clip.** An nRF5340 module (Raytac MDBT53-1M) that comes with radio certification, so the board itself needs no RF design beyond keeping the antenna area clear.
- **Two microphones on one bus.** Two TDK InvenSense T3902 PDM microphones share a clock and data line, split into left and right channels.
- **Records to microSD.** The card sits on its own switched power rail. Its switch has a discharge function, so turning the card off really resets it.
- **Simple power.** A linear charger (TI BQ25101, about 150 mA), a 3.3 V buck converter (TI TPS628438) and three load switches, one each for the card, the microphones and the flash. A thermistor under the battery stops charging when the cell gets too hot or too cold.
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
| **Charging** | TI BQ25101, about 150 mA | Thermistor (10 kΩ, B 3380) under the battery |
| **3.3 V** | TI TPS628438 buck, 1 µH | Footprint for an optional LDO on the microphone rail, not fitted |
| **Load switches** | 3 × TI TPS22916 | The microSD one has quick output discharge |
| **USB and power in** | USB-C (Amphenol 12401948E412A, mid-mount), 5 V sink only: 5.1 kΩ on CC1 and CC2, no USB PD. 0.5 A fuse, 6 V ESD diode (Littelfuse SP1005) | Replaced the pogo pads on 2026-12-21 |
| **Battery** | EEMB LP402030 (31 × 20.5 × 4.3 mm max, 180 mAh min), on a polarised Molex Pico-EZmate 2-pin socket | Cannot be plugged in backwards |
| **Other** | One button, two LEDs, 32.768 kHz crystal (7 pF), test pads for SWD | |

| Board | |
|---|---|
| Size | 33 × 33 mm, corner radius 3 mm. **This is the board, not the finished device.** |
| Stackup | 4 layers, 0.8 mm: signal / GND / 3.3 V / signal |
| Rules | 0.10 mm tracks and gaps, 0.3 / 0.5 mm vias |
| Antenna area | Full board width × 3.7 mm kept free of copper on every layer (per Raytac) |
| Assembly | Both sides. Panel of 2 × 2 with mouse bites, 82 × 82 mm |
| Thickness with a battery | 11.95 mm with the LP402030 cell (stack-up, not measured) |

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
| Case | Four printable concepts, STL in `docs/stl/`. Checked against the KiCad model for interference; **not printed or test-fitted** |

**Quotes for 8 assembled boards (20 Dec 2026).** Nothing has been ordered. These quotes are for the board before the 21 Dec changes (USB-C, battery connector); it has not been re-quoted.

| Assembler | Quote | Conditions |
|---|---:|---|
| JLCPCB | $371.19 | PCB $84.45, parts $110.13, assembly $164.11, DHL $12.50 (estimate). Excludes the radio module and its placement |
| PCBWay | $198.52 + parts | Parts priced after their review |
| NextPCB | $421.50 + shipping | Parts included, radio module excluded. Under review |

Before the quotes, my own estimate for JLCPCB was $385–492 with the module supplied by the customer; see [the estimate](demi/sourcing/estimate/estimate_20261220.md).

## Case

The board and the LP402030 cell fix the body at 37.2 × 37.2 × 11.95 mm. USB-C opens on the left side. Four ways to wear it are drawn as printable parts in `docs/stl/`, and none has been chosen yet: A Clip (a back clip for any shirt edge), B Tag (cord), C Pocket (rides in a chest pocket, microphones above the rim) and D Badge (ID card holder). Print the front cover face down and the back shell back down, in PETG; the clip prints on its side and is glued on. The parts come from `docs/src/concepts.py`, which also checks them against the KiCad model. The battery position is explained in [battery_check_20261221.md](demi/battery_check_20261221.md).

### Firmware settings that the board depends on

If any of these is missing, the board won't work properly. They're also listed in [`firmware_scope_20261220.md`](demi/firmware_scope_20261220.md), section 7.

1. **32 kHz crystal load capacitance: 7 pF, internal.** There are no external load capacitors. Without this setting, Zephyr assumes external ones and the crystal runs fast. It's set in two places: [`trial_demi.overlay`](demi/firmware/trial_demi.overlay) (`load-capacitance-picofarad = <7>`) and [`trial_demi.conf`](demi/firmware/trial_demi.conf) (`CONFIG_CLIP_LFXO_INTCAP=2`, because the Clip application rewrites INTCAP after boot).
2. Internal pull-ups on the charge-status and button pins.
3. ADC acquisition time of at least 20 µs for the battery voltage (the divider is high-impedance).
4. Wait at least 10 ms after turning off the microSD power before turning it back on.
5. While the microSD card or the flash is powered off, drive its signal lines low or leave them as inputs.
6. No PWM on the LEDs.

## Rebuild the files

You need [KiCad 10](https://www.kicad.org/), [Freerouting 2.6](https://github.com/freerouting/freerouting) and a Java 25 runtime (Freerouting 2.6 needs class file version 69). Put Freerouting in `demi/hw/tools/`. Run the scripts with KiCad's own Python.

```sh
cd demi/hw
PY=<KiCad's python3>      # macOS: KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
$PY gen_pcb.py place pcb/demi_placed.kicad_pcb                                   # parts, nets, zones, keep-outs
$PY gen_pcb.py dsn   pcb/demi_placed.kicad_pcb pcb/demi.dsn --in1-static         # export for the autorouter
java -jar tools/freerouting-2.6.0.jar -de pcb/demi.dsn -do pcb/demi.ses -mp 60 -mt 4
$PY gen_pcb.py ses   pcb/demi_placed.kicad_pcb pcb/demi.ses pcb/demi.kicad_pcb   # import the routes
# what the autorouter leaves open (2026-12-21: TS, CHG_N): grid router, then add
$PY gen_pcb.py obstacles pcb/demi.kicad_pcb pcb/obstacles.json
VIACOST=120 python3 grid_route.py pcb/obstacles.json '[{"net":"TS","a":["B",16.71,12.8],"b":["F",26.8,24.4]},{"net":"CHG_N","a":["F",13.4,6.75],"b":["F",26.8,24.8]}]' pcb/hand_routes.json
# (the committed hand_routes.json has CHG_N's first via moved by hand, clear of U1 pad 7)
$PY gen_pcb.py hand  pcb/demi.kicad_pcb pcb/hand_routes.json pcb/demi.kicad_pcb
$PY gen_sch.py sch   pcb/demi.kicad_pcb pcb/demi.kicad_sch                       # schematic from the board
kicad-cli sch export netlist --format kicadsexpr -o pcb/demi_sch.net pcb/demi.kicad_sch
$PY gen_sch.py paths pcb/demi.kicad_pcb pcb/demi_sch.net                         # link symbols and footprints
kicad-cli pcb drc --schematic-parity --refill-zones --save-board pcb/demi.kicad_pcb
$PY gen_panel.py pcb/demi.kicad_pcb dfm/panel/demi_panel.kicad_pcb               # 2 x 2 panel
$PY gen_fab.py   dfm/panel/demi_panel.kicad_pcb dfm/out                          # Gerbers, drill, BOM, CPL
```

The firmware is a patch on the [official reSpeaker Clip firmware](https://github.com/Seeed-Studio/reSpeaker_Clip):

```sh
git clone https://github.com/Seeed-Studio/reSpeaker_Clip demi/firmware/src
cd demi/firmware/src && patch -p1 < ../patches/demi-feature-cut.patch && cd ..
NCS_TOOLCHAIN=<folder with ncs-v3.3.0, zephyr-sdk-0.17.0 and venv> \
  ./build_trial.sh demi clip/nrf5340/cpuapp \
  -DEXTRA_CONF_FILE=$PWD/trial_demi.conf -DEXTRA_DTC_OVERLAY_FILE=$PWD/trial_demi.overlay \
  -Dmcuboot_EXTRA_CONF_FILE=$PWD/mcuboot_demi.conf -Dmcuboot_EXTRA_DTC_OVERLAY_FILE=$PWD/mcuboot_demi.overlay
```

The patch applies cleanly to upstream commit `ea4e9f2` (2026-12-18). If a later upstream change breaks it, run `git checkout ea4e9f2` first.

## Known limitations

- Nothing has been built or measured. Battery life, audio quality and the crystal's accuracy are all unknown until a prototype exists.
- The firmware builds for the reSpeaker Clip board with an overlay that stands in for Demi Clip. A proper Demi Clip board definition still has to be written.
- The LED status display replaces the Clip's OLED screen. It has only been compiled, not run.
- The charge current (149 mA) is 0.83 C for the 180 mAh cell. Changing R4 to 1.5 kΩ (about 90 mA) is waiting for a decision.
- With no Wi-Fi, getting recordings off the device means Bluetooth (slow) or USB.
- One of the parts, the microSD load switch with discharge (TPS22916CYFPR), had only 27 in stock at JLCPCB on 2026-12-20.
- The enclosure isn't designed yet.
- The design notes are in Japanese.

## Repository layout

| Path | What |
|---|---|
| `demi/hw/gen_pcb.py` | The board: parts, nets, placement, zones and rules, plus autorouter import and export |
| `demi/hw/gen_sch.py` | Schematic generated from the board, and the links between them |
| `demi/hw/gen_panel.py`, `gen_fab.py`, `make_upload_kits.py` | 2 × 2 panel, fab files, and upload sets for JLCPCB, PCBWay and NextPCB |
| `demi/hw/pcb/` | KiCad project: board, schematic (also as PDF), custom footprints, check reports |
| `demi/hw/dfm/` | JLCPCB rule file, Gerbers, BOM and pick-and-place |
| `demi/hw/verify/` | Inner-layer analysis and helper scripts |
| `demi/firmware/` | Firmware patch, overlay, Kconfig fragment and build script |
| `demi/sourcing/` | Part lookups (JLCPCB, 2026-12-20) and the cost estimate |
| `demi/*.md` | Design notes: circuit, routing, pre-production checks, firmware scope (Japanese) |
| `demi/verification_20261221/`, `demi/fix_20261221/` | Verification of the design, and the fixes made from it, with the check scripts (Japanese) |
| `report/` | Formal report of the study (Japanese) and a log of decisions and dead ends |
| `docs/` | The website (GitHub Pages); `docs/stl/` case parts, `docs/src/` the scripts that make the case, renders and drawings |

## Credits

- [reSpeaker Clip](https://github.com/Seeed-Studio/reSpeaker_Clip) by Seeed Studio (Apache-2.0): the firmware this project cuts down, and the product it follows.
- [Omi](https://github.com/BasedHardware/omi) by Based Hardware (MIT): the simplified power design (charger, buck and load switches) is borrowed from Omi's open hardware.
- [KiCad](https://www.kicad.org/) and its libraries, and [Freerouting](https://github.com/freerouting/freerouting).

This project isn't affiliated with or endorsed by Seeed Studio. reSpeaker is a trademark of Seeed Technology.

## License

[MIT](LICENSE) © 2026 Takuma Masuda. The firmware patches in `demi/firmware/patches/` are Apache-2.0, like the code they modify.
