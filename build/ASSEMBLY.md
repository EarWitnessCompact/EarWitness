# Build an Earwitness compact

[日本語](ASSEMBLY.ja.md) · [Parts and cost](BOM.md) · [Safety and known limits](SAFETY.md) · [Licenses](LICENSES.md)

> [!WARNING]
> **Nobody has built one yet.** These steps come from the design files, a 3D interference check and simulations. Every picture is a render of the CAD model, not a photo. Expect to find problems on the first build, and write them down: that is how the design gets fixed.

## What you end up with

A recorder 59.0 × 37.2 × 7.0 mm and about 17 g (estimated), that clips to a shirt or sticks to steel with magnets. It records the two microphones to a microSD card, about 15 hours on a charge (calculated, not measured), and charges over USB-C.

![The finished device, front](../docs/media/views/ec_front.webp)

## The parts

![Exploded view with numbered parts](img/exploded.webp)

| # | Part | Size | What it does |
|---|---|---|---|
| 1 | Front cover | 59.0 × 37.2 mm, 5.4 mm with the lip and the button mark. PETG | Two 0.8 mm microphone ports on bosses, an LED window, and a tongue cut into the cover that presses the button. Top half of the USB-C opening |
| 2 | Circuit board | 33 × 33 × 0.8 mm, 4 layers, parts on both sides | Everything electronic. Made and assembled by a board maker |
| 3 | Battery | 31 × 20.5 × 4.3 mm max. EEMB LP402030, 180 mAh min | Sits beside the board in its own bay. Plugs into the board with a keyed 2-pin plug |
| 4 | Gap pad | about 2.8 × 2.6 mm, 2 mm thick, about 3 W/mK | Links the temperature sensor (RT1) to the side of the battery, through a window in the divider |
| 5 | Back shell | 59.0 × 37.2 × 3.15 mm. PETG | Rails that hold the board, the battery bay, two magnet pockets, the microSD slot and the bottom half of the USB-C opening |
| 6 | Magnets ×2 | 8 mm × 2 mm, N42 | Glued in the back shell. They hold the device on steel, on the clip plate, or to the keeper through fabric |
| 7 | Clip plate | 36.4 × 37.4 mm, 6.7 mm deep with the clip. PETG, plus 2 magnets | Snaps onto the back by its magnets and a lip over the top edge. Its spring leaf grips a pocket or a placket |
| 8 | Keeper | 36.2 × 13.0 × 3.0 mm. PETG, plus 2 magnets | Goes on the other side of the fabric, so the device holds on without a clip |

## Step 1 — Order the boards

**You need:** the Gerber zip, BOM and CPL from [`earwitness/hw/dfm/`](../earwitness/hw/dfm/), and an account with an assembler.

| Setting | Value |
|---|---|
| Files | `earwitness_gerbers_20261221.zip`, `out/bom_jlc.csv`, `out/cpl_jlc.csv` (or the kits in `dfm/upload/` for PCBWay and NextPCB, made by `make_upload_kits.py`) |
| Board | 4 layers, 0.8 mm, panel 85.0 × 82.0 mm with 4 boards (2 × 2, mouse bites). Order panels: 2 panels = 8 boards |
| Finish | ENIG recommended: the 0.4 mm-pitch chip-scale parts and the module's pads need a flat finish |
| Assembly | Both sides |
| Module U1 | Not stocked by JLCPCB. Buy the Raytac MDBT53-1M (DigiKey) and send it to the assembler as a consigned part, or pre-order it through the assembler |

**Easy to get wrong**

- **Forgetting the module.** The quote looks complete without it. Without U1 the board does nothing.
- **U4 (TPS22916CYFPR) and D2 (TPD2E2U06) run low** at LCSC. Check stock before you pay; see [BOM.md](BOM.md) for what to fit instead.
- **Accept the assembler's rotation check.** Look at the 3D preview: the module's antenna end goes to the board edge with no copper; U2, U4–U6 are tiny ball-grid parts whose dot must match.
- The 2026-12-20 quotes in [BOM.md](BOM.md) were for an earlier version of the board. Get a new quote.

## Step 2 — Get the other parts

**You need:** the "off the board" list in [BOM.md](BOM.md): the battery, a Pico-EZmate plug and two contacts, six 8 × 2 mm N42 magnets, a gap pad, 0.5 mm foam, PETG.

**Easy to get wrong**

- **A battery without a protection circuit.** Only buy cells with one.
- **A battery that is too big.** Measure it: at most 31.0 × 20.5 × 4.3 mm. A fatter cell will not close the case.
- **Magnets thicker than 2 mm** do not fit the pockets.

