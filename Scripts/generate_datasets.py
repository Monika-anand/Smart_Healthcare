
import pandas as pd
import random
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "raw"
DATA_PATH.mkdir(parents=True, exist_ok=True)

# 1. Generate 500 medicine records
medicines = [
    "Paracetamol", "Amoxicillin", "Cetirizine",
    "Metformin", "Atorvastatin", "Omeprazole",
    "Ibuprofen", "Azithromycin", "Amlodipine",
    "Vitamin C", "Pantoprazole", "Losartan"
]

categories = [
    "Pain Relief", "Antibiotic", "Antihistamine",
    "Diabetes", "Cardiovascular", "Gastrointestinal",
    "Vitamin"
]

inventory = []

for i in range(1, 501):
    inventory.append({
        "medicine_id": i,
        "medicine_name": random.choice(medicines),
        "category": random.choice(categories),
        "quantity_available": random.randint(0, 500),
        "unit_price": round(random.uniform(5, 500), 2),
        "reorder_level": random.randint(20, 100),
        "supplier": f"Supplier_{random.randint(1, 10)}"
    })

medicine_df = pd.DataFrame(inventory)
medicine_df.to_csv(DATA_PATH / "medicine_inventory.csv", index=False)

# 2. Generate 2000 patient feedback records
positive_comments = [
    "The hospital staff were very helpful.",
    "Excellent service and clean environment.",
    "The doctor explained everything clearly.",
    "Very good patient care.",
    "The appointment process was smooth."
]

negative_comments = [
    "The waiting time was too long.",
    "The hospital was crowded.",
    "The service was not satisfactory.",
    "There was a delay in the appointment.",
    "The staff response was poor."
]

neutral_comments = [
    "The hospital service was average.",
    "The appointment was completed.",
    "The overall experience was normal.",
    "The facilities were satisfactory.",
    "The consultation was okay."
]

feedback = []

for i in range(1, 2001):
    rating = random.randint(1, 5)

    if rating >= 4:
        sentiment = "Positive"
        comment = random.choice(positive_comments)
    elif rating <= 2:
        sentiment = "Negative"
        comment = random.choice(negative_comments)
    else:
        sentiment = "Neutral"
        comment = random.choice(neutral_comments)

    feedback.append({
        "feedback_id": i,
        "patient_id": random.randint(1, 40235),
        "department": random.choice([
            "Cardiology", "Neurology", "Orthopedics",
            "General Medicine", "Pediatrics"
        ]),
        "rating": rating,
        "feedback_text": comment,
        "sentiment": sentiment
    })

feedback_df = pd.DataFrame(feedback)
feedback_df.to_csv(DATA_PATH / "patient_feedback.csv", index=False)

print("Datasets generated successfully!")
print("Medicine inventory:", medicine_df.shape)
print("Patient feedback:", feedback_df.shape)
print("Saved location:", DATA_PATH)

