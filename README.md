# Rescue Station IDM1

A small emergency terminal for someone stranded on an uncharted planet. Communications are down, and the only way to reach Earth and get help is with short and long pulses, like Morse code. You tap out a message on three buttons, send it, and a web page shows what you sent and what came through the storm.

The project started as a university workshop run in collaboration with Arduino. The brief was to survive on an uncharted planet, and our team of three chose the "communicate and signal" challenge.

Project Hub page: <!-- add link -->

## How it works

| Button | Action |
| ------ | ------ |
| A | Short pulse (`.`) |
| B | Long pulse (`-`) |
| C | Send |

The buzzer plays the pulses. Instead of a full alphabet, there are five fixed symbols:

| Signal | Meaning |
| ------ | ------- |
| `. . .` | SOS |
| `. -` | Water |
| `- .` | Injured |
| `- -` | Danger |
| `. - -` | Alive |

### The web interface

The web page has a planet view, a live signal line, the list of symbols and a decoder with "sent" and "received" side by side. The same controls are available on screen and on the device.

You can choose between two simulated conditions, **Day / solar storm** and **Night / snow storm**. Each one adds a different amount of interference to your pulses: pulses can be lost or swapped. A local decoder (no internet needed) picks the closest known symbol, using the previous message and the planet conditions to break ties. If the signal is too damaged, the station asks you to repeat it. The page reads the reply messages out loud, and you can choose the voice you want.

## Hardware

- Arduino UNO Q
- Modulino Buttons
- Modulino Buzzer
- 3D printed case (see below)

## Software

- Arduino App Lab
- `WebUI` brick (`arduino:web_ui`), which serves the web page and handles the connection with the Python code
- `Arduino_Modulino` library

## Project structure

```
.
├── app.yaml                 App Lab configuration
├── python/main.py           Decoder, storm simulation and WebUI messages
├── sketch/
│   ├── sketch.ino           Reads the buttons and drives the buzzer
│   └── sketch.yaml          Board and libraries
├── assets/
│   ├── index.html           Web interface
│   └── libs/                socket.io client
└── case/                    OpenSCAD source of the 3D printed case
```

## Run it

1. Open the project in Arduino App Lab.
2. Connect the Modulino Buttons and Buzzer to the board.
3. Run the app.
4. Open the web interface from the App Lab launch link.

## The case

We designed the case in OpenSCAD and 3D printed it. The Modulino Buttons sit open on the front, and there are vents for the board behind the lid.

The OpenSCAD file is in the `case/` folder, so you can print your own.

## What's next

Since this started as a workshop project, there is plenty of room to grow: more symbols, or a full Morse alphabet.

## Team

Barbara Melloni, Kalina Yankova, Alexandra Alexa
[Uploading station.scad…]()

## License

All rights reserved. No license has been granted for this project.
