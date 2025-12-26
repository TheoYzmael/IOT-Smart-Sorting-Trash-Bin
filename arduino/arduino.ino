#include <Servo.h>

Servo servo1;
Servo servo2;
Servo servo3;
Servo servo4;

void setup() {
  Serial.begin(9600);  // Start serial communication at 9600 baud
  servo1.attach(13);    // Attach the servo on pin 13
  servo2.attach(12);    // Attach the servo on pin 12
  servo3.attach(11);     // Attach the servo on pin 6
  servo4.attach(10);     // Attach the servo on pin 9

  // Send an acknowledgment message to Python
  Serial.println("Arduino is ready");
}

void loop() {
  if (Serial.available() > 0) {
    char command = Serial.read();

    // Each command will be a single character
    switch (command) {
      case 'A':
        openServo(servo1);
        break;
      case 'B':
        openServo(servo2);
        break;
      case 'C':
        openServo(servo3);
        break;
      case 'D':
        openServo(servo4);
        break;
      case 'a':
        closeServo(servo1);
        break;
      case 'b':
        closeServo(servo2);
        break;
      case 'c':
        closeServo(servo3);
        break;
      case 'd':
        closeServo(servo4);
        break;
    }
  }
}

void openServo(Servo &servo) {
  // Move the servo from 40 to 180 degrees in 1 second
  for (int pos = 40; pos <= 170; pos++) {
    servo.write(pos);
    delay(6);  // 1 second / 140 degrees = 0.0071 seconds per degree
  }
}

void closeServo(Servo &servo) {
  // Move the servo from 180 to 40 degrees in 1 second
  for (int pos = 170; pos >= 40; pos--) {
    servo.write(pos);
    delay(6);  // 1 second / 140 degrees = 0.0071 seconds per degree
  }
}
