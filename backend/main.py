from fastapi import FastAPI, UploadFile, File
import numpy as np
import cv2
import tensorflow as tf
import pyttsx3
import threading
from utils.label_map import CLASS_LABELS, DEFAULT_MESSAGE
from fastapi.middleware.cors import CORSMiddleware

# ---------------- APP SETUP ----------------
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_PATH = "traffic_sign_model.h5"
CONFIDENCE_THRESHOLD = 0.70

model = tf.keras.models.load_model(MODEL_PATH)

# ---------------- TTS (FIXED) ----------------
def speak_async(text: str):
    """
    Create a NEW TTS engine per request and run it in a thread.
    This avoids the 'audio plays only once' issue.
    """
    def run():
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
        engine.stop()

    threading.Thread(target=run, daemon=True).start()

# ---------------- IMAGE PREPROCESSING ----------------
def preprocess(image_bytes):
    img = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(img, cv2.IMREAD_COLOR)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, (32, 32))
    img = img / 255.0
    img = np.expand_dims(img, axis=0)
    return img

# ---------------- PREDICTION API ----------------
@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    image_bytes = await file.read()
    img = preprocess(image_bytes)

    preds = model.predict(img, verbose=0)[0]
    class_id = int(np.argmax(preds))
    confidence = float(np.max(preds))

    # LOW CONFIDENCE → SAFE DEFAULT
    if confidence < CONFIDENCE_THRESHOLD:
        label, message = DEFAULT_MESSAGE
        speak_async(message)
        return {
            "label": label,
            "confidence": confidence,
            "message": message
        }

    # NORMAL CASE
    label, message = CLASS_LABELS.get(class_id, DEFAULT_MESSAGE)
    speak_async(message)

    return {
        "label": label,
        "confidence": confidence,
        "message": message
    }
