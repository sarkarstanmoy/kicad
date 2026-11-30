// Stage 4: running from the LiPo. Shows the time plus battery voltage and percentage.
// Battery sense: VSW -> 100k -> GPIO0 -> 100k -> GND (with 100nF to GND),
// so GPIO0 sees half the battery voltage.

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <RTClib.h>

// 0 = SSD1306 (most 0.96" OLEDs), 1 = SH1106 (try this if the screen stays blank or shows garbage)
#define USE_SH1106 0

#if USE_SH1106
#include <Adafruit_SH110X.h>
Adafruit_SH1106G display(128, 64, &Wire, -1, 100000, 100000);  // 100 kHz: safe on breadboard wires
#define OLED_WHITE SH110X_WHITE
bool oledBegin() { return display.begin(0x3C, true); }
#else
#include <Adafruit_SSD1306.h>
Adafruit_SSD1306 display(128, 64, &Wire, -1, 100000, 100000);  // 100 kHz: safe on breadboard wires
#define OLED_WHITE SSD1306_WHITE
bool oledBegin() { return display.begin(SSD1306_SWITCHCAPVCC, 0x3C); }
#endif

const int PIN_SDA = 6;
const int PIN_SCL = 7;
const int PIN_BAT_ADC = 0;

RTC_DS3231 rtc;

float batteryVolts() {
  uint32_t mv = 0;
  for (int i = 0; i < 16; i++) mv += analogReadMilliVolts(PIN_BAT_ADC);
  return (mv / 16.0f) * 2.0f / 1000.0f;  // undo the 1:2 divider
}

// rough LiPo resting-voltage curve
int batteryPercent(float v) {
  const float volts[] = {3.30, 3.60, 3.70, 3.75, 3.80, 3.90, 4.00, 4.10, 4.20};
  const int pct[] = {0, 10, 25, 40, 50, 65, 80, 92, 100};
  if (v <= volts[0]) return 0;
  for (int i = 1; i < 9; i++) {
    if (v <= volts[i]) {
      return pct[i - 1] + (pct[i] - pct[i - 1]) * (v - volts[i - 1]) / (volts[i] - volts[i - 1]);
    }
  }
  return 100;
}

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  Wire.begin(PIN_SDA, PIN_SCL);
  oledBegin();
  rtc.begin(&Wire);
}

void loop() {
  DateTime now = rtc.now();
  float v = batteryVolts();
  int pct = batteryPercent(v);

  display.clearDisplay();
  display.setTextColor(OLED_WHITE);

  // battery icon, top right
  display.drawRect(100, 2, 24, 10, OLED_WHITE);
  display.fillRect(124, 5, 2, 4, OLED_WHITE);
  display.fillRect(102, 4, 20 * pct / 100, 6, OLED_WHITE);

  display.setTextSize(1);
  display.setCursor(0, 3);
  display.printf("%.2fV %d%%", v, pct);

  display.setTextSize(3);
  display.setCursor(4, 24);
  display.printf("%02d:%02d", now.hour(), now.minute());

  if (v < 3.7) {
    display.setTextSize(1);
    display.setCursor(28, 56);
    display.print("CHARGE ME");
  }
  display.display();

  Serial.printf("battery %.2f V (%d%%)\n", v, pct);
  delay(1000);
}
