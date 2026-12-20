"""Generate SoundSketch distributor BOMs (Mouser, Digi-Key, Tayda) for a full self-build.

    python3 hardware/distributors/make_bom.py [pedals]     (default 5)

The table below is the source. Running this script writes four CSVs next to it,
after checking that every footprint on hardware/pcb/Soundsketch.kicad_pcb (other
than the two power wire pads, which take bare wire) is covered by exactly one line.

Where a line's part differs from upstream's PCBWay/JLCPCB BOM, it is because
upstream's part comes from an LCSC-only maker that Mouser and Digi-Key do not
stock. The `note` column says what was substituted and why it fits.
"""
import csv, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.join(HERE, "..", "pcb", "Soundsketch.kicad_pcb")

# (refs, value/description, manufacturer, mpn, tayda_sku, note)
# tayda_sku set -> buy at Tayda; mpn set -> buy at Mouser or Digi-Key.
LINES = [
    ("U4", "Optoisolator, logic output, 6-pin SMD (MIDI in)", "Everlight", "H11L1S(TA)", "", "Upstream's part. onsemi H11L1SR2M is the same device if Everlight is short."),
    ("U3", "Dual audio op-amp, SOIC-8", "Texas Instruments", "OPA1652AIDR", "", ""),
    ("U2", "Quad op-amp, SOIC-14", "Microchip", "MCP6004T-I/SL", "", ""),
    ("U7", "Dual op-amp, SOIC-8", "Microchip", "MCP6002T-I/SN", "", ""),
    ("U5,U6", "Solid-state relay 1 Form A, SOP-4", "IXYS/Littelfuse", "CPC1018NTR", "", ""),
    ("U1", "5 V LDO regulator, SOT-223", "STMicroelectronics", "LD1117S50CTR", "", ""),
    ("K1,K2", "DPDT signal relay 5 V coil, SMD", "Omron", "G6K-2G-Y DC5", "", ""),
    ("Q1", "NPN transistor, SOT-23", "onsemi", "MMBT2222ALT1G", "", "Substitute for upstream's SS8050 (Changjiang, LCSC-only). 40 V / 600 mA; same SOT-23 B-E-C pinout as the board's Q_NPN_BEC symbol (pin 1 B, 2 E, 3 C)."),
    ("D1", "Schottky diode 1 A, SOD-123", "Diodes Inc", "1N5819HW-7-F", "", "Substitute for upstream's 1N5817W (TWGMC, LCSC-only). 40 V 1 A Schottky, SOD-123; slightly higher forward drop than a 1N5817."),
    ("D2", "Switching diode, SOD-123", "Diodes Inc", "1N4148W-7-F", "", "Upstream's 1N4148W from a major maker."),
    ("D3,D4", "Rectifier diode 1 kV 1 A, SOD-123F", "Diodes Inc", "RS1MWF-7", "", "Substitute for upstream's 1N4007W (Jingdao, LCSC-only). 1000 V 1 A in SOD-123F, the board's footprint; fast recovery, which is fine for its relay-coil flyback duty."),
    ("C1,C4,C7,C8,C11,C12,C15,C16", "10 uF 25 V X5R 0805", "Samsung", "CL21A106KAYNNNE", "", ""),
    ("C2,C3,C5,C6,C13,C14,C17", "100 nF 50 V X7R 0805", "Yageo", "CC0805KRX7R9BB104", "", ""),
    ("C9,C10", "2.2 nF 50 V C0G 0805", "Samsung", "CL21C222JBFNNNE", "", ""),
    ("R1,R2,R4,R5,R9,R10,R11,R12,R15,R16,R18", "2 M 1% 0805", "Yageo", "RC0805FR-072ML", "", "Yageo in place of upstream's UNI-ROYAL (LCSC-only); same value, size, tolerance."),
    ("R3,R6", "100 k 1% 0805", "Yageo", "RC0805FR-07100KL", "", "As above."),
    ("R7,R8", "3.3 k 1% 0805", "Yageo", "RC0805FR-073K3L", "", "As above."),
    ("R21,R22,R23,R24,R25", "1 k 1% 0805", "Yageo", "RC0805FR-071KL", "", "As above."),
    ("R20", "470 R 1% 0805", "Yageo", "RC0805FR-07470RL", "", "As above."),
    ("R17", "220 R 1% 0805", "Yageo", "RC0805FR-07220RL", "", "As above."),
    ("R13,R14", "100 R 1% 0805", "Yageo", "RC0805FR-07100RL", "", "As above."),
    ("J2,J4,J5,J9", "1/4in TRS jack, PCB (audio in/out, expression, MIDI)", "Neutrik", "NMJ6HCD2", "", ""),
    ("J6,J7", "20-pin female header 2.54 mm (Daisy Seed socket)", "Tayda", "", "A-1310", "Mouser/Digi-Key alternative: Sullins PPTC201LFBN-RC."),
    ("POT1,POT2,POT3,POT4,POT5,POT6", "10 k linear pot, 16 mm, PCB mount, 6.35 mm round shaft", "Alpha", "", "A-2969", "Alpha RV16AF-41-15R1-B10K. Footprint: 3 pins in a row at 5 mm, 1.5 mm holes. Upstream does not state the taper; linear assumed."),
    ("SW1,SW2,SW3", "Mini toggle SPDT ON-OFF-ON, solder lugs", "Dailywell", "", "A-3187", "ON-OFF-ON because the firmware reads an UP and a DOWN input per switch (include/soundsketch.h). Lug pitch on the board is about 4.7 mm."),
    ("FS1,FS2", "Footswitch SPST momentary, soft touch (wired to pads)", "Tayda", "", "A-1091", ""),
    ("LED1,LED2", "LED 3 mm red", "Tayda", "", "A-261", "3 mm as in the parent DaisySeedProjects 125B build; confirm against the hole size in upstream's Tayda drill template."),
]
# Off-board, no designator: (description, manufacturer/source, mpn, tayda_sku, per_pedal, note)
EXTRAS = [
    ("125B aluminium enclosure", "Tayda", "", "A-5165", 1, "Upstream links a Tayda custom-drill template for this box (README.md); ordering it drilled replaces this plain one."),
    ("Knob for 6.35 mm round shaft", "Tayda", "", "A-5608", 6, "Any 6.35 mm knob fits; this is one choice."),
    ("3 mm LED bezel, chrome", "Tayda", "", "A-661", 2, ""),
    ("DC power jack 2.1 mm, panel mount (wired to Pwr pads)", "Tayda", "", "A-6729", 1, "Standard pedal jack; wire it centre-negative."),
    ("Daisy Seed 65 MB", "Electro-Smith", "", "", 1, "Not sold by Mouser, Digi-Key or Tayda as far as was found; buy from Electro-Smith or a synth shop."),
]
PASSIVE = re.compile(r"^(R|C)\d")
HAND = ("Pwr_9v1", "Pwr_Gnd1")  # bare-wire pads


