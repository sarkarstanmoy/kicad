"""Generate single-sided home-etch PCB for ESP32-C3 Super Mini + DRV8833 car controller.
All copper on B.Cu. Components on top. Coordinates in mm (local), offset onto page.
"""
import sys, pcbnew
from pcbnew import FromMM, VECTOR2I

OUT = sys.argv[1]
OX, OY = 50.0, 50.0          # page offset
ROW_ESP = 15.24              # ESP32-C3 Super Mini header row spacing (measure!)
ROW_DRV = 15.24              # DRV8833 module header row spacing (measure!)

def P(x, y): return VECTOR2I(FromMM(x + OX), FromMM(y + OY))

board = pcbnew.NewBoard(OUT)
ds = board.GetDesignSettings()
ds.m_NetSettings.m_DefaultNetClass.SetClearance(FromMM(0.6))
ds.m_NetSettings.m_DefaultNetClass.SetTrackWidth(FromMM(1.0))
ds.m_TrackMinWidth = FromMM(0.8)
ds.m_CopperEdgeClearance = FromMM(0.5)

nets = {}
def net(name):
    if name not in nets:
        n = pcbnew.NETINFO_ITEM(board, name)
        board.Add(n)
        nets[name] = n
    return nets[name]

def silk_text(fp, txt, x, y, size=1.0, layer=pcbnew.F_SilkS):
    t = pcbnew.FP_TEXT(fp)
    t.SetText(txt)
    t.SetLayer(layer)
    t.SetTextSize(VECTOR2I(FromMM(size), FromMM(size)))
    t.SetTextThickness(FromMM(size * 0.15))
    t.SetPosition(P(x, y))
    fp.Add(t)
    t.SetLocalCoord()

def fp_rect(fp, x1, y1, x2, y2, layer=pcbnew.F_SilkS, w=0.15):
    for a, b in [((x1, y1), (x2, y1)), ((x2, y1), (x2, y2)), ((x2, y2), (x1, y2)), ((x1, y2), (x1, y1))]:
        s = pcbnew.FP_SHAPE(fp)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(P(*a)); s.SetEnd(P(*b))
        s.SetLayer(layer); s.SetWidth(FromMM(w))
        fp.Add(s)
        s.SetLocalCoord()

def make_fp(ref, value, x, y):
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference(ref); fp.SetValue(value)
    fp.SetPosition(P(x, y))
    fp.Reference().SetPosition(P(x, y))
    fp.Value().SetPosition(P(x, y))
    fp.Value().SetVisible(False)
    fp.Reference().SetLayer(pcbnew.F_Fab)
    board.Add(fp)
    return fp

def add_pad(fp, num, x, y, netname, shape="oval", size=(1.8, 2.6), drill=1.0):
    pad = pcbnew.PAD(fp)
    pad.SetNumber(str(num))
    pad.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
    pad.SetLayerSet(pcbnew.PAD.PTHMask())
    if shape == "oval":
        pad.SetShape(pcbnew.PAD_SHAPE_OVAL)
    elif shape == "rect":
        pad.SetShape(pcbnew.PAD_SHAPE_RECT)
    else:
        pad.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    pad.SetSize(VECTOR2I(FromMM(size[0]), FromMM(size[1])))
    pad.SetDrillSize(VECTOR2I(FromMM(drill), FromMM(drill)))
    fp.Add(pad)
    pad.SetPosition(P(x, y))
    pad.SetLocalCoord()
    if netname:
        pad.SetNet(net(netname))
    return pad

def track(netname, pts, w):
    for a, b in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(P(*a)); t.SetEnd(P(*b))
        t.SetWidth(FromMM(w)); t.SetLayer(pcbnew.B_Cu)
        t.SetNet(net(netname))
        board.Add(t)

