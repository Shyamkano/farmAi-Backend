"""
convert_tflite.py
-----------------
One-shot script to convert the Keras disease detection model to TFLite.
Run once from the Backend/ folder:

    python convert_tflite.py

Outputs: Backend/models/farm_disease_model.tflite
"""

import os
import tensorflow as tf

BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
KERAS_PATH  = os.path.join(BASE_DIR, "models", "farm_disease_model.keras")
TFLITE_PATH = os.path.join(BASE_DIR, "models", "farm_disease_model.tflite")


def convert():
    print(f"Loading Keras model from:\n  {KERAS_PATH}\n")

    model = tf.keras.models.load_model(KERAS_PATH)

    # -------------------------------------------------------
    # Convert with DEFAULT optimisation (dynamic range quant)
    # Reduces model size ~4x with minimal accuracy loss.
    # -------------------------------------------------------
    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    converter.optimizations = [tf.lite.Optimize.DEFAULT]

    print("Converting to TFLite (with DEFAULT optimization)...")
    tflite_model = converter.convert()

    os.makedirs(os.path.dirname(TFLITE_PATH), exist_ok=True)

    with open(TFLITE_PATH, "wb") as f:
        f.write(tflite_model)

    keras_mb  = os.path.getsize(KERAS_PATH)  / (1024 * 1024)
    tflite_mb = os.path.getsize(TFLITE_PATH) / (1024 * 1024)

    print(f"\nConversion complete!")
    print(f"   Keras  model : {keras_mb:.1f} MB  ->  {KERAS_PATH}")
    print(f"   TFLite model : {tflite_mb:.1f} MB  ->  {TFLITE_PATH}")
    print(f"   Size reduction: {(1 - tflite_mb/keras_mb)*100:.0f}%")


if __name__ == "__main__":
    convert()
