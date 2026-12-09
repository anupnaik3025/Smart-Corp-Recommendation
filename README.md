# Smart Crop Advisor (Smart Crop Recommendation System)

Smart Crop Advisor is a full-stack web application that recommends suitable crops based on soil nutrients and climate conditions using a Scikit-learn Random Forest Classifier, a Python Flask REST API backend, a MySQL database for user accounts and recommendation history, and a responsive HTML/CSS/JavaScript frontend with Chart.js visualizations and English/Kannada language support.

## Folder Structure

```text
smart-crop-advisor/
├── README.md
├── requirements.txt
├── pytest.ini
├── .env.example
├── .gitignore
├── data/
│   └── Crop_recommendation.csv
├── ml/
│   ├── __init__.py
│   ├── download_dataset.py
│   ├── train_model.py
│   ├── predict.py
│   └── artifacts/
│       ├── crop_model.joblib
│       ├── label_encoder.joblib
│       ├── feature_stats.json
│       └── metrics.json
├── database/
│   ├── __init__.py
│   ├── schema.sql
│   ├── db.py
│   └── init_db.py
├── backend/
│   ├── __init__.py
│   ├── app.py
│   ├── config.py
│   ├── auth_utils.py
│   ├── validators.py
│   ├── crop_knowledge.py
│   ├── pdf_generator.py
│   └── routes/
│       ├── __init__.py
│       ├── auth.py
│       ├── recommend.py
│       ├── crops.py
│       ├── weather.py
│       ├── reports.py
│       ├── admin.py
│       └── contact.py
├── frontend/
│   ├── index.html
│   ├── login.html
│   ├── dashboard.html
│   ├── recommend.html
│   ├── history.html
│   ├── admin.html
│   ├── about.html
│   ├── contact.html
│   ├── css/
│   │   └── styles.css
│   ├── translations/
│   │   ├── en.json
│   │   └── kn.json
│   └── js/
│       ├── config.js
│       ├── i18n.js
│       ├── api.js
│       ├── nav.js
│       ├── auth.js
│       ├── home.js
│       ├── dashboard.js
│       ├── recommend.js
│       ├── history.js
│       ├── admin.js
│       └── contact.js
└── tests/
    ├── __init__.py
    ├── test_ml.py
    ├── test_validation.py
    └── test_api.py
```

## Setup Instructions

### 1. Create Virtual Environment & Install Dependencies
```powershell
python -m venv venv
.\venv\Scripts\pip.exe install -r requirements.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env` and fill in your secrets, MySQL credentials, and optional OpenWeatherMap key:
```powershell
Copy-Item .env.example .env
```
If `WEATHER_API_KEY` is left empty or set to the placeholder, the `/api/weather` endpoint automatically uses the free Open-Meteo API so live forecasts work immediately; setting a valid OpenWeatherMap key in `.env` switches to OpenWeatherMap.

### 3. Download Dataset & Train the Random Forest Model
```powershell
.\venv\Scripts\python.exe ml\download_dataset.py
.\venv\Scripts\python.exe ml\train_model.py
```
Trained artifacts are saved under `ml/artifacts/` (`crop_model.joblib`, `label_encoder.joblib`, `metrics.json`, `feature_stats.json`).

### 4. MySQL Database Setup
Ensure MySQL 8.x is running on `DB_HOST:DB_PORT` (default `127.0.0.1:3306`), then initialize the schema and tables (`users`, `recommendations`, `contact_messages`):
```powershell
.\venv\Scripts\python.exe -m database.init_db
```
You can also inspect or run `database/schema.sql` directly using the MySQL CLI:
```sql
SOURCE database/schema.sql;
```
Set `SEED_ADMIN_EMAIL` and `SEED_ADMIN_PASSWORD` in `.env` before running `database.init_db` to seed an administrator account for `/admin.html`.

## Running the Application

### Start the Flask Backend (Port 5000)
```powershell
.\venv\Scripts\python.exe -m backend.app
```
Verify backend health at `http://127.0.0.1:5000/api/health`.

### Open the Frontend (Port 8000)
In a second terminal:
```powershell
.\venv\Scripts\python.exe -m http.server 8000 --bind 127.0.0.1 --directory frontend
```
Then open `http://127.0.0.1:8000/index.html` in your browser.

## Sample Test Inputs

| Target Crop | N (kg/ha) | P (kg/ha) | K (kg/ha) | Temperature (°C) | Humidity (%) | pH | Rainfall (mm) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Rice | 90 | 42 | 43 | 20.9 | 82.0 | 6.5 | 202.9 |
| Maize | 78 | 48 | 20 | 22.5 | 65.0 | 6.2 | 85.0 |
| Chickpea | 40 | 72 | 78 | 18.8 | 16.5 | 7.3 | 80.0 |
| Cotton | 120 | 46 | 20 | 24.0 | 80.0 | 6.9 | 80.0 |
| Coffee | 105 | 28 | 30 | 25.5 | 58.0 | 6.8 | 160.0 |
| Watermelon | 100 | 18 | 50 | 25.5 | 85.0 | 6.5 | 50.0 |

Note: The UI also displays an illustrative reference preview (`Rice`, Rainfall `180 mm`, Temperature `26°C`, pH `6.5`, N `70%`, P `55%`, K `80%`) explicitly marked **Illustrative values only**.

## Running Automated Tests
```powershell
.\venv\Scripts\python.exe -m pytest -v
```

## API Endpoints Overview
- `GET /api/health` — Backend, ML artifact, and MySQL connectivity check
- `POST /api/auth/register` — Register farmer account (`role=farmer`, hashed password)
- `POST /api/auth/login` — Authenticate and receive JWT token
- `GET /api/auth/me` — Current authenticated user profile
- `PATCH /api/auth/language` — Persist `en` or `kn` language preference
- `POST /api/predict` — Validate inputs, run Random Forest `predict_proba`, store MySQL history, return top 3 crops + advisory
- `GET /api/history` / `GET /api/history/<id>` / `DELETE /api/history/<id>` — Manage user prediction history
- `GET /api/crops` / `GET /api/crops/<crop>` — Crop descriptions, seasons, durations, soil suitability
- `GET /api/weather?city=<name>` — Live forecast using OpenWeatherMap (via `.env` key) or Open-Meteo fallback
- `POST /api/reports/pdf` / `GET /api/reports/pdf/<id>` — Downloadable ReportLab PDF report
- `GET /api/admin/stats` — Admin-only summary metrics and recent activity
- `POST /api/contact` — Save farmer inquiries to MySQL

## Important Disclaimer
All crop predictions are generated by a Machine Learning model trained on historical dataset patterns and are not guaranteed yields. Soil and nutrient observations provide general educational guidance only without fixed chemical dosages. Always confirm with a certified soil laboratory test and consult your local agriculture officer before making field decisions.
