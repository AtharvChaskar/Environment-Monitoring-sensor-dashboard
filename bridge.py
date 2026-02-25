import serial
import time
import firebase_admin
from firebase_admin import credentials, firestore

# --- Firebase Setup ---
# IMPORTANT: Your 'serviceAccountKey.json' file must be in the same folder as this script.
try:
    # Check if the app is already initialized to prevent errors on script restart
    if not firebase_admin._apps:
        cred = credentials.Certificate('serviceAccountKey.json')
        firebase_admin.initialize_app(cred)
    db = firestore.client()
    print("Successfully connected to Firebase.")
except Exception as e:
    print(f"Error connecting to Firebase: {e}")
    print("Please ensure 'serviceAccountKey.json' is correct and in the same folder.")
    exit()

# --- Serial Port Setup ---
SERIAL_PORT = 'COM5'  
BAUD_RATE = 9600

print(f"Attempting to connect to Arduino on port {SERIAL_PORT}...")

try:
    arduino = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=2)
    time.sleep(2)
    print("Successfully connected to Arduino.")
except serial.SerialException as e:
    print(f"Fatal Error: Could not connect to Arduino on {SERIAL_PORT}.")
    print(f"Please check the port name in this script and ensure the Arduino is connected.")
    print(f"Details: {e}")
    exit()

# --- SENSOR THRESHOLDS ---
# Update these numbers to your calibrated values.
TEMP_THRESHOLD = 30      
HUMIDITY_THRESHOLD = 90  
MQ2_THRESHOLD = 300      
MQ7_THRESHOLD = 300      
SOUND_THRESHOLD = 200    
FLAME_THRESHOLD = 200    

# --- Main Loop ---
while True:
    try:
        if arduino.in_waiting > 0:
            line = arduino.readline().decode('utf-8').strip()

            if "Temp:" in line and "Alert Level:" in line:
                print(f"Received from Arduino: {line}")

                parts = line.split('|')
                data_to_send = {}
                try:
                    for part in parts:
                        key_value = part.split(':')
                        key = key_value[0].strip()
                        value = key_value[1].strip()
                        if "Temp" in key: data_to_send['temperature'] = float(value.replace('C', ''))
                        elif "Humidity" in key: data_to_send['humidity'] = float(value.replace('%', ''))
                        elif "MQ2 Gas" in key: data_to_send['mq2_gas'] = int(value)
                        elif "MQ7 Gas" in key: data_to_send['mq7_gas'] = int(value)
                        elif "Sound" in key: data_to_send['sound'] = int(value)
                        elif "Flame" in key: data_to_send['flame'] = int(value)
                        elif "Alert Level" in key: data_to_send['alert_level'] = int(value)
                    
                    timestamp = firestore.SERVER_TIMESTAMP
                    data_to_send['timestamp'] = timestamp

                    # Task 1: Update the 'latest' document for the live view
                    latest_ref = db.collection('sensor_data').document('latest')
                    latest_ref.set(data_to_send)
                    
                    # Task 2: Save a copy to the sensor history for chart lookups
                    sensor_history_ref = db.collection('sensor_history').document()
                    sensor_history_ref.set(data_to_send)

                    # Task 3: If there is an alert, save a specific record to the alert history
                    if data_to_send['alert_level'] > 0:
                        alert_type = "Unknown Alert" # Default value
                        alert_value = ""
                        # Determine the specific cause of the alert using the corrected thresholds
                        if data_to_send['flame'] < FLAME_THRESHOLD:
                            alert_type = "Flame Detected"
                            alert_value = f"Value: {data_to_send['flame']}"
                        elif data_to_send['mq2_gas'] > MQ2_THRESHOLD or data_to_send['mq7_gas'] > MQ7_THRESHOLD:
                            alert_type = "Dangerous Gas"
                            alert_value = f"MQ2:{data_to_send['mq2_gas']}, MQ7:{data_to_send['mq7_gas']}"
                        elif data_to_send['temperature'] > TEMP_THRESHOLD:
                            alert_type = "High Temperature"
                            alert_value = f"Temp: {data_to_send['temperature']}°C"
                        elif data_to_send['humidity'] > HUMIDITY_THRESHOLD:
                            alert_type = "High Humidity"
                            alert_value = f"Humidity: {data_to_send['humidity']}%"
                        elif data_to_send['sound'] > SOUND_THRESHOLD:
                            alert_type = "Loud Noise"
                            alert_value = f"Value: {data_to_send['sound']}"
                        
                        alert_data = {
                            "type": alert_type,
                            "details": alert_value,
                            "timestamp": timestamp
                        }
                        alert_history_ref = db.collection('alert_history').document()
                        alert_history_ref.set(alert_data)
                        print(f"!!! ALERT LOGGED: {alert_data} !!!")

                    print(f"Successfully sent data to Firebase.\n")

                except (IndexError, ValueError) as parse_error:
                    print(f"--> Warning: Could not parse the line: '{line}'. Skipping. Error: {parse_error}")
            
    except KeyboardInterrupt:
        print("\nProgram stopped by user.")
        break
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        time.sleep(5)

arduino.close()
print("Serial connection closed.")

