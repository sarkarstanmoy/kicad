// Stage 1: find the OLED (0x3C) and DS3231 RTC (0x68) on the I2C bus.
// Board: ESP32C3 Dev Module, USB CDC On Boot: Enabled. Serial monitor: 115200.

#include <Wire.h>

const int PIN_SDA = 6;
const int PIN_SCL = 7;

void setup() {
  Serial.begin(115200);
  delay(1500);  // give USB serial time to connect
  Wire.begin(PIN_SDA, PIN_SCL);
  Serial.println("\nSmart watch I2C scanner (SDA=GPIO6, SCL=GPIO7)");
}

void loop() {
  int found = 0;
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.printf("  found 0x%02X", addr);
      if (addr == 0x3C || addr == 0x3D) Serial.print("  <- OLED");
      if (addr == 0x68) Serial.print("  <- DS3231 RTC");
      if (addr == 0x57) Serial.print("  <- RTC module EEPROM (big ZS-042 board only)");
      Serial.println();
      found++;
    }
  }
  if (found == 0) {
    Serial.println("  nothing found: check power, GND, and that SDA/SCL aren't swapped");
  }
  Serial.println("---");
  delay(3000);
}
