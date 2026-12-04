"""Generate KiCad 7 schematic for the ESP32-C3 + DRV8833 car controller (net labels at pins)."""
import sys, uuid
OUT = sys.argv[1]
PROJECT = "car_controller"
U = lambda: str(uuid.uuid4())
ROOT = U()
F = '(effects (font (size 1.27 1.27)))'
FH = '(effects (font (size 1.27 1.27)) hide)'

def pin(num, name, x, y, ang, length=2.54, ptype="passive"):
    return (f'(pin {ptype} line (at {x} {y} {ang}) (length {length}) '
            f'(name "{name}" {F}) (number "{num}" {F}))')

def libsym(name, ref, body, pins, graphics=""):
    x1, y1, x2, y2 = body
    rect = (f'(rectangle (start {x1} {y1}) (end {x2} {y2}) (stroke (width 0.254) (type default)) '
            f'(fill (type background)))') if body != (0, 0, 0, 0) else ""
    return (f'(symbol "car:{name}" (in_bom yes) (on_board yes)\n'
            f'  (property "Reference" "{ref}" (at 0 {y1 + 2.54} 0) {F})\n'
            f'  (property "Value" "{name}" (at 0 {y2 - 2.54} 0) {F})\n'
            f'  (property "Footprint" "" (at 0 0 0) {FH})\n'
            f'  (property "Datasheet" "" (at 0 0 0) {FH})\n'
            f'  (symbol "{name}_0_1" {rect} {graphics})\n'
            f'  (symbol "{name}_1_1" {" ".join(pins)}))')

# ---- Library symbols ----
esp_l = ["5V", "GND", "3V3", "GPIO4", "GPIO3", "GPIO2", "GPIO1", "GPIO0"]
esp_r = ["GPIO5", "GPIO6", "GPIO7", "GPIO8", "GPIO9", "GPIO10", "GPIO20", "GPIO21"]
esp_pins = [pin(i + 1, n, -15.24, 8.89 - i * 2.54, 0) for i, n in enumerate(esp_l)] + \
           [pin(i + 9, n, 15.24, 8.89 - i * 2.54, 180) for i, n in enumerate(esp_r)]
drv_l = ["IN1", "IN2", "VCC", "GND", "IN3", "IN4"]
drv_r = ["EEP", "OUT1", "OUT2", "OUT3", "OUT4", "ULT"]
drv_pins = [pin(i + 1, n, -12.7, 6.35 - i * 2.54, 0) for i, n in enumerate(drv_l)] + \
           [pin(i + 7, n, 12.7, 6.35 - i * 2.54, 180) for i, n in enumerate(drv_r)]
conn_pins = [pin(1, "1", -5.08, 1.27, 0), pin(2, "2", -5.08, -1.27, 0)]
cap_g = ('(polyline (pts (xy -2.032 0.762) (xy 2.032 0.762)) (stroke (width 0.508) (type default)) (fill (type none))) '
         '(polyline (pts (xy -2.032 -0.762) (xy 2.032 -0.762)) (stroke (width 0.508) (type default)) (fill (type none)))')
cpol_g = ('(rectangle (start -2.286 0.508) (end 2.286 1.016) (stroke (width 0) (type default)) (fill (type none))) '
          '(rectangle (start -2.286 -0.508) (end 2.286 -1.016) (stroke (width 0) (type default)) (fill (type outline))) '
          '(polyline (pts (xy -1.778 2.286) (xy -0.762 2.286)) (stroke (width 0) (type default)) (fill (type none))) '
          '(polyline (pts (xy -1.27 2.794) (xy -1.27 1.778)) (stroke (width 0) (type default)) (fill (type none)))')
cap_pins = [pin(1, "~", 0, 3.81, 270, 2.794), pin(2, "~", 0, -3.81, 90, 2.794)]

libs = [
    libsym("ESP32C3_SuperMini", "U", (-12.7, 11.43, 12.7, -11.43), esp_pins),
    libsym("DRV8833_Module", "U", (-10.16, 8.89, 10.16, -8.89), drv_pins),
    libsym("Screw_Terminal_2", "J", (-2.54, 2.54, 2.54, -2.54), conn_pins),
    libsym("C", "C", (0, 0, 0, 0), cap_pins, cap_g),
    libsym("Mini360_Buck", "U", (-7.62, 3.81, 7.62, -3.81),
           [pin(3, "IN+", -10.16, 1.27, 0), pin(4, "IN-", -10.16, -1.27, 0),
            pin(1, "OUT+", 10.16, 1.27, 180), pin(2, "OUT-", 10.16, -1.27, 180)]),
    libsym("C_Polarized", "C", (0, 0, 0, 0), cap_pins, cpol_g),
]

