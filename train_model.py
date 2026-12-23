
import joblib
import os
import pandas as pd
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

import numpy as np

# Load healthcare dataset
df = pd.read_csv("data/raw/healthcare_dataset.csv")

# Convert dates
df["Date of Admission"] = pd.to_datetime(
    df["Date of Admission"],
    dayfirst=True
)

df["Discharge Date"] = pd.to_datetime(
    df["Discharge Date"],
    dayfirst=True
)

# Calculate Length of Stay
df["Length of Stay"] = (
    df["Discharge Date"] - df["Date of Admission"]
).dt.days


# Select input features
X = df[
    [
        "Age",
        "Gender",
        "Medical Condition",
        "Admission Type"
    ]
]

# Target variable
y = df["Length of Stay"]

# Display features and target
print("\nInput Features:")
print(X.head())

print("\nTarget Variable:")
print(y.head())

print("\nFeature Data Types:")
print(X.dtypes)

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split 

# Identify categorical columns
categorical_features = [
    "Gender",
    "Medical Condition",
    "Admission Type"
]

# Create preprocessing pipeline
preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features
        )
    ],
    remainder="passthrough"
)

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

print("\nTraining Records:", X_train.shape[0])
print("Testing Records:", X_test.shape[0])

# Create Random Forest Model Pipeline

model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("regressor", RandomForestRegressor(
            n_estimators=100,
            random_state=42,
            max_depth=10
        ))
    ]
)
# Train the model

print("\nModel Training Started...")

model.fit(X_train, y_train)

print("Model Training Completed Successfully!")

# Predict test data

y_pred = model.predict(X_test)

print("\nActual Values:")
print(y_test.head(10).tolist())

print("\nPredicted Values:")
print(y_pred[:10])
# Model Evaluation

mae = mean_absolute_error(y_test, y_pred)

mse = mean_squared_error(y_test, y_pred)

rmse = np.sqrt(mse)

r2 = r2_score(y_test, y_pred)

print("\n----- MODEL EVALUATION -----")

print("MAE:", round(mae, 2))

print("RMSE:", round(rmse, 2))

print("R2 Score:", round(r2, 4))

# Display results
print("Dataset Shape:", df.shape)

print("\nLength of Stay Details:")
print(df[[
    "Date of Admission",
    "Discharge Date",
    "Length of Stay"
]].head(10))

print("\nMissing Values:")
print(df.isnull().sum())

print("\nLength of Stay Statistics:")
print(df["Length of Stay"].describe())

# Save trained model

import os

os.makedirs("models", exist_ok=True)

joblib.dump(
    model,
    "models/los_prediction_model.pkl"
)

print("\nModel saved successfully!")