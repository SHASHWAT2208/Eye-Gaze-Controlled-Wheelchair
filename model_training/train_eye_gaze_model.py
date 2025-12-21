import os
import cv2
import numpy as np
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping
import matplotlib.pyplot as plt

train_dir =os.path.join(os.getcwd(), 'ownDataSet')

datagen = ImageDataGenerator(
    rescale=1./255,
    validation_split=0.2
)

train_data= datagen.flow_from_directory(
    train_dir,
    target_size=(64, 64),
    batch_size=32,
    class_mode='categorical',
    subset='training'
)

val_data=datagen.flow_from_directory(
    train_dir,
    target_size=(64, 64),
    batch_size=32,
    class_mode= 'categorical',
    subset='validation'
)

classes = list(train_data.class_indices.keys() )
print("Detected Classes:", classes)

model = Sequential([
    Conv2D(32, (3, 3), activation='relu',input_shape=(64,64,3)),
    MaxPooling2D(2, 2),

    Conv2D(64, (3,3) , activation='relu'),
    MaxPooling2D(2,2),

    Conv2D(128, (3,3), activation='relu'),
    MaxPooling2D(2,2),

    Flatten(),
    Dense(128, activation ='relu'),
    Dropout(0.5),
    Dense(len(classes), activation='softmax')
])

model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
model.summary()

early_stop = EarlyStopping(monitor='val_loss', patience=3, restore_best_weights=True)

history = model.fit(
    train_data,
    epochs=10,
    validation_data = val_data,
    callbacks =[early_stop]
)

model.save('eye_gaze_model.h5')
print("Model saved successfully!")

plt.plot(history.history['accuracy'],label='train_acc')
plt.plot(history.history['val_accuracy'], label='val_acc')
plt.legend()
plt.title('Model Accuracy')
plt.show()
