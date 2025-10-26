AE (Applied Electronics) Report: Physical Robot Parts List

This document outlines the parts and circuit diagram required to build a physical version of our simulated line-following robot, as per the hackathon requirements.

1. Parts List

Component

Quantity

Justification

Microcontroller





Raspberry Pi 4 (4GB)

1

Required to run ROS 2, which handles high-level processing (camera vision, control logic).

Chassis





3D Printed Chassis

1

A custom chassis (matching our CAD) to mount all components compactly.

Motors & Drive





N20 DC Geared Motors (12V)

2

Provide high torque in a small form factor, suitable for a small robot.

N20 Motor Brackets

2

To mount motors to the chassis.

Wheels (50mm Diameter)

2

To match the 0.05m radius from our simulation.

360-degree Ball Caster

1

Matches our URDF's caster wheel for stability and free movement.

Motor Driver





L298N Motor Driver

1

A simple, robust driver that can control two DC motors with direction and PWM (speed) control from the Pi.

Sensor (Vision)





USB Webcam

1

Acts as our "camera_link" sensor. Connects directly to the Raspberry Pi for vision processing with OpenCV.

Power System





11.1V 3S LiPo Battery

1

Provides sufficient voltage (11.1V) for the 12V motors and can be regulated for the Pi.

5V UBEC Regulator

1

Steps down the 11.1V from the LiPo to a clean, stable 5V to power the Raspberry Pi.

Jumper Wires & Connectors

1 pack

For wiring all components.

2. Bonus: Circuit Diagram

(A text-based diagram showing the connections)

[ 11.1V 3S LiPo ]
      |
      +---[ L298N Motor Driver (12V IN) ]---+---[ Right Motor ]
      |         |                          |
      |         | (IN1, IN2, ENA)          +---[ Left Motor ]
      |         |
      +---[ 5V UBEC Regulator ]
                |
                +---[ Raspberry Pi 4 (5V Power IN) ]
                          |
                          | (GPIO Pins) ---> (IN1, IN2, ENA) [L298N]
                          | (GPIO Pins) ---> (IN3, IN4, ENB) [L298N]
                          |
                          | (USB Port) ----> [ USB Webcam ]
