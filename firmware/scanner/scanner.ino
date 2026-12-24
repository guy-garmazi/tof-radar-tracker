// scanner.ino - ToF Radar Tracker firmware
// Sweeps the Modulino Distance sensor with a servo and prints "angle,distance_cm" lines.
#include <Modulino.h>
#include <Servo.h>

const int SERVO_PIN = 6;
const int A_MIN = 15;      // sweep range, degrees
const int A_MAX = 165;
const int STEP = 3;        // degrees per measurement
const int SETTLE_MS = 45;  // one servo pulse period (20 ms) + the movement
const int READ_MS = 25;    // a little more than one 20 ms measurement

ModulinoDistance distance;
Servo scanner;

// One new measurement, or -1 if there is no valid target.
// available() is also true for an old reading, so wait for a new one first.
float readDistanceCm() {
  delay(READ_MS);
  if (!distance.available()) return -1;
  return distance.get() / 10.0;             // sensor reports mm
}

void sweep(int from, int to, int step) {
  for (int angle = from; angle != to + step; angle += step) {
    scanner.write(angle);
    delay(SETTLE_MS);            // let the servo settle
    distance.available();        // drop the reading taken while moving
    float d = readDistanceCm();
    Serial.print(angle);
    Serial.print(",");
    Serial.println(d);
  }
}

void setup() {
  Serial.begin(115200);
  Modulino.begin();
  while (!distance.begin()) {
    Serial.println("ERROR: distance sensor not found, check the Qwiic cable");
    delay(1000);
  }
  scanner.attach(SERVO_PIN);
}

void loop() {
  sweep(A_MIN, A_MAX, STEP);
  sweep(A_MAX, A_MIN, -STEP);
}
