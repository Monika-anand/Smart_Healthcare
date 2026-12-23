import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Smart Healthcare AI",
    page_icon="🏥",
    layout="wide"
)

st.title("🏥 Smart Healthcare Intelligence")

st.write(
    "AI-powered Healthcare Analytics Platform"
)

st.sidebar.title("Navigation")

page = st.sidebar.selectbox(
    "Select Module",
    [
        "Home",
        "Patient Analytics",
        "ML Prediction",
        "Medicine Inventory",
        "Healthcare Chatbot",
        "Patient Feedback"
    ]
)

if page == "Home":

    st.header("Healthcare Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Admissions", "10,000")
    col2.metric("Average LOS", "5.2 Days")
    col3.metric("AI Modules", "4")

    st.info(
        "Welcome to Smart Healthcare Intelligence"
    )

elif page == "Patient Analytics":

    st.header("Patient Analytics")

    st.write(
        "Display hospital patient analytics here."
    )

elif page == "ML Prediction":

    st.header("Length of Stay Prediction")

    age = st.number_input(
        "Patient Age", min_value=0, max_value=120
    )

    gender = st.selectbox(
        "Gender", ["Male", "Female"]
    )

    condition = st.selectbox(
        "Medical Condition",
        ["Diabetes", "Cancer", "Obesity",
         "Asthma", "Hypertension", "Arthritis"]
    )

    admission = st.selectbox(
        "Admission Type",
        ["Emergency", "Elective", "Urgent"]
    )

    if st.button("Predict"):

        st.write(
            "Connect the trained ML model here."
        )

elif page == "Medicine Inventory":

    st.header("Medicine Inventory")

    st.write(
        "Display stock monitoring and demand forecasts."
    )

elif page == "Healthcare Chatbot":

    st.header("Healthcare AI Assistant")

    uploaded_file = st.file_uploader(
        "Upload healthcare PDF",
        type=["pdf"]
    )

    question = st.chat_input(
        "Ask a healthcare education question..."
    )

    if uploaded_file:
        st.success("PDF uploaded successfully.")

    if question:
        st.write("Connect your RAG chatbot here.")

elif page == "Patient Feedback":

    st.header("Patient Feedback Analytics")

    st.write(
        "Display patient feedback analysis."
    )