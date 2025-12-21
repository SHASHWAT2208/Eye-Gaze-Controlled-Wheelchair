import os
import cv2
import numpy as np
from collections import deque
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.image import ImageDataGenerator

train_dir = os.path.join(os.getcwd(), 'ownDataSet')

datagen = ImageDataGenerator(
    rescale=1./255,
    validation_split=0.2
)

train_data = datagen.flow_from_directory(
    train_dir,
    target_size=(64, 64),
    batch_size=32,
    class_mode='categorical',
    subset='training'
)

classes = list(train_data.class_indices.keys())
print("Detected Classes:", classes)
labels = classes

model = load_model('eye_gaze_model.h5')

# Haar cascade for eyes
eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Camera not accessible")
    exit()

print("Press 'q' to quit webcam window.")

BUFFER_SIZE = 7
MISS_TOLERANCE = 6
MIN_BOX_SIZE = 10
PADDING_RATIO = 0.05

box_buffer = deque(maxlen=BUFFER_SIZE)
miss_count = 0

def clip_box(x1, y1, x2, y2, w, h):
    x1 = max(0, int(round(x1)))
    y1 = max(0, int(round(y1)))
    x2 = min(w, int(round(x2)))
    y2 = min(h, int(round(y2)))
    return x1, y1, x2, y2

def median_box_from_buffer(buf):
    arr = np.array(buf)
    med = np.median(arr, axis=0)
    return int(med[0]), int(med[1]), int(med[2]), int(med[3])

while True:
    ret, frame = cap.read()
    if not ret:
        break

    img_h, img_w = frame.shape[:2]
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    eyes = eye_cascade.detectMultiScale(gray, scaleFactor=1.05, minNeighbors=5, minSize=(15,15))

    detected_box = None
    if len(eyes) >= 2:
        eyes = sorted(eyes, key=lambda e: e[0])
        e1 = eyes[0]; e2 = eyes[1]
        x_min = min(e1[0], e2[0])
        y_min = min(e1[1], e2[1])
        x_max = max(e1[0]+e1[2], e2[0]+e2[2])
        y_max = max(e1[1]+e1[3], e2[1]+e2[3])
        w_box = x_max - x_min
        h_box = y_max - y_min
        side = max(w_box, h_box)
        
        pad = max(1, int(PADDING_RATIO * side))
        cx = x_min + w_box/2
        cy = y_min + h_box/2
        x1 = cx - side/2 - pad
        y1 = cy - side/2 - pad
        x2 = cx + side/2 + pad
        y2 = cy + side/2 + pad
        x1,y1,x2,y2 = clip_box(x1,y1,x2,y2,img_w,img_h)
        if (x2 - x1) >= MIN_BOX_SIZE and (y2 - y1) >= MIN_BOX_SIZE:
            detected_box = (x1, y1, x2, y2)
    elif len(eyes) == 1:
        ex,ey,ew,eh = eyes[0]
        side = max(ew, eh)
        pad = max(1, int(PADDING_RATIO * side))
        cx = ex + ew/2
        cy = ey + eh/2
        x1 = cx - side/2 - pad
        y1 = cy - side/2 - pad
        x2 = cx + side/2 + pad
        y2 = cy + side/2 + pad
        x1,y1,x2,y2 = clip_box(x1,y1,x2,y2,img_w,img_h)
        if (x2 - x1) >= MIN_BOX_SIZE and (y2 - y1) >= MIN_BOX_SIZE:
            detected_box = (x1, y1, x2, y2)

    if detected_box is not None:
        box_buffer.append(detected_box)
        miss_count = 0
    else:
        miss_count += 1
        if len(box_buffer) > 0 and miss_count <= MISS_TOLERANCE:
            box_buffer.append(box_buffer[-1])

    use_box = None
    if len(box_buffer) >= 3:
        bx1, by1, bx2, by2 = median_box_from_buffer(box_buffer)
        use_box = (bx1, by1, bx2, by2)

    if miss_count > MISS_TOLERANCE:
        box_buffer.clear()
        use_box = None

    prediction_text = "No eyes"
    prob = 0.0
    if use_box is not None:
        x1,y1,x2,y2 = use_box
        crop = frame[y1:y2, x1:x2]

        if crop.size != 0 and (x2-x1) > 5 and (y2-y1) > 5:
            crop_rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
            img_for_model = cv2.resize(crop_rgb, (64,64))
            img_for_model = img_for_model.astype('float32') / 255.0
            img_for_model = np.expand_dims(img_for_model, axis=0)

            pred = model.predict(img_for_model)
            idx = np.argmax(pred)
            prediction_text = labels[idx]
            prob = float(np.max(pred))

            preview = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
            preview = cv2.resize(preview, (128,128))
            cv2.imshow('Eye Crop (stable)', preview)

    display_img = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    if use_box is not None:
        x1,y1,x2,y2 = use_box
        cv2.rectangle(display_img, (x1,y1), (x2,y2), (255), 1)
        text = f'Gaze: {prediction_text} ({prob*100:.1f}%)'
    else:
        text = 'Gaze: - (eyes not found)'

    cv2.putText(display_img, text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255), 2)
    cv2.imshow('Eye Gaze Detection (B/W Display)', display_img)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
