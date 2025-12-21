# Eye Gaze Controlled Wheelchair 

## Overview
The **Eye Gaze Controlled Wheelchair** is an assistive technology project designed to help individuals with severe physical disabilities control a wheelchair using only eye movements.  
The system uses **computer vision and a CNN-based deep learning model** to detect eye gaze directions (Centre, Left, Right) in real time and converts them into motion commands for the wheelchair via an **ESP8266 microcontroller**.

This project focuses on providing a **hands-free, low-cost, and non-invasive mobility solution**.

---

## System Architecture
The project is divided into three core components:

1. **CNN Model Training (Python)**  
   Trains a deep learning model to classify eye gaze directions.

2. **Live Eye Gaze Prediction (Python)**  
   Captures live camera feed, detects eyes, performs CNN inference, and sends gaze commands to ESP8266 via Wi-Fi.

3. **Embedded Motor Control (ESP8266)**  
   Receives commands and controls DC motors using an L298N motor driver.

---

## Project Folder Structure

Eye-Gaze Controlled Wheelchair/
│

├── model_training/

│ └── train_eye_gaze_model.py

│

├── live_prediction/

│ └── live_gaze_prediction.py

│

├── esp8266_code/

│ └── esp8266_motor_control.ino

│

├── ownDataSet/

│ ├── Centre/

│ ├── Left/

│ └── Right/

│

└── README.md


---

## Dataset Description
The dataset is manually collected and organized into three classes:

- **Centre** -> 30 images  
- **Left** -> 30 images  
- **Right** -> 30 images  

Each folder contains eye images corresponding to the gaze direction.  
This dataset is used to train the CNN model for eye gaze classification.

---

## Applications
- Assistive mobility for physically disabled individuals
- Human–Computer Interaction (HCI)
- AI-based healthcare solutions
- Hands-free control systems

---

## Author
**Divyank Kushwaha**  
B.Tech (Electronics and Communication Engineering)  
Madan Mohan Malaviya University of Technology, Gorakhpur
