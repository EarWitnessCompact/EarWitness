# Licenses

| Part of the project | License | Files |
|---|---|---|
| **Hardware**: board design, generator scripts, fab files, case models | MIT, © 2026 Takuma Masuda ([LICENSE](../LICENSE)) | `earwitness/hw/`, `docs/src/`, `docs/stl/`, `earwitness/hw/dfm/` |
| **Firmware changes** | Apache License 2.0, because they modify Apache-2.0 code | `earwitness/firmware/patches/`, `earwitness/firmware/*.conf`, `*.overlay` |
| **Documentation and website** | MIT, © 2026 Takuma Masuda | `README*.md`, `build/`, `docs/index.html`, `docs/site.css`, `docs/show.js`, `docs/model/`, `docs/media/`, `earwitness/**/*.md`, `report/` |

## What comes from the reSpeaker Clip, and on what terms

| Taken from Seeed Studio's [reSpeaker Clip](https://github.com/Seeed-Studio/reSpeaker_Clip) | How | License |
|---|---|---|
| Firmware | Not copied into this repository. The patch (`earwitness-feature-cut.patch`) applies to upstream commit `ea4e9f2`, which you clone yourself. The patch contains changed and added upstream source lines, so it is a derivative work | Upstream: Apache License 2.0. The patch: Apache License 2.0 |
| The idea and the choice of the main chips (nRF5340, PDM microphones, microSD) | Design reference only. No upstream schematic, layout or CAD file was copied | — |
| Battery-connector pogo pads | Copied as an idea in an early version, removed on 21 Dec 2026 (USB-C instead) | — |
| Name and trademark | "reSpeaker" is a trademark of Seeed Technology. This project is not affiliated with or endorsed by Seeed Studio | — |

## Other sources

| Source | Used for | License |
|---|---|---|
| [three.js](https://threejs.org) r171, copied into `docs/vendor/three/` | The website's 3D model viewer | MIT ([docs/vendor/three/LICENSE](../docs/vendor/three/LICENSE)) |
| [Omi](https://github.com/BasedHardware/omi) | The power design (charger, buck, load switches) follows Omi's choice of parts. No files copied | MIT |
| KiCad standard libraries | Footprints and 3D models referenced by the board | CC-BY-SA 4.0 with an exception that lets you use them in your own designs without the design falling under CC-BY-SA |
| [Freerouting](https://github.com/freerouting/freerouting) 2.6.0 | Routing tool, run locally. Not included in the repository | GPL-3.0 (applies to the tool, not to its output) |
| Datasheets and vendor CAD files | Read to check footprints. Not included (see `.gitignore`); the design notes cite each by URL | Each vendor's terms |

If you build and sell a device from these files, keep the MIT notice with the hardware files, the Apache-2.0 notice with the firmware, and do not call the product a reSpeaker.
