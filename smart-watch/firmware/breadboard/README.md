# Smart Watch: breadboard test

Build and test the watch in four stages, adding one block at a time. Each stage has a
small sketch, so if something doesn't work you know exactly which part to look at.

| Stage | Adds | Sketch | Pass when |
|---|---|---|---|
| 1 | ESP32-C3 + OLED + RTC on I²C | `01_i2c_scan` | Serial monitor lists **0x3C** (OLED) and **0x68** (RTC) |
| 2 | (same wiring) | `02_clock` | The OLED shows the time and it keeps counting |
| 3 | 3 buttons | `03_buttons_sleep` | Buttons change the screen; after 15 s it sleeps; any button wakes it |
| 4 | LiPo + TP4056 + switch + diode + battery sense | `04_battery` | Runs with USB unplugged; OLED shows the battery voltage |

Stages 1–3 are powered from the ESP32's own USB-C cable. The battery is only added in stage 4.

## Before you start

1. **Solder header pins** onto the ESP32-C3 SuperMini, the OLED and the DS3231 (if they
   came loose). Breadboard contacts are unreliable without them.
2. **Arduino IDE setup**
   - Boards Manager → install **esp32 by Espressif Systems** (version 3.x).
   - Board: **ESP32C3 Dev Module**. Set **USB CDC On Boot: Enabled**, otherwise the
     serial monitor stays blank.
   - Library Manager → install **Adafruit SH110X**, **Adafruit SSD1306** (both pull in
     Adafruit GFX) and **RTClib** by Adafruit.
   - Sketches 02–04 start with `#define USE_SH1106 0` (SSD1306, most 0.96" OLEDs). Set it
     to `1` if your display is an SH1106. The display runs at 100 kHz, which is reliable on
     breadboard jumper wires.
3. If upload fails: hold **BOOT**, tap **RESET**, release BOOT, then upload again.

## Placing the ESP32-C3 SuperMini

The two pin rows are 15.24 mm (0.6") apart, so the board straddles the centre channel
with its pins in **columns c and g**. That leaves free holes on both sides for wires.
USB-C points off the end of the breadboard.

Run **3V3** to the red (+) rail and **GND** to the blue (−) rail.

## Stage 1–2 wiring: OLED + RTC (I²C)

| From | To | Wire colour (suggested) |
|---|---|---|
| ESP32 **3V3** | + rail | red |
| ESP32 **GND** | − rail | black |
| OLED **VCC** | + rail | red |
| OLED **GND** | − rail | black |
| OLED **SDA** | ESP32 **GPIO6** | blue |
| OLED **SCL** | ESP32 **GPIO7** | yellow |
| RTC **+** (VCC) | + rail | red |
| RTC **−** (GND) | − rail | black |
| RTC **D** (SDA) | ESP32 **GPIO6** | blue |
| RTC **C** (SCL) | ESP32 **GPIO7** | yellow |
| RTC **NC** | nothing | |

> Check the OLED's pin labels: some boards are `VCC GND SCL SDA`, others `GND VCC SCL SDA`.
> Swapping VCC and GND can kill the display.

Both modules already have pull-up resistors on SDA/SCL, so no extra resistors are needed.

Upload **`01_i2c_scan`** → open the serial monitor at **115200** → you should see `0x3C` and
`0x68`. Then upload **`02_clock`**. On first run it sets the RTC to the time the sketch was
compiled; to set it exactly, type `T2026-11-30 18:45:00` in the serial monitor and press Enter.

## Stage 3 wiring: buttons

Put the three 6×6 mm buttons across the centre channel (two legs on each side).
Each button connects one GPIO to GND. The ESP32's internal pull-ups do the rest.

| Button | One leg to | Other leg to |
|---|---|---|
| UP | ESP32 **GPIO3** | − rail |
| SELECT | ESP32 **GPIO4** | − rail |
| DOWN | ESP32 **GPIO5** | − rail |

Upload **`03_buttons_sleep`**. UP/DOWN change brightness, SELECT changes the screen. After
15 s with no press the screen turns off and the ESP32 goes into deep sleep; press any button
to wake it.

> In deep sleep the USB serial port disappears, which is normal. To upload a new sketch while
> it's asleep, press a button to wake it first, or use the BOOT + RESET trick above.

## Stage 4 wiring: battery

**Unplug the USB cable before wiring this stage.**

| From | To |
|---|---|
| LiPo **red (+)** | TP4056 **B+** |
| LiPo **black (−)** | TP4056 **B−** |
| TP4056 **OUT+** | slide switch **middle** pin |
| slide switch **outer** pin | **1N5817/1N5819 anode** (end without the band) |
| diode **cathode** (end with the band) | ESP32 **5V** |
| TP4056 **OUT−** | − rail |
| 100k (R1) | from the slide switch's outer pin → a free row "BAT_ADC" |
| 100k (R2) | from "BAT_ADC" → − rail |
| 100nF (C1) | from "BAT_ADC" → − rail |
| "BAT_ADC" row | ESP32 **GPIO0** |

Before connecting the diode's cathode to the ESP32, switch on and **measure with a
multimeter**: the cathode should read about 3.5–4.0 V. Then connect it.

> Never connect B− and OUT− together. Always charge through the **TP4056's** USB-C port.
> With the diode fitted, plugging the ESP32's own USB in at the same time is safe.

Upload **`04_battery`** (over USB), unplug USB, turn the slide switch on: the OLED shows
the battery voltage and an estimated percentage.

## When something doesn't work

| Symptom | Check |
|---|---|
| Scanner finds nothing | SDA/SCL swapped? GPIO6 = SDA, GPIO7 = SCL. Is the module powered (3V3, GND)? |
| Finds 0x3C but not 0x68 (or the reverse) | That module's wiring or header soldering |
| OLED blank, or a line of random dots, but found at 0x3C | Wrong driver: flip `USE_SH1106` at the top of the sketch (0 = SSD1306, 1 = SH1106). Keep OLED wires short |
| Still blank with both drivers | Upload `00_oled_test`: it lights every pixel with raw commands. If the screen never lights, measure the OLED's own VCC–GND pins (should be ~3.3 V): an unsoldered VCC pin still lets it answer on I²C but can't power the panel |
| Time resets on every power-up | No CR1220 backup cell, or it's flat (expected if you skipped it) |
| Buttons don't wake it | Make sure they're on GPIO3/4/5 (only GPIO0–5 can wake the C3). If it still won't wake, add a 100k pull-up from each button's GPIO to 3V3 |
| Battery voltage reads ~0 | GPIO0 wiring, or the slide switch is off |
| ESP32 resets when Wi-Fi starts on battery | Battery below ~3.6 V; charge it |
