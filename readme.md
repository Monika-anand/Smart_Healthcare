# Smart Healthcare Intelligence

Healthcare analytics project built with FastAPI, Streamlit, SQLite and scikit-learn.

## Features

- Dashboard: total patients and average length of stay
- Patient analytics: charts by condition, admission type and gender
- Length of stay prediction
- Low-stock medicine list
- Healthcare education chatbot using Gemini and local PDFs

## Setup (Windows PowerShell)

```
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create a `.env` file in the project folder:

```
GEMINI_API_KEY=your_key_here
```

Put health PDFs in `data/pdfs/`.

## Run

Backend:

```
python -m uvicorn main:app --reload --port 8010 --app-dir Backend
```

Frontend, in a second terminal:

```
python -m streamlit run frontend/app.py
```

Open http://localhost:8501. API documentation is at http://127.0.0.1:8010/docs.

## Limitations

- This is a learning project. Do not use it for medical decisions.
- The length of stay model is barely better than guessing the average.
- The medicine inventory and patient feedback data are randomly generated.
- Chatbot questions are sent to Google. Do not enter real patient details.