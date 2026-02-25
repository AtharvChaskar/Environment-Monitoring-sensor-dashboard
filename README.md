# Environment Monitoring Sensor Dashboard

A real-time, IoT-based environmental monitoring system that captures physical sensor data and visualizes it through a live web dashboard. 

This project demonstrates a complete end-to-end hardware and software integration, bridging microcontrollers with a cloud database to make physical data accessible from anywhere.

## System Architecture

* **Hardware:** Arduino Uno
* **Sensors:** * **MQ-2:** Combustible gas and smoke detection
    * **MQ-7:** Carbon Monoxide (CO) detection
    * **DHT11:** Temperature and humidity tracking
* **Middleware:** Python (`bridge.py`) used to establish serial communication between the Arduino and the database.
* **Backend/Cloud:** Firebase (Realtime Database & Hosting)
* **Frontend:** HTML/Web interface (`public/index.html`)

## How It Works

1.  **Data Collection:** The Arduino Uno continuously polls the MQ-2, MQ-7, and DHT11 sensors for environmental data.
2.  **Serial Communication:** A custom Python bridge script (`bridge.py`) reads the serial output from the Arduino.
3.  **Cloud Sync:** The Python script authenticates and pushes the live data securely to a Firebase database.
4.  **Live Dashboard:** The frontend website, hosted on Firebase (`firebase.json`), listens for state changes in the database and dynamically updates the user interface in real-time without needing page refreshes.

## Setup & Local Execution

*Note: Firebase `serviceAccountKey.json` is intentionally excluded from this repository for security purposes.*

1.  Connect the Arduino Uno with the respective MQ and DHT sensors.
2.  Flash the Arduino with the sensor-reading C++ code.
3.  Install Python dependencies and configure your own Firebase credentials.
4.  Run `python bridge.py` to begin the data stream.
5.  Deploy the `public/` directory to a local server or Firebase Hosting to view the dashboard.
