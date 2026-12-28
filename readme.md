# Smart Healthcare Intelligence

Healthcare analytics and AI project built with FastAPI, Streamlit, SQLite and scikit-learn.

Live app: https://smarthealthcare-fmsdww349xcsqw98sqk6mh.streamlit.app/ (password protected)

## Features

- Dashboard with filters (medical condition, gender, admission type, admission year). The KPIs and charts update with the filters.
- KPIs: total patients, average stay, average age, emergency share, low-stock medicines, average feedback rating
- Patient analytics: age groups, gender, test results and conditions
- Length of stay prediction (demo model)
- Low-stock medicine list with search and category filter
- Patient feedback: sentiment and department ratings
- Healthcare education chatbot using Gemini and optional local PDFs
- Password login and a token-protected API

## Architecture

```
Streamlit (frontend)  ->  FastAPI (backend)  ->  SQLite database, ML model, Gemini
```

- `frontend/app.py`: Streamlit interface
- `Backend/main.py`: API endpoints (`/overview`, `/filters`, `/predict`, `/chat` and more)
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

You need two terminals, and both must stay open while you use the app.

Terminal 1, the backend:

```
python -m uvicorn main:app --reload --port 8010 --app-dir Backend
```

Terminal 2, the frontend:

```
python -m streamlit run frontend/app.py
```

Then open http://localhost:8501. The API documentation is at (http://127.0.0.1:8010/docs)

The links only work while the matching command is running. When running locally, do not set `API_TOKEN` or `APP_PASSWORD`. Without them there is no login and no token check.

## Deployment

- Backend: Render web service. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT --app-dir Backend`. Environment variables: `GEMINI_API_KEY`, `PYTHON_VERSION` and `API_TOKEN`.
- Frontend: Streamlit Community Cloud with the main file `frontend/app.py`. Secrets: `API_URL` (the Render address), `APP_PASSWORD` and `API_TOKEN` (the same value as on Render).

## Limitations

- This is a learning project. Do not use it for medical decisions.
- The length of stay model is only slightly better than guessing the average.
- The medicine inventory and patient feedback data are randomly generated.
- The login is a single shared password, which is not enough for a real hospital system.
- Chatbot questions are sent to Google, so do not enter real patient details.
- On the free Render plan the backend sleeps when idle, so the first request can be slow.
