// scanner.ino - ToF Radar Tracker firmware
// Sweeps the Modulino Distance sensor with a servo and prints "angle,distance_cm" lines.
#include <Modulino.h>
#include <Servo.h>

const int SERVO_PIN = 6;
const int A_MIN = 15;      // sweep range, degrees
const int A_MAX = 165;
const int STEP = 3;        // degrees per measurement

ModulinoDistance distance;
Servo scanner;

float readDistanceCm() {
  unsigned long start = millis();
  while (!distance.available()) {          // wait for a fresh reading
    if (millis() - start > 100) return -1;  // no reading in time
  }
  return distance.get() / 10.0;             // sensor reports mm
}

float readMedianCm() {
  float a = readDistanceCm();
  float b = readDistanceCm();
  float c = readDistanceCm();
  // sort three values, return the middle one
  if (a > b) { float t = a; a = b; b = t; }
  if (b > c) { float t = b; b = c; c = t; }
  if (a > b) { float t = a; a = b; b = t; }
  return b;
}

void sweep(int from, int to, int step) {
  for (int angle = from; angle != to + step; angle += step) {
    scanner.write(angle);
    delay(30);                   // let the servo settle
    float d = readMedianCm();
    Serial.print(angle);
    Serial.print(",");
    Serial.println(d);
  }
}

void setup() {
  Serial.begin(115200);
  Modulino.begin();
  distance.begin();
  scanner.attach(SERVO_PIN);
}

void loop() {
  sweep(A_MIN, A_MAX, STEP);
  sweep(A_MAX, A_MIN, -STEP);
}
