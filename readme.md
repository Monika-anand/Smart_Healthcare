# Smart Healthcare Intelligence

Healthcare analytics and AI project built with FastAPI, Streamlit, SQLite and scikit-learn.

Live app: ADD_YOUR_STREAMLIT_LINK_HERE

## Features

- Dashboard: total patients, average stay, low-stock medicines, average feedback rating
- Patient analytics: charts by condition, gender and admission type, plus monthly admissions
- Length of stay prediction (demo model)
- Low-stock medicine list with search and category filter
- Patient feedback: sentiment and department ratings
- Healthcare education chatbot using Gemini and optional local PDFs

## Architecture

```
Streamlit (frontend)  ->  FastAPI (backend)  ->  SQLite database, ML model, Gemini
```

- `frontend/app.py`: Streamlit interface
- `Backend/main.py`: API endpoints
- `Backend/Chat_service.py` and `chatbot/pdf_processor.py`: chatbot
- `Scripts/`: dataset generation and database import
- `train_model.py`: trains the stay prediction model

## Run locally (Windows PowerShell)

```
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create a `.env` file in the project folder:

```
GEMINI_API_KEY=your_key_here
```

Optional: put health PDFs in `data/pdfs/`.

Start the backend:

```
python -m uvicorn main:app --reload --port 8010 --app-dir Backend
```

Start the frontend in a second terminal:

```
python -m streamlit run frontend/app.py
```

Open http://localhost:8501. API documentation is at http://127.0.0.1:8010/docs.

## Deployment

- Backend: Render web service. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT --app-dir Backend`. Environment variables: `GEMINI_API_KEY` and `PYTHON_VERSION`.
- Frontend: Streamlit Community Cloud with the main file `frontend/app.py`. Secret: `API_URL` set to the Render backend address.

## Limitations

- This is a learning project. Do not use it for medical decisions.
- The length of stay model is only slightly better than guessing the average.
- The medicine inventory and patient feedback data are randomly generated.
- The app has no login. Chatbot questions are sent to Google, so do not enter real patient details.
- On the free Render plan the backend sleeps when idle, so the first request can be slow.