## Step 3 — Print the case

**You need:** a 3D printer and PETG. Files: [`docs/stl/`](../docs/stl/).

| File | Orientation | PETG |
|---|---|---:|
| `earwitness_compact_front_cover.stl` | Face down (already oriented) | 4.3 g |
| `earwitness_compact_back_shell.stl` | Back down | 4.0 g |
| `earwitness_compact_clip.stl` | On its side, so the leaf's layers run along its length | 4.7 g |
| `earwitness_compact_keeper.stl` | Flat | 1.3 g |

0.2 mm layers or finer, 100 % infill for the clip leaf.

**Easy to get wrong**

- **The button tongue fused shut.** The tongue in the front cover is cut free on three sides by 0.5 mm slots. If your printer bridges them, open them with a craft knife; the tongue must flex.
- **Elephant's foot on the front cover** narrows the lip and makes the cover hard to close. Use a brim-free first layer or file it.
- **Microphone ports blocked.** Push a 0.8 mm drill through each port by hand.

## Step 4 — Make the battery lead

**You need:** the battery, a Pico-EZmate housing (78172-0002) and two contacts, a crimper for 1.2 mm-pitch contacts (or fine pliers and solder), a multimeter, heat-shrink.

1. Cut the cell's leads to about 25 mm. They leave from the cell's lower end and run up the right edge of the board to the socket J3.
2. Crimp a contact to each lead and push them into the housing: **red (+) into the position that lands on pin 1**, marked **+** on the board's back.
3. Before plugging in, **check polarity with the multimeter** against the + and − marks next to J3.

**Easy to get wrong**

- **Reversed polarity.** The plug only goes in one way round, so a plug crimped the wrong way round connects the cell backwards. There is no protection on the board for this. Check twice.
- Shorting the cell leads while you work. Cut one lead at a time.

## Step 5 — Flash the firmware and test the bare board

Do this **before** the board goes into the case: the test pads are on the back of the board.

