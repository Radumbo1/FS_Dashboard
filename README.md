# Formula Student Dashboard

This is the sub-system that displays the relevant vehicle data to the driver during the race, just like a real vehicle dashboard. The pilot can switch between multiple screens with the use of a button, having access to different styles of UI.

It was developed during my 1st year volunteering at **ART TU Cluj-Napoca Formula Student Team**. (2023 - 2024)

If you want to skip the boring details and just see the dashboard, **click [here.](#pictures_and_screenshots)**

## Table of Contents
- [Components](#components)
- [Wiring Diagram](#wiring_diagram)
- [Software Design](#software_design)
- [Pictures and Screenshots](#pictures_and_screenshots)

# Components

**Hardware Side**

For the hardware side of the project, I used:

- Raspberry Pi Zero W 2
- 3.5 inch 500 nits HDMI display
- MCP 2515 CAN Bus module

**Python Libraries**

- tkinter
- time
- can
- subprocess
- threading
- RPi.GPIO

# Wiring_Diagram

![screenshot](pictures/wiring_diagram.png)

# Software_Design

The code itself is structured in multiple pages, at the moment having just two, StartPage and NextPage, being separate classes, again having low coupling. The code is extensive and therefore not included in this documentation, but for future development there can be added multiple screens, just by creating another class.

The method for changing the screen is change-screen(), which reads a global variable and depending on its value, changes the screens. For reading the input from the button, the method read-input() creates a separate thread specifically for that purpose, and reads the input from PIO pin 10.

A dictionary which pairs the name and the value is used for storing the data received from the ECU. Reading from the CAN Bus takes place in the Read-CAN() method, which checks the message ID and based on that, knows which values from the dictionary to update.

The app uses 3 threads in total, one for reading the input, one for reading the CAN Bus messages and one for displaying the interface.

# Pictures_and_Screenshots

This is the functional dashboard on the StartPage and NextPage, alongside the packaging:

<div style="display: flex; gap: 10px;">
  <img src="pictures/20240802_211621.jpg" alt="StartPage" width="300"/>
  <img src="pictures/20240802_211847.jpg" alt="NextPage" width="300"/>
  <img src="pictures/IMG-20240802-WA0002.jpg" alt="Packaging" width="450"/>
</div>

This is a screenshot of the StartPage:

<img src="pictures/Screenshot 2024-04-08 163937.png" alt="screenshot" width="300"/>

This is the dashboard in the steering wheel, not yet installed to the vehicle:

<img src="pictures/20240802_212134a.jpg" alt="screenshot" width="500"/>





