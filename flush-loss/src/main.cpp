// HWCDC::flush() drops queued output while isCDC_Connected() still reads the port as closed,
// although the host has the port open and is reading.
//
// The sketch writes nothing until the host sends SOH (0x01): Serial.available() does not sample
// the connection, so the first write is the first look isCDC_Connected() gets at the host's
// polling. It then prints three lines with two Serial.flush() calls, the way a test runner's
// device reports its end markers. host.py checks that all three arrive.

#include <Arduino.h>

static uint32_t round_no = 0;

void setup() {
  Serial.begin(115200);
}

void loop() {
  if (Serial.available() && Serial.read() == 0x01) {
    round_no++;
    Serial.printf("T=%lu LINE1 round %lu\n", (unsigned long)micros(), (unsigned long)round_no);
    Serial.flush();
    Serial.printf("{\"type\":\"line2\",\"round\":%lu,\"status\":\"ok\",\"pad\":\"xxxxxxxx\"}\n", (unsigned long)round_no);
    Serial.printf("T=%lu LINE3 round %lu\n", (unsigned long)micros(), (unsigned long)round_no);
    Serial.flush();
  }
}
