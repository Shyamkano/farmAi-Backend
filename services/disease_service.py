import os
import io
import numpy as np
from PIL import Image

# -----------------------------
# Class names (must match training folder order)
# -----------------------------

CLASS_NAMES = [
    "Corn Gray leaf spot",
    "Corn leaf blight",
    "Corn rust leaf",
    "Tomato Early blight leaf",
    "Tomato leaf",
    "Tomato leaf late blight",
]

IMG_SIZE = (128, 128)

BASE_DIR     = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KERAS_PATH   = os.path.join(BASE_DIR, "models", "farm_disease_model.keras")
TFLITE_PATH  = os.path.join(BASE_DIR, "models", "farm_disease_model.tflite")

# Lazily loaded so startup is fast
_keras_model  = None
_tflite_inter = None


# -----------------------------
# Lazy loaders
# -----------------------------

def _load_keras():
    global _keras_model
    if _keras_model is None:
        import tensorflow as tf
        _keras_model = tf.keras.models.load_model(KERAS_PATH)
    return _keras_model


def _load_tflite():
    global _tflite_inter
    if _tflite_inter is None:
        import tensorflow as tf
        interpreter = tf.lite.Interpreter(model_path=TFLITE_PATH)
        interpreter.allocate_tensors()
        _tflite_inter = interpreter
    return _tflite_inter


# -----------------------------
# Shared image preprocessing
# -----------------------------

def _preprocess(image_bytes: bytes) -> np.ndarray:
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    image = image.resize(IMG_SIZE)
    arr   = np.array(image, dtype=np.float32) / 255.0
    return np.expand_dims(arr, axis=0)          # shape: (1, 128, 128, 3)


def _build_response(predictions: np.ndarray, engine: str) -> dict:
    probs  = predictions[0]
    index  = int(np.argmax(probs))
    conf   = float(probs[index])

    all_classes = {
        CLASS_NAMES[i]: round(float(probs[i]), 4)
        for i in range(len(CLASS_NAMES))
    }

    return {
        "disease":        CLASS_NAMES[index],
        "confidence":     round(conf, 4),
        "confidence_pct": f"{conf * 100:.2f}%",
        "engine":         engine,
        "all_classes":    all_classes,
    }


# -----------------------------
# Public predict functions
# -----------------------------

def predict_disease_keras(image_bytes: bytes) -> dict:
    """Use the full Keras model (online / server-side)."""
    model  = _load_keras()
    arr    = _preprocess(image_bytes)
    preds  = model.predict(arr, verbose=0)
    return _build_response(preds, engine="keras")


def predict_disease_tflite(image_bytes: bytes) -> dict:
    """Use the TFLite model (offline-friendly, fast)."""
    interpreter = _load_tflite()

    input_details  = interpreter.get_input_details()
    output_details = interpreter.get_output_details()

    arr = _preprocess(image_bytes)
    interpreter.set_tensor(input_details[0]["index"], arr)
    interpreter.invoke()

    preds = interpreter.get_tensor(output_details[0]["index"])
    return _build_response(preds, engine="tflite")
