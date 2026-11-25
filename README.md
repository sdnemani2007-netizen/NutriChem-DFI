# NutriChem — Explainable Drug-Food Interaction Intelligence Platform

NutriChem is an academic machine learning project designed to explore and predict potential drug-food interactions using molecular descriptors, explainable AI, cheminformatics and multimodal artificial intelligence.

The platform integrates LightGBM, RDKit, TreeSHAP, FastAPI and Google Gemini into a unified interactive application.

## Key Features

- **Machine Learning Prediction:** Three-category drug-food interaction classification using a trained LightGBM model and 18 molecular descriptors.
- **Dynamic Risk Visualization:** Interactive risk scores and category-based visualizations representing model outputs.
- **Explainable AI:** Class-specific LightGBM TreeSHAP contributions with mathematical additivity verification and molecular descriptor importance visualization.
- **Molecular Visualization:** Dynamic 2D molecular structures and Gasteiger partial charge visualization using RDKit.
- **Multimodal OCR:** Medication packaging recognition using Google Gemini Vision, with user confirmation and service-unavailability handling.
- **Conversational AI Assistant:** Context-aware chatbot with conversational memory and fallback handling.
- **Dietary Alternative Exploration:** Rule-based exploration of potential dietary alternatives for educational purposes.
- **Drug-Food Explorer:** Interactive search and visualization of potential interactions.
- **History and Analytics:** User profiles, prediction history and interaction analytics.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | FastAPI, Uvicorn |
| Machine Learning | LightGBM, Scikit-learn |
| Explainable AI | Native LightGBM TreeSHAP |
| Cheminformatics | RDKit |
| Generative AI | Google Gemini |
| Database | SQLite, SQLAlchemy |
| Authentication | JWT, bcrypt |
| Testing | Pytest |
| Version Control | Git, GitHub |

## Project Structure

```text
nutrichem-dfi/
├── app/
│   ├── database/
│   ├── routes/
│   ├── services/
│   ├── utils/
│   └── main.py
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── script.js
├── models/
│   └── final_lgbm_dfi_model_fixed.pkl
├── tests/
├── .env.example
├── .gitignore
├── Procfile
├── requirements.txt
├── requirements-dev.txt
├── requirements-lock.txt
└── README.md
```

## Local Installation

### 1. Prerequisites

- Python 3.14.7 (locally tested version)
- Git
- Google Gemini API key for live chatbot and OCR functionality

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

The requirements-lock.txt file records the tested local dependency versions. Compatibility on other operating systems must be verified separately.

### 4. Configure Environment Variables

Copy .env.example to .env.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux/macOS:

```bash
cp .env.example .env
```

Generate a secure secret key:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Configure the following variables privately in .env:

```ini
GEMINI_API_KEY=your_gemini_api_key
SECRET_KEY=your_secure_random_secret_key
DATABASE_URL=sqlite:///./dfi_project.db
```

Never commit actual credentials or local database files to GitHub.

### 5. Start the Application

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 in your browser.

## API Documentation

- Application: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- Health Check: http://127.0.0.1:8000/health

## Testing and Verification

Install development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run the offline regression suite with live chatbot calls disabled:

```bash
python -c "import pytest; from app.services.chatbot_service import chatbot_service; chatbot_service.client = None; raise SystemExit(pytest.main(['tests', '-v', '--tb=short']))"
```

Latest recorded verification results:

| Verification | Result |
|---|---|
| Offline automated tests passed | 81 |
| Live OCR tests skipped | 10 |
| Failed offline tests | 0 |
| Manual frontend checks passed | 17/17 |
| TreeSHAP additivity verification | Passed |
| Local dependency compatibility | Passed |

Live Gemini functionality depends on valid credentials, service availability and API quotas. Offline test results do not establish clinical accuracy or production security.

## Deployment Configuration

The repository includes a Procfile with the following startup configuration:

```bash
web: uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
```

For a controlled academic demonstration environment:

- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Configure private environment variables through the hosting provider.
- Configure persistent storage if SQLite data must survive restarts.
- Verify Python and dependency compatibility on the hosting environment.

Public production deployment is not currently validated.

## Data and Model

The application uses a pre-trained LightGBM classification model based on 18 molecular descriptors. The project methodology draws inspiration from DrugBank, FooDB and research on explainable drug-food interaction prediction.

Raw training datasets are excluded from the deployment repository. Dataset provenance, label generation, redistribution permissions and independent clinical validation require further documentation and verification.

## Known Limitations

- Model predictions are not independently clinically validated.
- Authentication and user-level authorization require further security hardening.
- Gemini-dependent features are subject to external API availability and quotas.
- SQLite requires persistent storage for durable cloud-hosted data.
- Cloud deployment and Linux compatibility require additional verification.
- Use fictional profiles and demonstration data only.

## Research Reference

Development and Validation of an Explainable Machine Learning-Based Prediction Model for Drug-Food Interactions from Chemical Structures.

## Disclaimer

NutriChem is an educational and academic research prototype. It is not a medical device, diagnostic system or substitute for professional medical advice. Its predictions and generated explanations must not be used to make medication, dosage or dietary treatment decisions.

