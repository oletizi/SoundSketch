# Distributor BOMs: Mouser, Digi-Key, Tayda

Parts for building SoundSketch yourself from bare boards. Quantities are for
5 pedals: passives are rounded up to multiples of 10, and LEDs are doubled for
spares. To change the count, run `python3 hardware/distributors/make_bom.py <pedals>`.
The table in `make_bom.py` is the source; the CSVs are generated from it, and
the script refuses to write them unless every board designator is covered
exactly once.

| File | What it is |
| --- | --- |
| `soundsketch-bom.csv` | Every line, with designators, source and notes |
| `mouser.csv` | Upload to Mouser's BOM Tool; it matches on `Mfr Part Number` |
| `digikey.csv` | The same parts, for Digi-Key's BOM Manager |
| `tayda.csv` | Tayda SKUs: pots, toggles, footswitches, LEDs, bezels, power jack, enclosure, knobs, Daisy Seed sockets |

**Buy the electronics from Mouser *or* Digi-Key** (both files hold the same 22
lines), and **the mechanical parts from Tayda**. The Daisy Seed comes from
Electro-Smith or a synth shop. Hookup wire for the footswitches and the power
jack is not listed.

**If PCBWay assembles the boards, you only need `tayda.csv`** plus a Daisy
Seed; the assembled board already has everything in `mouser.csv`.

## Substitutions

Upstream's PCBWay/JLCPCB BOM uses several parts from LCSC-only makers. These
lines use a major-brand part that fits the same footprint instead; each note in
`soundsketch-bom.csv` says why it fits.

- **Q1:** onsemi MMBT2222ALT1G instead of SS8050.
- **D1:** Diodes 1N5819HW-7-F instead of 1N5817W.
- **D3, D4:** Diodes RS1MWF-7 instead of 1N4007W.
- **Resistors:** Yageo RC0805FR-07 instead of UNI-ROYAL.

## Checked, and not checked

- **Tayda:** each SKU, its stock and its price were read from Tayda's product
  pages on 2026-12-20. All were in stock.
- **Mouser and Digi-Key: stock was NOT checked.** Both sites refuse automated
  lookups, and no API key was available. The upload itself is the check:
  either BOM tool flags a part number it can't match or doesn't stock. The
  Digi-Key listing of RS1MWF-7 was seen in a web search, but nothing else
  was.
- **Assumptions to confirm against upstream's Tayda drill template:** 3 mm
  LEDs, 16 mm pots with 6.35 mm shafts, and mini toggles. Upstream's README
  links the template.