# ---------------- U1: ESP32-C3 Super Mini (USB to the left) ----------------
EX, EY = 14.0, 12.0
esp_top = ["+5V", "GND", "+3V3", "BIN2", "BIN1", None, "AIN2", "AIN1"]   # 5V,GND,3V3,G4,G3,G2,G1,G0
esp_top_lbl = ["5V", "G", "3V3", "4", "3", "2", "1", "0"]
esp_bot_lbl = ["5", "6", "7", "8", "9", "10", "20", "21"]
u1 = make_fp("U1", "ESP32-C3 SuperMini", EX + 8.89, EY + ROW_ESP / 2)
for i in range(8):
    x = EX + i * 2.54
    add_pad(u1, i + 1, x, EY, esp_top[i], shape="rect" if i == 0 else "oval")
    add_pad(u1, i + 9, x, EY + ROW_ESP, None)
    silk_text(u1, esp_top_lbl[i], x, EY + 2.6, 0.9)
    silk_text(u1, esp_bot_lbl[i], x, EY + ROW_ESP - 2.6, 0.9)
fp_rect(u1, EX - 2.4, EY - 2.6, EX + 17.78 + 2.4, EY + ROW_ESP + 2.6)
silk_text(u1, "ESP32-C3 SuperMini", EX + 8.89, EY + ROW_ESP / 2 + 1.5, 1.0)
silk_text(u1, "<= USB", EX + 8.89, EY + ROW_ESP / 2 - 1.2, 1.0)

# ---------------- U2: DRV8833 module ----------------
DX, DY = 42.0, 12.0
drv_in = ["AIN1", "AIN2", "VM", "GND", "BIN1", "BIN2"]          # IN1,IN2,VCC,GND,IN3,IN4
drv_in_lbl = ["IN1", "IN2", "VCC", "GND", "IN3", "IN4"]
drv_out = ["+3V3", "MA1", "MA2", "MB1", "MB2", None]            # EEP,OUT1,OUT2,OUT3,OUT4,ULT
drv_out_lbl = ["EEP", "OUT1", "OUT2", "OUT3", "OUT4", "ULT"]
u2 = make_fp("U2", "DRV8833 module", DX + 6.35, DY + ROW_DRV / 2)
for i in range(6):
    x = DX + i * 2.54
    add_pad(u2, i + 1, x, DY, drv_in[i], shape="rect" if i == 0 else "oval")
    add_pad(u2, i + 7, x, DY + ROW_DRV, drv_out[i])
    silk_text(u2, drv_in_lbl[i], x, DY + 3.0, 0.8)
    silk_text(u2, drv_out_lbl[i], x, DY + ROW_DRV - 3.0, 0.8)
fp_rect(u2, DX - 2.0, DY - 2.4, DX + 12.7 + 2.0, DY + ROW_DRV + 2.4)
silk_text(u2, "DRV8833", DX + 6.35, DY + ROW_DRV / 2, 1.0)

# ---------------- Terminals (5.08 mm screw terminals) ----------------
def terminal(ref, val, pins, labels):
    cx = sum(p[0] for p in pins) / 2; cy = sum(p[1] for p in pins) / 2
    fp = make_fp(ref, val, cx, cy)
    for i, ((x, y), n) in enumerate(zip(pins, labels)):
        add_pad(fp, i + 1, x, y, n[0], shape="rect" if i == 0 else "circle", size=(2.8, 2.8), drill=1.3)
        silk_text(fp, n[1], x, y + (-2.6 if y > 30 else 0), 1.0) if y > 30 else silk_text(fp, n[1], x - 3.2, y, 1.0)
    silk_text(fp, val, cx, cy + (3.2 if cy > 30 else 0), 1.0) if cy > 30 else None
    return fp

j5 = terminal("J5", "9V BATT", [(27.58, 41.8), (32.66, 41.8)], [("VIN9", "+"), ("GND", "-")])
j6 = make_fp("J6", "SWITCH", 25.04, 33.2)
add_pad(j6, 1, 27.58, 33.2, "VIN9", shape="rect", size=(2.8, 2.8), drill=1.3)
add_pad(j6, 2, 22.5, 33.2, "VSW", shape="circle", size=(2.8, 2.8), drill=1.3)
silk_text(j6, "ON/OFF SW", 25.04, 30.4, 0.9)

