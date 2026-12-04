# ESP32-C3 + DRV8833 car controller (PCB v2: Mini-360 buck on board)

Board: 76 x 48.5 mm, all copper on the bottom, through-hole parts on top.
Traces 1.0-2.0 mm, clearance >= 0.6 mm (easy for toner transfer + ferric chloride).
Opens in KiCad 7 or 8.

## CHECK BEFORE ETCHING (most important)
1. DRV8833 module pinout. This board assumes the common red 12-pin module:
   - Row 1 (towards ESP32 side, top): IN1 IN2 VCC GND IN3 IN4
   - Row 2 (bottom): EEP OUT1 OUT2 OUT3 OUT4 ULT
   - EEP sits under IN1.
   If yours differs, don't etch. Send a photo and the layout gets regenerated.
2. Row spacing (centre to centre of the two header rows): 15.24 mm assumed for BOTH
   the ESP32-C3 Super Mini and the DRV8833 module. Measure with calipers or a ruler.
3. Mini-360 buck: pads assume IN+/IN- at one end and OUT+/OUT- at the other, with the + pins on the
   side nearest the ESP32 (check the labels on your module against the placement guide). Pads are
   stretched to allow about +/-0.5 mm.
4. Print the placement guide at 100% and lay all three modules on it. Every pin should land on its pad.

## Buck setup (do this BEFORE soldering it in)
Connect 9V to the buck alone, turn the trimpot until OUT reads 5.0-5.3V on a multimeter, then fit it.
A buck left at its factory setting can put 9V on the ESP32 and destroy it.
Switch OFF (J6) before plugging in USB.

## Files
| File | Use |
|---|---|
| print/1_copper_TONER_TRANSFER_print_100pct.pdf | Print on glossy/toner-transfer paper with a LASER printer, Actual size (100%). Text reads BACKWARDS on paper; that is correct. |
| print/2_component_placement_guide.pdf | Plain paper. Shows where each part goes (top view). |
| car_controller.kicad_pro / .kicad_sch / .kicad_pcb | KiCad project |
| gerbers/ | If you'd rather order the board (JLCPCB etc.) |
| drv8833_wifi_car_pcb.ino | Firmware with the PCB pin map |
| scripts/ | Python scripts that generated the board (KiCad 7 pcbnew) |

Note: footprints are custom, not linked to a library. Don't run "Update PCB from Schematic"
or it will try to remove them. Edit the PCB directly.

## Scale check
The board outline on the copper print must measure exactly 76 mm x 48.5 mm.

## Firmware pin map (changed from the breadboard!)
AIN1 = GPIO0, AIN2 = GPIO1, BIN1 = GPIO3, BIN2 = GPIO4.
Swapped so the board routes on one side with no jumper wires.

## Parts
| Ref | Part | Drill |
|---|---|---|
| U1 | ESP32-C3 Super Mini on 2 x 8-pin female headers | 1.0 mm |
| U2 | DRV8833 module on 2 x 6-pin female headers | 1.0 mm |
| J1 | 2-pin 5.08 mm screw terminal: battery (4xAAA) to motors | 1.3 mm |
| U3 | Mini-360 buck, mounted on 4 short pins (cut resistor legs/header pins), OUT side towards the board edge | 1.0 mm |
| J5 | 2-pin 5.08 mm screw terminal: 9V battery | 1.3 mm |
| J6 | 2-pin 5.08 mm pads/terminal: wires to an on/off switch (or a wire link if no switch) | 1.3 mm |
| J3, J4 | 2-pin 5.08 mm screw terminals: motor A, motor B | 1.3 mm |
| C1 | 100-470 uF 16V electrolytic (VM) | 0.9 mm |
| C2 | 100 uF 16V electrolytic (5V) | 0.9 mm |
| C3 | 100 nF ceramic "104" (5V) | 0.9 mm |
| - | 2 x M3 mounting holes | 3.2 mm |
Capacitor pads are 5.08 mm apart. Bend the leads of small caps to fit. Square pad = + / pin 1.

## Etching steps
1. Cut copper-clad board slightly larger than 76 x 47 mm. Scrub with steel wool until shiny, then wipe with alcohol.
2. Iron the print face-down onto the copper (hot, no steam), 3-5 min with firm pressure.
3. Soak in water, rub the paper off. Touch up gaps with a permanent marker.
4. Etch in warm ferric chloride, rocking gently (10-30 min). Stop when all bare copper is gone.
5. Remove the toner with acetone or steel wool.
6. Drill at the small dots (sizes above), then cut to the outline.
7. Check for shorts with the multimeter continuity mode before soldering, especially between GND, VM and +5V.

## Safety
Ferric chloride stains and corrodes. Use gloves, plastic tray (no metal), ventilate,
and don't pour it down the drain. Neutralise with baking soda and dispose as chemical waste.
