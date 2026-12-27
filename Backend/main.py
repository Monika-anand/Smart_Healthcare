import hmac
import os

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel

from db_connection import (
    get_connection,
    get_tables,
    get_table_count,
    create_prediction_table,
    save_prediction,
    get_predictions
)

from model_service import predict_stay
from Chat_service import answer_question


def check_token(x_api_token: str = Header(default="")):
    """Reject requests without the shared token. If API_TOKEN is not set, allow all."""
    expected = os.getenv("API_TOKEN", "")
    if expected and not hmac.compare_digest(x_api_token, expected):
        raise HTTPException(status_code=401, detail="Invalid or missing token")


app = FastAPI(
    title="Smart Healthcare API",
    description="Backend API for Healthcare Analytics",
    version="1.0.0",
    dependencies=[Depends(check_token)]
)


# Create prediction table when server starts
@app.on_event("startup")
def startup_event():
    create_prediction_table()


# Input validation
class PredictionInput(BaseModel):
    age: int
    gender: str
    condition: str
    admission_type: str


# Home API
@app.get("/")
def home():
    return {
        "message": "Welcome to Smart Healthcare API",
        "status": "Running"
    }


# Health API
@app.get("/health")
def health_check():
    return {
        "status": "Healthy",
        "database": "Connected"
    }


# Database tables API
@app.get("/tables")
def database_tables():
    tables = get_tables()

    return {
        "available_tables": tables
    }


# Database statistics API
@app.get("/statistics")
def database_statistics():
    tables = get_tables()

    statistics = {}

    for table in tables:
        statistics[table] = get_table_count(table)

    return statistics


# Patient prediction API
@app.post("/predict")
def predict(data: PredictionInput):

    result = predict_stay(
        data.age,
        data.gender,
        data.condition,
        data.admission_type
    )

    prediction_id = save_prediction(
        data.age,
        data.gender,
        data.condition,
        data.admission_type,
        result
    )

    return {
        "message": "Prediction saved successfully",
        "prediction_id": prediction_id,
        "predicted_days": result
    }


# Patient prediction history API
@app.get("/predictions")
def prediction_history():

    records = get_predictions()

    return {
        "total_records": len(records),
        "predictions": records
    }


def query(sql):
    conn = get_connection()
    try:
        return [dict(r) for r in conn.execute(sql).fetchall()]
    finally:
        conn.close()


def iso(col):  # dd-mm-yyyy -> yyyy-mm-dd
    return f"""substr("{col}",7,4)||'-'||substr("{col}",4,2)||'-'||substr("{col}",1,2)"""


# Dashboard API
@app.get("/dashboard")
def dashboard():
    return query(f"""SELECT COUNT(*) AS total_patients,
        ROUND(AVG(julianday({iso('Discharge Date')})
                - julianday({iso('Date of Admission')})), 1) AS avg_stay
        FROM patients""")[0]


# Low stock API
@app.get("/inventory/low-stock")
def low_stock():
    return query("""SELECT * FROM medicine_inventory
        WHERE quantity_available <= reorder_level""")


# Chatbot API
class ChatInput(BaseModel):
    question: str


@app.post("/chat")
def chat(data: ChatInput):
    try:
        return {"answer": answer_question(data.question)}
    except Exception as error:
        print("Chat error:", error)
        raise HTTPException(status_code=502, detail="Chat service failed")


# Patient analytics API
@app.get("/analytics")
def analytics():
    def count_by(column):
        rows = query(f"""SELECT "{column}" AS name, COUNT(*) AS total
            FROM patients GROUP BY "{column}" ORDER BY total DESC""")
        return {row["name"]: row["total"] for row in rows}

    return {
        "Medical Condition": count_by("Medical Condition"),
        "Admission Type": count_by("Admission Type"),
        "Gender": count_by("Gender")
    }


# Patient feedback API
@app.get("/feedback")
def feedback():
    sentiment = query("""SELECT sentiment AS name, COUNT(*) AS total
        FROM patient_feedback GROUP BY sentiment""")
    rating = query("""SELECT department AS name, ROUND(AVG(rating), 2) AS total
        FROM patient_feedback GROUP BY department""")

    return {
        "sentiment": {row["name"]: row["total"] for row in sentiment},
        "rating": {row["name"]: row["total"] for row in rating}
    }


# Monthly admissions API
@app.get("/trends")
def trends():
    rows = query(f"""SELECT substr({iso('Date of Admission')}, 1, 7) AS month,
        COUNT(*) AS total
        FROM patients GROUP BY month ORDER BY month""")
    return {row["month"]: row["total"] for row in rows}