# U3: Mini-360 buck (17 x 11 mm), OUT side left, IN side right, + pins on top
BX, BY = 10.5, 37.5
u3 = make_fp("U3", "Mini-360 buck", BX, BY)
for num, (x, y, n, lbl) in enumerate([(BX - 7.3, BY - 4.3, "+5V", "OUT+"), (BX - 7.3, BY + 4.3, "GND", "OUT-"),
                                       (BX + 7.3, BY - 4.3, "VSW", "IN+"), (BX + 7.3, BY + 4.3, "GND", "IN-")], 1):
    add_pad(u3, num, x, y, n, shape="rect" if num == 1 else "oval", size=(3.0, 2.0), drill=1.0)
    silk_text(u3, lbl, x + (2.6 if x < BX else -2.4), y, 0.8)
fp_rect(u3, BX - 8.5, BY - 5.5, BX + 8.5, BY + 5.5)
silk_text(u3, "MINI-360 set 5V", BX, BY, 0.9)
terminal("J3", "MOTOR A", [(43.0, 38.0), (48.08, 38.0)], [("MA1", "A1"), ("MA2", "A2")])
terminal("J4", "MOTOR B", [(54.0, 38.0), (59.08, 38.0)], [("MB1", "B1"), ("MB2", "B2")])
j1 = terminal("J1", "BATT", [(68.5, 21.08), (68.5, 16.0)], [("VM", "+"), ("GND", "-")])
silk_text(j1, "BATT 6V", 68.5, 25.5, 1.0)

# ---------------- Capacitors (5.08 mm pitch, bend leads) ----------------
def cap(ref, val, plus, minus, plus_net, minus_net, polar=True):
    fp = make_fp(ref, val, (plus[0] + minus[0]) / 2, (plus[1] + minus[1]) / 2)
    add_pad(fp, 1, *plus, plus_net, shape="rect" if polar else "circle", size=(2.2, 2.2), drill=0.9)
    add_pad(fp, 2, *minus, minus_net, shape="circle", size=(2.2, 2.2), drill=0.9)
    if polar:
        sx = plus[0] + (-2.0 if plus[0] <= minus[0] else 2.0) * (1 if plus[1] == minus[1] else 0)
        sy = plus[1] + (0 if plus[1] == minus[1] else (2.0 if plus[1] > minus[1] else -2.0))
        silk_text(fp, "+", sx, sy, 1.2)
    silk_text(fp, f"{ref} {val}", (plus[0] + minus[0]) / 2, (plus[1] + minus[1]) / 2 + (1.8 if plus[1] == minus[1] else 0), 0.8)
    return fp

cap("C1", "100-470uF", (61.0, 21.08), (61.0, 16.0), "VM", "GND")
cap("C2", "100uF", (5.0, 28.0), (10.08, 28.0), "+5V", "GND")
cap("C3", "100nF", (5.0, 21.5), (10.08, 21.5), "+5V", "GND", polar=False)

# ---------------- Mounting holes (M3) ----------------
for (x, y) in [(3.5, 3.5), (72.5, 3.5)]:
    c = pcbnew.PCB_SHAPE(board)          # drawn as board cut-outs so they show on the toner print
    c.SetShape(pcbnew.SHAPE_T_CIRCLE)
    c.SetCenter(P(x, y)); c.SetEnd(P(x + 1.6, y))
    c.SetLayer(pcbnew.Edge_Cuts); c.SetWidth(FromMM(0.15))
    board.Add(c)

