// Stage 2: read the time from the DS3231 and show it on the OLED.
// Set the time from the serial monitor: T2026-11-30 18:45:00  (then Enter)
// Libraries: Adafruit SH110X or Adafruit SSD1306 (+ Adafruit GFX), RTClib.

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

RTC_DS3231 rtc;

void setTimeFromSerial() {
  static String line;
  while (Serial.available()) {
    char c = Serial.read();
    if (c != '\n' && c != '\r') {
      line += c;
      continue;
    }
    int y, mo, d, h, mi, s;
    if (line.length() && sscanf(line.c_str(), "T%d-%d-%d %d:%d:%d", &y, &mo, &d, &h, &mi, &s) == 6) {
      rtc.adjust(DateTime(y, mo, d, h, mi, s));
      Serial.println("RTC time set");
    }
    line = "";
  }
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  Wire.begin(PIN_SDA, PIN_SCL);

  if (!oledBegin()) {
    Serial.println("OLED not found at 0x3C");
  }
  if (!rtc.begin(&Wire)) {
    Serial.println("DS3231 not found at 0x68");
  }
  if (rtc.lostPower()) {
    // first run, or no backup cell: start from the time this sketch was compiled
    rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));
    Serial.println("RTC had lost power: set to compile time");
  }
  Serial.println("Type T2026-11-30 18:45:00 and press Enter to set the time");
}

void loop() {
  setTimeFromSerial();
  DateTime now = rtc.now();

  display.clearDisplay();
  display.setTextColor(OLED_WHITE);

  display.setTextSize(3);
  display.setCursor(4, 8);
  display.printf("%02d:%02d", now.hour(), now.minute());
  display.setTextSize(2);
  display.setCursor(100, 15);
  display.printf("%02d", now.second());

  display.setTextSize(1);
  display.setCursor(4, 44);
  display.printf("%04d-%02d-%02d", now.year(), now.month(), now.day());
  display.setCursor(4, 54);
  display.printf("%.1f C", rtc.getTemperature());

  display.display();
  delay(200);
}
