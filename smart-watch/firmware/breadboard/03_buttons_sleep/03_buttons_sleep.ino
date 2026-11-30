// Stage 3: three buttons + deep sleep.
//   UP / DOWN  -> display brightness
//   SELECT     -> next screen (time / date / info)
//   15 s idle  -> screen off, ESP32 deep sleep; any button wakes it
// Buttons: GPIO3 (UP), GPIO4 (SELECT), GPIO5 (DOWN), each to GND.

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <RTClib.h>
#include "esp_sleep.h"
#include "driver/gpio.h"

// 0 = SSD1306 (most 0.96" OLEDs), 1 = SH1106 (try this if the screen stays blank or shows garbage)
#define USE_SH1106 0

#if USE_SH1106
#include <Adafruit_SH110X.h>
Adafruit_SH1106G display(128, 64, &Wire, -1, 100000, 100000);  // 100 kHz: safe on breadboard wires
#define OLED_WHITE SH110X_WHITE
bool oledBegin() { return display.begin(0x3C, true); }
void oledContrast(uint8_t c) { display.setContrast(c); }
void oledOff() { display.oled_command(SH110X_DISPLAYOFF); }
#else
#include <Adafruit_SSD1306.h>
Adafruit_SSD1306 display(128, 64, &Wire, -1, 100000, 100000);  // 100 kHz: safe on breadboard wires
#define OLED_WHITE SSD1306_WHITE
bool oledBegin() { return display.begin(SSD1306_SWITCHCAPVCC, 0x3C); }
void oledContrast(uint8_t c) { display.ssd1306_command(SSD1306_SETCONTRAST); display.ssd1306_command(c); }
void oledOff() { display.ssd1306_command(SSD1306_DISPLAYOFF); }
#endif

const int PIN_SDA = 6;
const int PIN_SCL = 7;
const int PIN_UP = 3;
const int PIN_SEL = 4;
const int PIN_DOWN = 5;
const unsigned long SLEEP_AFTER_MS = 15000;

RTC_DS3231 rtc;

// kept across deep sleep
RTC_DATA_ATTR int screen = 0;
RTC_DATA_ATTR int brightness = 128;
RTC_DATA_ATTR int wakeCount = 0;

unsigned long lastActivity = 0;

bool pressed(int pin) {
  static uint32_t lastPress[8] = {0};
  if (digitalRead(pin) == LOW && millis() - lastPress[pin] > 250) {
    lastPress[pin] = millis();
    return true;
  }
  return false;
}

void setBrightness(int value) {
  brightness = constrain(value, 0, 255);
  oledContrast(brightness);
}

void goToSleep() {
  display.clearDisplay();
  display.display();
  oledOff();

  // don't fall asleep while a button is still held, or it wakes straight away
  while (digitalRead(PIN_UP) == LOW || digitalRead(PIN_SEL) == LOW || digitalRead(PIN_DOWN) == LOW) {
    delay(10);
  }

  const int pins[] = {PIN_UP, PIN_SEL, PIN_DOWN};
  uint64_t mask = 0;
  for (int pin : pins) {
    gpio_pullup_en((gpio_num_t)pin);
    gpio_pulldown_dis((gpio_num_t)pin);
    mask |= 1ULL << pin;
  }
  esp_deep_sleep_enable_gpio_wakeup(mask, ESP_GPIO_WAKEUP_GPIO_LOW);
  Serial.println("going to sleep");
  Serial.flush();
  esp_deep_sleep_start();
}

void draw() {
  DateTime now = rtc.now();
  display.clearDisplay();
  display.setTextColor(OLED_WHITE);

  if (screen == 0) {
    display.setTextSize(3);
    display.setCursor(4, 18);
    display.printf("%02d:%02d", now.hour(), now.minute());
  } else if (screen == 1) {
    static const char *days[] = {"Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"};
    display.setTextSize(2);
    display.setCursor(4, 8);
    display.print(days[now.dayOfTheWeek()]);
    display.setCursor(4, 32);
    display.printf("%02d/%02d/%04d", now.day(), now.month(), now.year());
  } else {
    display.setTextSize(1);
    display.setCursor(0, 0);
    display.printf("Brightness: %d\n", brightness);
    display.printf("Wakes: %d\n", wakeCount);
    display.printf("Temp: %.1f C\n", rtc.getTemperature());
    display.printf("Sleep in: %lus\n", (SLEEP_AFTER_MS - (millis() - lastActivity)) / 1000);
  }

  // dots show which screen you're on
  for (int i = 0; i < 3; i++) {
    if (i == screen) display.fillCircle(56 + i * 8, 60, 2, OLED_WHITE);
    else display.drawCircle(56 + i * 8, 60, 2, OLED_WHITE);
  }
  display.display();
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_UP, INPUT_PULLUP);
  pinMode(PIN_SEL, INPUT_PULLUP);
  pinMode(PIN_DOWN, INPUT_PULLUP);

  Wire.begin(PIN_SDA, PIN_SCL);
  oledBegin();
  rtc.begin(&Wire);
  setBrightness(brightness);

  if (esp_sleep_get_wakeup_cause() == ESP_SLEEP_WAKEUP_GPIO) wakeCount++;
  lastActivity = millis();
}

void loop() {
  if (pressed(PIN_UP)) { setBrightness(brightness + 32); lastActivity = millis(); }
  if (pressed(PIN_DOWN)) { setBrightness(brightness - 32); lastActivity = millis(); }
  if (pressed(PIN_SEL)) { screen = (screen + 1) % 3; lastActivity = millis(); }

  draw();

  if (millis() - lastActivity > SLEEP_AFTER_MS) goToSleep();
  delay(20);
}
