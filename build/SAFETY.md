# Safety and known limits

> [!WARNING]
> No Earwitness compact has been built or tested. The points below come from the design and from calculation. Treat a first build as an experiment: charge it where you can watch it, on a non-flammable surface.

## Battery

- Use a cell **with a built-in protection circuit** (over-charge, over-discharge, short circuit). The board has no reverse-polarity protection of its own: the keyed Pico-EZmate plug is what stops a reversed cell.
- **Check the polarity of the plug before you first connect it.** The red wire must go to pin 1, marked **+** on the board's back. A plug crimped the wrong way round connects the cell backwards and can destroy the charger and the buck converter.
- Do not use a cell that is swollen, dented or has a cut wrapper. The bay leaves 0.7 mm above a 4.3 mm cell; a cell that has grown into that space should be replaced.
- Do not crush the device, puncture the cell, or leave it in a hot car or in direct sun.
- Remove the cell before you cut, drill or glue the case near it.

## Charging

- Charge over USB-C at 5 V. The board asks a charger for 5 V only (5.1 kΩ on CC1 and CC2), and a charger that follows the USB-C rules supplies only 5 V. A non-compliant charger that puts more than 6 V on VBUS can damage the board; the input has a 0.5 A fuse and a 6 V surge diode, nothing more.
- Charge current is about 90 mA (set by R4 = 1.5 kΩ), at most 97 mA within the charger's tolerance. That is 0.50–0.54 C for a 180 mAh LP402030. EEMB gives 0.5 C as the standard charge for its LP series (maker’s figure; the datasheet was not re-checked). If you want margin, fit R4 = 1.6 kΩ (about 84 mA, at most 91 mA).
- A 10 kΩ thermistor (RT1), linked to the side of the cell by a gap pad, stops charging when it reads too hot or too cold. **The simulation shows RT1 reading about 2–3 K warmer than the cell while charging**, because the charger warms the board. The hot cut-off therefore acts early (safe side), and the cold cut-off acts late. **Do not charge it below about 5 °C**, for example outdoors in winter.
- Calculated temperatures while charging (25 °C room): charger junction about 42 °C, cell about 27 °C. At 35 °C room: 52 °C and 37 °C. Not measured.
- Do not charge it while it is clipped inside clothing.

## Magnets

- The device holds six neodymium magnets (N42, 8 × 2 mm) once the clip plate and the keeper are counted.
- **Keep it away from pacemakers and other implanted medical devices.** Common guidance is to keep magnets at least 15 cm away; follow your doctor's or the device maker's advice.
- Keep magnets and the small parts away from children and pets. Two swallowed magnets can pinch the gut and are a medical emergency.
- Magnets can wipe magnetic-stripe cards and disturb mechanical watches and compasses. Do not keep it in a wallet.
- Neodymium magnets are brittle. Do not let two of them snap together from a distance; chips fly off.

## Recording other people

The device records continuously. Recording conversations can be illegal or need consent depending on where you are. Check the law where you use it.

## Known limits

| Limit | Detail |
|---|---|
| Recording time | **About 15 hours, calculated** (180–190 mAh, 12 mA average). Not measured |
| Not checked on hardware | Antenna range (with the cell, the magnets and your body near it); microphone noise and the effect of the case and fabric; the 32.768 kHz crystal's accuracy (internal 7 pF load); continuous writing to microSD; temperatures while charging; the button's feel and life; how well the magnets hold |
| Firmware | The patch builds for the reSpeaker Clip board definition with an overlay standing in for this board. A proper Earwitness compact board definition still has to be written. Nothing has run on this board |
| Battery level | Read from the cell voltage, so it is rough. There is no fuel gauge |
| Wi-Fi, display, vibration | Not on this board (see the README) |
| Microphones under fabric | If the microphone end is under cloth, high frequencies drop by a few dB and the cloth rubs on the ports. Let the top edge stick out above the fabric |
| Case closure | The front cover is a press fit with no snap or screw. How well it stays shut has not been tried; the guide suggests a drop of glue |
| Thick clothing | With the keeper through 3 mm of fabric the magnets hold with 1.7 times the margin we aimed for (calculated). Use the clip plate on coats |
