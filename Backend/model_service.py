
import joblib
import pandas as pd
from pathlib import Path

# Get project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Model file path
MODEL_PATH = BASE_DIR / "models" / "los_prediction_model.pkl"

# Load trained model
model = joblib.load(MODEL_PATH)


def predict_stay(age, gender, condition, admission_type):

    input_data = pd.DataFrame([{
        "Age": age,
        "Gender": gender,
        "Medical Condition": condition,
        "Admission Type": admission_type
    }])

    prediction = model.predict(input_data)[0]

    return round(max(0, float(prediction)), 2)