# ---------------- Tracks (all bottom copper) ----------------
SIG, PWR, GNDW, MOT = 1.0, 1.5, 2.0, 1.5
ex = lambda i: EX + i * 2.54
dx = lambda i: DX + i * 2.54
# Signals: nested arcs above the headers (ESP G0->IN1 innermost ... G4->IN4 outermost)
track("AIN1", [(ex(7), EY), (ex(7), 9.0), (dx(0), 9.0), (dx(0), DY)], SIG)
track("AIN2", [(ex(6), EY), (ex(6), 7.0), (dx(1), 7.0), (dx(1), DY)], SIG)
track("BIN1", [(ex(4), EY), (ex(4), 5.0), (dx(4), 5.0), (dx(4), DY)], SIG)
track("BIN2", [(ex(3), EY), (ex(3), 3.0), (dx(5), 3.0), (dx(5), DY)], SIG)
# 3V3 -> EEP (sleep pin held high)
track("+3V3", [(ex(2), EY), (ex(2), 15.0), (38.0, 15.0), (38.0, DY + ROW_DRV), (dx(0), DY + ROW_DRV)], SIG)
# 5V: ESP 5V pin -> left -> down to J2
track("+5V", [(ex(0), EY), (5.0, EY), (5.0, 33.2), (3.2, 33.2)], PWR)
track("VSW", [(22.5, 33.2), (17.8, 33.2)], PWR)
track("VIN9", [(27.58, 33.2), (27.58, 41.8)], PWR)
track("GND", [(3.2, 41.8), (17.8, 41.8)], GNDW)
track("GND", [(32.66, 41.8), (32.66, 45.0)], GNDW)
# GND: ESP GND -> down/left -> J2(-) -> bottom edge -> right edge -> J1(-) <- DRV GND
track("GND", [(ex(1), EY), (ex(1), 18.0), (10.08, 18.0), (10.08, 45.0), (73.0, 45.0), (73.0, 16.0), (68.5, 16.0)], GNDW)
track("GND", [(dx(3), DY), (dx(3), 16.0), (68.5, 16.0)], GNDW)
# VM: DRV VCC -> J1(+)
track("VM", [(dx(2), DY), (dx(2), 21.08), (68.5, 21.08)], PWR)
# Motor outputs
OY2 = DY + ROW_DRV
track("MA1", [(dx(1), OY2), (dx(1), 32.0), (43.0, 33.54), (43.0, 38.0)], MOT)
track("MA2", [(dx(2), OY2), (dx(2), 34.0), (48.08, 35.0), (48.08, 38.0)], MOT)
track("MB1", [(dx(3), OY2), (dx(3), 31.0), (54.0, 35.38), (54.0, 38.0)], MOT)
track("MB2", [(dx(4), OY2), (dx(4), 30.0), (59.08, 36.92), (59.08, 38.0)], MOT)

# ---------------- Board outline ----------------
W, H = 76.0, 48.5
for a, b in [((0, 0), (W, 0)), ((W, 0), (W, H)), ((W, H), (0, H)), ((0, H), (0, 0))]:
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(*a)); s.SetEnd(P(*b))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(FromMM(0.15))
    board.Add(s)

# ---------------- Text ----------------
def board_text(txt, x, y, size, layer, mirror=False):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(txt); t.SetLayer(layer)
    t.SetTextSize(VECTOR2I(FromMM(size), FromMM(size)))
    t.SetTextThickness(FromMM(size * 0.18))
    t.SetPosition(P(x, y)); t.SetMirrored(mirror)
    board.Add(t)

board_text("CAR v2", 55.0, 18.6, 1.5, pcbnew.B_Cu, mirror=True)   # reads correctly on the copper side
board_text("ESP32-C3 + DRV8833 car v2", 52.0, 47.2, 0.9, pcbnew.F_SilkS)

pcbnew.SaveBoard(OUT, board)
board = pcbnew.LoadBoard(OUT)
board.GetDesignSettings().m_NetSettings.m_DefaultNetClass.SetClearance(FromMM(0.6))
pcbnew.WriteDRCReport(board, OUT.replace(".kicad_pcb", "_drc.txt"), pcbnew.EDA_UNITS_MILLIMETRES, True)
print("saved", OUT)
