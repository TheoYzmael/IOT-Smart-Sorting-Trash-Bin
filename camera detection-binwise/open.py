import cv2
import numpy as np
import serial
import time
from keras.models import load_model

# Load the model
model = load_model("keras_Model.h5", compile=False)

# Load the labels
class_names = ["paper", "cans_bottles", "bio", "non_bio"]

# Set up serial communication with Arduino
arduino = serial.Serial(port='COM5', baudrate=9600, timeout=1)  # Adjust 'COM5' to your port

# Wait for Arduino to be ready
while True:
    if arduino.in_waiting > 0:
        response = arduino.readline().decode().strip()
        if response == "Arduino is ready":
            print("Connection established with Arduino.")
            break
    time.sleep(1)  # Wait a bit before checking again

# CAMERA can be 0 or 1 based on the default camera of your computer
camera = cv2.VideoCapture(0)

# Set the frame rate
camera.set(cv2.CAP_PROP_FPS, 60)

# Define font properties
font = cv2.FONT_HERSHEY_SIMPLEX
font_scale = 0.4  # Adjusted font scale to make text smaller
font_thickness = 1

# Define labels for each quadrant
quadrant_labels = ["paper", "cans_bottles", "bio", "non_bio"]

# Create a dictionary to track the state of each servo
servo_states = {'A': False, 'B': False, 'C': False, 'D': False}

def send_servo_command(servo, state):
    command = f"{servo if state else servo.lower()}\n"
    arduino.write(command.encode())

# Create a named window
cv2.namedWindow("Webcam Image", cv2.WND_PROP_FULLSCREEN)
# Set the window to full screen
cv2.setWindowProperty("Webcam Image", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

while True:
    ret, image = camera.read()

    # Make a copy of the image for displaying text
    image_with_text = image.copy()

    # Divide the image into quadrants
    num_quadrants_x = 2
    num_quadrants_y = 2
    height, width, _ = image.shape
    quadrant_width = width // num_quadrants_x
    quadrant_height = height // num_quadrants_y

    for y in range(num_quadrants_y):
        for x in range(num_quadrants_x):
            # Calculate the coordinates for the rectangle
            top_left = (x * quadrant_width, y * quadrant_height)
            bottom_right = ((x + 1) * quadrant_width, (y + 1) * quadrant_height)

            # Draw the rectangle around the quadrant
            cv2.rectangle(image_with_text, top_left, bottom_right, (0, 255, 0), 2)

            # Crop the current quadrant
            quadrant_image = image[y * quadrant_height:(y + 1) * quadrant_height,
                                    x * quadrant_width:(x + 1) * quadrant_width]

            # Perform object detection on the current quadrant
            resized_image = cv2.resize(quadrant_image, (224, 224), interpolation=cv2.INTER_AREA)
            quadrant_input = np.asarray(resized_image, dtype=np.float32).reshape(1, 224, 224, 3)
            quadrant_input = (quadrant_input / 127.5) - 1
            quadrant_prediction = model.predict(quadrant_input)
            quadrant_index = np.argmax(quadrant_prediction)
            quadrant_confidence_score = quadrant_prediction[0][quadrant_index]

            # Ensure the quadrant index is within the valid range
            if quadrant_index < len(class_names):
                quadrant_class_name = class_names[quadrant_index]
            else:
                quadrant_class_name = "Unknown"

            # Display both the predefined quadrant label and the class name
            # Determine the position for displaying the text
            quadrant_label = quadrant_labels[y * num_quadrants_x + x]

            if quadrant_confidence_score >= 0.9 and quadrant_class_name != "Unknown":
                text = f"{quadrant_label}: Detected: {quadrant_class_name} ({quadrant_confidence_score:.2f})"
                if y == 0 and x == 0 and quadrant_class_name == "paper" and not servo_states['A']:
                    send_servo_command('A', True)
                    servo_states['A'] = True
                elif y == 0 and x == 1 and quadrant_class_name == "cans_bottles" and not servo_states['B']:
                    send_servo_command('B', True)
                    servo_states['B'] = True
                elif y == 1 and x == 0 and quadrant_class_name == "bio" and not servo_states['C']:
                    send_servo_command('C', True)
                    servo_states['C'] = True
                elif y == 1 and x == 1 and quadrant_class_name == "non_bio" and not servo_states['D']:
                    send_servo_command('D', True)
                    servo_states['D'] = True
            else:
                text = f"{quadrant_label}: No Detection"
                if y == 0 and x == 0 and servo_states['A']:
                    send_servo_command('A', False)
                    servo_states['A'] = False
                elif y == 0 and x == 1 and servo_states['B']:
                    send_servo_command('B', False)
                    servo_states['B'] = False
                elif y == 1 and x == 0 and servo_states['C']:
                    send_servo_command('C', False)
                    servo_states['C'] = False
                elif y == 1 and x == 1 and servo_states['D']:
                    send_servo_command('D', False)
                    servo_states['D'] = False

            text_size = cv2.getTextSize(text, font, font_scale, font_thickness)[0]
            text_position = (x * quadrant_width + 10, (y + 1) * quadrant_height - 20)

            # Put text on the image
            cv2.putText(image_with_text, text, text_position, font, font_scale, (0, 255, 0), font_thickness)

    # Display the webcam image with text and boxes
    cv2.imshow("Webcam Image", image_with_text)

    # Listen to the keyboard for presses
    if cv2.waitKey(1) & 0xFF == 27:  # ESC key to break
        break

camera.release()
cv2.destroyAllWindows()
arduino.close()
