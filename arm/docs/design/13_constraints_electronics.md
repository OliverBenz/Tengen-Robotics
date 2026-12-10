# Constraints & options — electronics and controller

**Status: partly superseded by D46 (2026-11-25).** The current design uses a 24 V supply, TMC2209 drivers for J1, J2
and Z, a NEMA 17 pancake Z motor on a GT2 belt, an opto touch-down sensor on the cup buffer, and Z homing by
StallGuard.

The earlier status (D22, D43/D44) was:
- an RP2350 (Pico 2), with TMC2209 drivers for J1/J2;
- the **28BYJ-48 converted to bipolar on one of the user's DRV8825** (resistance-limited at 12 V, ≈ 0.12 A);
- a 12 V 5 A brick, with the 12 V pump on a MOSFET;
- a **5–6 V NC 2-way valve as a vent valve**, on a MOSFET from the 5 V buck converter.

The options below are kept for traceability.

## Power on hand
- **Bench lab supply: 0–30 V, 0–5 A**, with short-circuit alarm, output switch, 4-digit display and encoder knob.
  - Ideal for **bring-up**: the current limit protects against wiring mistakes.
  - For the finished robot, a fixed PSU (for example 24 V 5 A) may be preferable, so the lab supply stays free. That
    is an open question.
- Rails needed: motor supply 12 or 24 V, logic 5 V and/or 3.3 V, pump and valve (voltage unknown, D10). Plan **one
  main rail (12 or 24 V) plus buck converters**.

## I/O requirements (current design)
| Function | Count | Type |
|---|---|---|
| J1, J2 stepper (NEMA 17) | 2 | STEP/DIR (or UART/SPI smart driver) |
| Z actuator | 1 | Stepper STEP/DIR, or another type (open) |
| Spare stepper channel | 1 | Reserve (for example a tray agitator or feeder, if the tray design needs one) |
| Homing switches J1, J2, Z | 3 | Digital in (roller micro switches on hand) |
| Pump | 1 | Low-side MOSFET, PWM capable |
| Valve | 1 | Low-side MOSFET, plus a flyback diode |
| Optional joint encoders J1, J2 (I5) | 2 | AS5600: I²C (same fixed address, so 2 buses or a mux) or analog/PWM output |
| Optional vacuum sensor (stone-held check) | 1 | Analog or I²C pressure sensor |
| Optional stone colour/presence sensor at the tip | 1 | Analog reflectance or I²C colour sensor |
| Host link | 1 | USB serial (the host runs the engine through GTP, I15) |
| E-stop | 1 | Hardware cut of motor power, plus a digital in |

## Stepper driver options
| Driver | Notes |
|---|---|
| A4988 (on hand) | Works and is cheap. Noisy, up to 1/16 microstep, no diagnostics |
| **TMC2209** | Silent (StealthChop), 1/256 interpolation, UART configuration, **StallGuard** sensorless stall detection, which supports the "stop, don't push" safety rule (I14). Pin-compatible with the A4988 sockets |
| TMC5160 | High current, SPI, built-in motion controller. Probably overkill |

## Microcontroller candidates (not decided)
| Option | Strengths | Weaknesses |
|---|---|---|
| **Arduino UNO + CNC Shield V3** (shield on hand, UNO to order) | Known and cheap; GRBL available | 8-bit, 16 MHz: limited step rate and RAM. Few free pins (pump, valve, encoders, sensors are tight). SCARA kinematics would have to run on the host |
| **RP2040 / RP2350** (for example Pico 2) | **PIO state machines generate step pulses in hardware**, which is very nice low-level work: jitter-free multi-axis stepping. Dual core, cheap, 3.3 V | No off-the-shelf SCARA firmware, so the firmware is custom (that's the point). Needs level-shifting or 3.3 V-compatible drivers (TMC2209 is fine) |
| **STM32** (for example the F4 or G4 series) | Hardware timers for step generation, FPU, many peripherals (2× I²C for the AS5600s, ADCs, encoder timers). Industry-grade low-level practice | Steeper toolchain; custom firmware |
| ESP32 | Wi-Fi/BLE, enough speed, cheap | Timer and step generation are less clean; Wi-Fi isn't required |
| 3D-printer board (for example a 32-bit board with TMC2209 sockets) running Klipper or another firmware | Drivers, MOSFETs, thermistor inputs and endstops on one board, and fast. Klipper supports custom kinematics | Less "own" low-level engineering; Klipper needs a Linux host |

**First lean (not a decision):** RP2350 or STM32, with TMC2209 drivers and custom firmware:
- A synchronised multi-axis planner (I9), with the IK on the MCU or the host.
- StallGuard for collision stop.
- Optional AS5600 closed-loop correction.

The UNO + CNC shield stays useful as a **quick bring-up rig** for motor and belt tests.

## Z actuator — swappable head (D19)
**v1:** the 28BYJ-48 is acceptable, because speed isn't the main concern yet. Design the Z/pickup head as a
**module** with a defined interface:
- a mechanical mount at the end of L2,
- the vacuum hose,
- one stepper connector (4 wires) plus an endstop (and optional sensor) connector.

Faster actuators can then replace it later. Keep the wiring of one stepper channel through the arm capable of
NEMA-class current (≥ 1.5 A).

| Option | Speed | Mass at tip | Notes |
|---|---|---|---|
| 28BYJ-48 (on hand) | About 16 mm/s (5 V); about 30 mm/s overdriven bipolar | About 37 g | Too slow for ≤ 4 s cycles unless strokes are short |
| Small NEMA 11 / NEMA 14 with a lead screw or rack | 50–150 mm/s | 100–200 g | Fast, but heavier at the tip |
| NEMA 17 at the **base**, driving the tip lift by a cord, belt or Bowden cable through the arm | Fast | Very light tip | Avoid the cord-lift-with-spring layout of commercial Go robots (D9). An own design would be needed |
| Micro servo with a linkage or rack | Fast (about 0.1 s per 60°) | About 10–20 g | Short stroke (about 20–30 mm), with a fixed arm plane set close to the board |
| Hobby solenoid | Very fast | About 30–60 g | Two positions only (up/down), noisy |

The decision is still open (open question 3).

## v1 pin budget — RP2350 / Pico 2 (26 usable GPIO; D22)
| Function | Pins | Notes |
|---|---|---|
| J1 STEP, DIR | 2 | PIO step generation |
| J2 STEP, DIR | 2 | PIO |
| Shared driver EN | 1 | Active LOW. Also cut by the E-stop |
| TMC2209 UART (single-wire, both drivers addressed via MS1/MS2) | 2 | TX + RX joined through 1 kΩ |
| Z 28BYJ-48 (ULN2003 IN1–IN4) | 4 | Half-step sequence from PIO or a timer |
| Endstops J1, J2, Z | 3 | Pull-ups, NC wiring (a wire break reads as "triggered") |
| Pump, valve (MOSFET gates) | 2 | Pump PWM-capable |
| Vacuum sensor | 1 (ADC) | GP26 |
| E-stop sense | 1 | Hardware also cuts motor power |
| **Subtotal v1** | **18** | 8 spare |
| Option: StallGuard DIAG J1/J2 | 2 | Or poll SG_RESULT over UART |
| Option: AS5600 ×2 (fixed I²C address) | 4 (I2C0 + I2C1), or 2 ADC on analog out | |
| Option: T2 tray wheels | 3 through a 74HC595 (drives 2× ULN2003) | 8 direct pins would exceed the budget |

Logic levels: the TMC2209 and ULN2003 inputs accept 3.3 V. Endstops and sensors run on 3.3 V.
