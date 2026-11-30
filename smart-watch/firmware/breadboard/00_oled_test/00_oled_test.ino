// OLED panel test: no display library, raw commands only.
// "Entire display ON" (0xA5) lights every pixel on both SSD1306 and SH1106 chips,
// whatever is in display RAM. If the panel never lights, it is power or the panel itself,
// not the driver. Watch the screen and the serial monitor (115200).

#include <Wire.h>

const int PIN_SDA = 6;
const int PIN_SCL = 7;
const uint8_t OLED = 0x3C;

bool cmd(std::initializer_list<uint8_t> bytes) {
  Wire.beginTransmission(OLED);
  Wire.write(0x00);  // control byte: command stream
  for (uint8_t b : bytes) Wire.write(b);
  return Wire.endTransmission() == 0;
}

void step(const char *what, int seconds) {
  Serial.printf("  -> %s (%d s)\n", what, seconds);
  delay(seconds * 1000);
}

// SSD1306 power-up: internal charge pump on (0x8D 0x14)
bool initSSD1306() {
  return cmd({0xAE, 0xD5, 0x80, 0xA8, 0x3F, 0xD3, 0x00, 0x40, 0x8D, 0x14, 0x20, 0x00,
              0xA1, 0xC8, 0xDA, 0x12, 0x81, 0xFF, 0xD9, 0xF1, 0xDB, 0x40, 0xA6, 0xAF});
}

// SH1106 power-up: DC-DC converter on (0xAD 0x8B), pump voltage 0x32
bool initSH1106() {
  return cmd({0xAE, 0xD5, 0x80, 0xA8, 0x3F, 0xD3, 0x00, 0x40, 0xAD, 0x8B, 0x32,
              0xA1, 0xC8, 0xDA, 0x12, 0x81, 0xFF, 0xD9, 0x1F, 0xDB, 0x40, 0xA6, 0xAF});
}

void testPanel(const char *name, bool (*init)()) {
  Serial.printf("\n=== %s power-up ===\n", name);
  if (!init()) {
    Serial.println("  OLED did not answer at 0x3C: check SDA/SCL wiring");
    return;
  }
  cmd({0xA5});  // entire display ON
  step("WHOLE SCREEN should be bright", 4);
  cmd({0xA4, 0xA7});  // back to RAM contents, inverted
  step("random dots / noise, inverted", 3);
  cmd({0xA6, 0xAE});  // normal, display off
  step("screen OFF", 2);
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  Wire.begin(PIN_SDA, PIN_SCL);
  Wire.setClock(100000);
  Serial.println("\nOLED panel test. Watch the screen.");
}

void loop() {
  testPanel("SSD1306", initSSD1306);
  testPanel("SH1106", initSH1106);
  Serial.println("\nRepeating in 3 s...");
  delay(3000);
}