**You need:** a current-limited bench supply, a multimeter, an SWD debugger (J-Link or similar, 3.3 V), a 3.3 V USB-serial adapter, pogo pins or fine wires, the firmware build (see [the README](../README.md#rebuild-the-files)).

Test pads (back of the board, one row at y = 16.4 mm):

| Pad | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| Signal | +3V3 | SWDIO | SWCLK | RESET | GND | UART_TX | UART_RX |

### 5.1 Before power

- Under a magnifier: the module's antenna end at the board edge with no copper; no solder bridges on U2, U3, U4–U6; LEDs D3/D4 the right way round.
- With the meter on Ω, from each rail to GND: VBAT, +3V3, VBUS, +3V3_SD, +3V3_MIC, +3V3_FLASH should all read kΩ or more (rising as the capacitors charge). **Stop below 100 Ω.** F1 should read under 1 Ω. CC1 and CC2 of the USB-C socket: 5.1 kΩ each.

### 5.2 Power up from the bench, no battery

Connect the supply to J3: **+ to pin 1 at (29.1, 19.1) mm, − to pin 2 at (27.9, 19.1) mm**, both marked on the back. Raise the voltage in steps and hold each for 10 s.

| Step | Voltage | Current limit | Expect | Stop if |
|---|---|---|---|---|
| 1 | 0.5 V | 5 mA | < 0.1 mA | > 1 mA |
| 2 | 1.5 V | 10 mA | < 1 mA | > 5 mA |
| 3 | 2.5 V | 20 mA | a few mA; +3V3 ≈ 2.4–2.5 V | > 15 mA, anything warm |
| 4 | 3.7 V | 50 mA | **+3V3 = 3.30 V**; switched rails 0 V | > 30 mA, +3V3 > 3.4 V |
| 5 | 4.2 V | 50 mA | +3V3 = 3.30 V | as above |

### 5.3 Flash

1. Debugger to pads 1 (VTref), 2, 3, 4, 5. Supply at 3.7 V, limit 100 mA.
2. `nrfjprog --recover`, then program `merged.hex` (both cores).
3. Serial on pads 6 (board TX) and 7 (board RX), 115200 8N1. Reset: you should see MCUboot, then the application.

### 5.4 Check what works

| Check | How | Expect |
|---|---|---|
| Boot | serial log | no external-flash error; +3V3_FLASH = 3.3 V |
| Button | short press; 1 s press and release; long hold | status; recording starts; power off on release |
| LEDs | start and stop recording | green 0.75 s at start, green blinks every 2 s while recording, two green blinks at stop |
| Recording | FAT32 microSD in, record a minute | a file on the card; about 12 mA average (estimated) |
| Charging | 5 V on USB-C, supply still on J3 with a 100 Ω load across it | red LED while charging; about 90 mA into VBAT |
| Power off | after power-off, measure the supply current | about 10 µA expected (calculated) |
| Bluetooth | phone app | advertising visible |

**Easy to get wrong**

- **TX and RX swapped.** Pad 6 is the board's TX.
- **Forgetting `--recover`.** A new nRF5340 refuses to be programmed until it is unlocked.
- A supply that cannot sink current: when you test charging with the bench supply on J3, the charger pushes VBAT up. Put the 100 Ω load across it.

If a step trips its limit, switch off and follow the fault-finding order in the full procedure, [通電テスト手順書](../earwitness/verification_20261221/通電テスト手順書_20261221.md) (section 7, in Japanese).

## Step 6 — Put it together

**You need:** cyanoacrylate glue, tweezers, a leather punch or craft knife for the foam, the gap pad, a marker.

### 6.1 Magnets in the back shell

![Back shell with magnets](img/step1_magnets.webp)

1. **Mark the polarity first.** Stack all six magnets in one column. Draw a line down the side of the stack. Every magnet's top face now has the same pole.
2. Glue two magnets into the back shell's pockets, **marked face up** (towards the board).
3. Glue the clip plate's two magnets and the keeper's two magnets **marked face down** (towards the device).
4. Test before the glue sets: the clip plate and the keeper must pull onto the back of the shell, not push away.

**Easy to get wrong:** one magnet flipped. The clip then twists or will not sit. Fix it before the glue sets.

### 6.2 Board

![Board on its rails](img/step2_board.webp)

1. Cut two foam rings, 2.2 mm outside and 0.9 mm inside, from 0.5 mm closed-cell foam. Set them aside for 6.4.
2. Lay the board in the back shell, components on the back side facing down, USB-C socket in the left-edge notch, microSD socket at the bottom edge. It rests on the rails.

**Easy to get wrong:** forcing the board in at an angle and bending the USB-C socket. Drop it straight down.

### 6.3 Battery and gap pad

![Battery in its bay, leads under the board](img/step3_cell.webp)

1. Cut the gap pad to about 2.8 × 2.6 mm and press it through the window in the divider, so it touches RT1 on the board's back on one side and the battery's side on the other.
2. Lay the battery in its bay, leads at the bottom end.
3. Route the leads through the notch at the bottom of the divider and under the right edge of the board, up to J3. Plug in.

**Easy to get wrong**

- **Leads pinched by the front cover.** Keep them flat in the channel along the board's right edge.
- **The gap pad left out.** Charging still works, but the temperature cut-off then follows the board, not the battery.

### 6.4 Front cover

![Closed](img/step4_closed.webp)

1. Place a foam ring on each microphone port of the board (the two holes near the top corners).
2. Close the front cover, top edge (microphone end) first, and press until it sits flat all round. The cover is a press fit on its 1.2 mm lip: **there is no snap or screw.** Once the device works, hold the cover with a drop of glue at two corners (it can be cut open again), or tape the seam.
3. Press the button mark: you should feel the switch click.

**Easy to get wrong**

- **A foam ring slipping off its hole.** Then the microphone hears the inside of the case instead of the outside (simulated: the response falls off above about 4 kHz). Stick the rings to the cover's bosses with a dot of glue.
- **The button tongue resting on the switch.** If the switch is held down with the cover closed, sand the nub under the tongue.

## Step 7 — Final test

| Check | Expect |
|---|---|
| Charge from empty over USB-C | red LED, then green. About 2.5 h (calculated) |
| Record 10 minutes, case closed | file on the card; listen for rubbing or hum |
| Clip plate and keeper | both snap on; keeper holds through a shirt |
| On a steel surface | holds by itself |

## Wearing it

| Clip plate on a pocket | Magnets on steel | Keeper through fabric |
|---|---|---|
| ![Clipped to a pocket](../docs/media/views/ec_scene_pocket.webp) | ![On a steel surface](../docs/media/views/ec_scene_wall.webp) | ![With the keeper through fabric](../docs/media/views/ec_scene_keeper.webp) |

Simple 3D scenes at true scale, not photographs. When the device is under fabric, let the top edge (the microphone end) stick out above it.

![Clip plate on the back](img/step5_clip.webp)

## Record what you find

Write down, with the firmware version: the power-off current, the charging temperatures (RT1 against the battery surface), the Bluetooth range, how the recordings sound, how long the battery lasts. These are the numbers the design does not have yet. The list is in [SAFETY.md](SAFETY.md#known-limits).
