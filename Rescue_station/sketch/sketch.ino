#include <Arduino_Modulino.h>
#include <Arduino_RouterBridge.h>

ModulinoButtons buttons;
ModulinoBuzzer buzzer;

void setup() {

  // Allow hardware to stabilize
  delay(1500);

  // Initialize communication
  Bridge.begin();

  // Initialize Modulinos
  Modulino.begin();

  delay(500);

  buttons.begin();
  buzzer.begin();

  delay(500);

  // Startup confirmation sound
  buzzer.tone(1000, 150);
}

void loop() {

  if (buttons.update()) {

    // BUTTON A - DOT
    if (buttons.isPressed("A")) {

      buzzer.tone(880, 150);
      Bridge.notify("symbol", ".");

    }

    // BUTTON B - DASH
    if (buttons.isPressed("B")) {

      buzzer.tone(880, 500);
      Bridge.notify("symbol", "-");

    }

    // BUTTON C - SEND
    if (buttons.isPressed("C")) {

      buzzer.tone(440, 300);
      Bridge.notify("send");

    }
  }

  delay(10);
}