def board_refs():
    s = open(BOARD).read()
    return set(re.findall(r'\(property "Reference" "([^"]+)"', s))


def order_qty(refs, per, pedals):
    n = per * pedals
    if PASSIVE.match(refs.split(",")[0]):
        return -(-n // 10) * 10  # passives: round up to a multiple of 10
    if refs.startswith("LED"):
        return n * 2  # cheap; spares for breakage
    return n


def main():
    pedals = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    seen = {}
    for refs, *_ in LINES:
        for r in refs.split(","):
            if r in seen:
                sys.exit(f"{r} is on two lines")
            seen[r] = refs
    missing = board_refs() - set(seen) - set(HAND)
    extra = set(seen) - board_refs()
    if missing or extra:
        sys.exit(f"designators not covered: {sorted(missing)}; not on board: {sorted(extra)}")

    master, mouser, digikey, tayda = [], [], [], []
    for refs, desc, mfr, mpn, sku, note in LINES:
        per = len(refs.split(","))
        q = order_qty(refs, per, pedals)
        src = "Tayda" if sku else "Mouser or Digi-Key"
        master.append([refs, per, q, desc, mfr, mpn, sku, src, note])
        if mpn:
            mouser.append([mpn, mfr, q, refs, desc])
            digikey.append([mpn, mfr, q, refs, desc])
        if sku:
            tayda.append([sku, q, desc, refs])
    for desc, src, mpn, sku, per, note in EXTRAS:
        q = per * pedals
        master.append(["", per, q, desc, src, mpn, sku, "Tayda" if sku else src, note])
        if sku:
            tayda.append([sku, q, desc, ""])

    def write(name, header, rows):
        with open(os.path.join(HERE, name), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(header)
            w.writerows(rows)

    write("soundsketch-bom.csv", ["Designators", "Per pedal", f"Order qty ({pedals} pedals)", "Description",
                                  "Manufacturer", "Mfr part number", "Tayda SKU", "Buy from", "Note"], master)
    write("mouser.csv", ["Mfr Part Number", "Manufacturer", "Quantity", "Customer Part Number", "Description"], mouser)
    write("digikey.csv", ["Manufacturer Part Number", "Manufacturer", "Quantity", "Customer Reference", "Description"], digikey)
    write("tayda.csv", ["SKU", "Quantity", "Description", "Designators"], tayda)
    print(f"{len(LINES)} board lines + {len(EXTRAS)} off-board; {len(mouser)} Mouser/Digi-Key lines, "
          f"{len(tayda)} Tayda lines; quantities for {pedals} pedals")


if __name__ == "__main__":
    main()