items = []
def place(lib, ref, value, x, y, pinmap, nc=(), fp="", off=15):
    """pinmap: {pin_number: (px, py, label, side)}  side 'L' or 'R' (label direction)."""
    pins_txt = " ".join(f'(pin "{n}" (uuid {U()}))' for n in pinmap)
    items.append(
        f'(symbol (lib_id "car:{lib}") (at {x} {y} 0) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid {U()})\n'
        f'  (property "Reference" "{ref}" (at {x + (0 if off > 6 else 6)} {y - off} 0) {F})\n'
        f'  (property "Value" "{value}" (at {x + (0 if off > 6 else 6)} {y + off} 0) {F})\n'
        f'  (property "Footprint" "{fp}" (at {x} {y} 0) {FH})\n'
        f'  (property "Datasheet" "" (at {x} {y} 0) {FH})\n'
        f'  {pins_txt}\n'
        f'  (instances (project "{PROJECT}" (path "/{ROOT}" (reference "{ref}") (unit 1)))))')
    for n, (px, py, lbl, side) in pinmap.items():
        ax, ay = round(x + px, 3), round(y - py, 3)
        if lbl is None:
            items.append(f'(no_connect (at {ax} {ay}) (uuid {U()}))')
        else:
            ang, just = (180, "right") if side == "L" else ((0, "left") if side == "R" else (90 if side == "U" else 270, "left"))
            items.append(f'(label "{lbl}" (at {ax} {ay} {ang}) (fields_autoplaced) '
                         f'(effects (font (size 1.27 1.27)) (justify {just} bottom)) (uuid {U()}))')

# ESP32-C3 Super Mini
esp_l_nets = ["+5V", "GND", "+3V3", "BIN2", "BIN1", None, "AIN2", "AIN1"]
pm = {str(i + 1): (-15.24, 8.89 - i * 2.54, n, "L") for i, n in enumerate(esp_l_nets)}
pm.update({str(i + 9): (15.24, 8.89 - i * 2.54, None, "R") for i in range(8)})
place("ESP32C3_SuperMini", "U1", "ESP32-C3 SuperMini", 76.2, 76.2, pm)

# DRV8833 module
drv_l_nets = ["AIN1", "AIN2", "VM", "GND", "BIN1", "BIN2"]
drv_r_nets = ["+3V3", "MA1", "MA2", "MB1", "MB2", None]
pm = {str(i + 1): (-12.7, 6.35 - i * 2.54, n, "L") for i, n in enumerate(drv_l_nets)}
pm.update({str(i + 7): (12.7, 6.35 - i * 2.54, n, "R") for i, n in enumerate(drv_r_nets)})
place("DRV8833_Module", "U2", "DRV8833 module", 160.02, 76.2, pm)

# Connectors
def conn(ref, val, x, y, n1, n2):
    place("Screw_Terminal_2", ref, val, x, y, {"1": (-5.08, 1.27, n1, "L"), "2": (-5.08, -1.27, n2, "L")}, off=4)
conn("J1", "BATT 4xAAA (VM)", 76.2, 127.0, "VM", "GND")
conn("J5", "9V BATTERY", 76.2, 147.32, "VIN9", "GND")
conn("J6", "ON/OFF SWITCH", 76.2, 165.1, "VIN9", "VSW")
place("Mini360_Buck", "U3", "Mini-360 buck (set 5.0V)", 182.88, 147.32,
      {"3": (-10.16, 1.27, "VSW", "L"), "4": (-10.16, -1.27, "GND", "L"),
       "1": (10.16, 1.27, "+5V", "R"), "2": (10.16, -1.27, "GND", "R")}, off=6)
conn("J3", "MOTOR A", 215.9, 68.58, "MA1", "MA2")
conn("J4", "MOTOR B", 215.9, 86.36, "MB1", "MB2")

# Capacitors
def capsym(lib, ref, val, x, y, ntop, nbot):
    place(lib, ref, val, x, y, {"1": (0, 3.81, ntop, "U"), "2": (0, -3.81, nbot, "D")}, off=2)
capsym("C_Polarized", "C1", "100-470uF 16V", 129.54, 127.0, "VM", "GND")
capsym("C_Polarized", "C2", "100uF 16V", 129.54, 147.32, "+5V", "GND")
capsym("C", "C3", "100nF", 152.4, 147.32, "+5V", "GND")

notes = [
    ("ESP32-C3 + DRV8833 WiFi car controller (single-sided, home etch)", 25.4, 22.86, 2.0),
    ("Firmware pins: AIN1=GPIO0  AIN2=GPIO1  BIN1=GPIO3  BIN2=GPIO4", 25.4, 30.48, 1.5),
    ("EEP (nSLEEP) tied to 3V3. ULT (nFAULT) not used. Avoid GPIO2/8/9 (strapping).", 25.4, 35.56, 1.5),
    ("9V -> switch -> Mini-360 buck (set to 5.0V BEFORE fitting) -> ESP32 5V. Switch OFF before plugging USB.", 25.4, 40.64, 1.5),
    ("Fit 100nF ceramic across each motor's terminals (on the motor).", 25.4, 45.72, 1.5),
]
for t, x, y, s in notes:
    items.append(f'(text "{t}" (at {x} {y} 0) (effects (font (size {s} {s})) (justify left bottom)) (uuid {U()}))')

sch = (f'(kicad_sch (version 20230121) (generator eeschema)\n(uuid {ROOT})\n(paper "A4")\n'
       f'(title_block (title "ESP32-C3 DRV8833 Car Controller") (date "2026-12-04") (rev "1"))\n'
       f'(lib_symbols\n' + "\n".join(libs) + ')\n' + "\n".join(items) +
       f'\n(sheet_instances (path "/" (page "1")))\n)\n')
open(OUT, "w").write(sch)
print("saved", OUT)
