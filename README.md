# Urdu Bias Detection Web Application

This project is a full-stack application for detecting bias in Urdu news text and URLs.

## Features
- **Direct Text Input:** Paste Urdu text to analyze its bias.
- **URL-based Extraction:** Provide a URL to a news article to analyze its content.
- **Urdu Validation:** Ensures the input is in Urdu.
- **ML Pipeline:** Uses TF-IDF and LaBSE embeddings with a Logistic Regression classifier.

## Project Structure
- `backend/`: FastAPI server with the ML model and services.
- `frontend/`: Next.js web interface with RTL support.
- `backend/model/`: Saved classifier, scaler, TF-IDF vectorizer and SHAP background artifacts.

## Setup & Running

### Prerequisites
- Python 3.10+
- Node.js 18+

### Backend Setup
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Saved model artifacts are included. Training code and dataset are not present in this checkout; training is not reproducible from this repository alone. LaBSE may download on first startup. Only load trusted serialized artifacts.
3. Start the backend:
   ```bash
   cd backend
   python app.py
   ```
   The API will be available at `http://localhost:8000`.

### Frontend Setup
1. Install dependencies:
   ```bash
   cd frontend
   npm install
   ```
2. Start the development server:
   ```bash
   npm run dev
   ```
   The web app will be available at `http://localhost:3000`.

## Deployment configuration

Set `CORS_ORIGINS` to a comma-separated list of trusted frontend origins (defaults to localhost ports 3000). Set `ARTICLE_ALLOWED_HOSTS` to a comma-separated list of trusted news hostnames to enable HTTPS article extraction; it is disabled by default. Redirects are not followed. Configure network egress restrictions in production as additional protection against DNS rebinding and internal network access.

## Research limitations

Predictions and SHAP attributions are model estimates, not definitive judgments of editorial intent or factual accuracy. Document dataset provenance, held-out evaluation and reproducible training before consequential use.

## Regression tests

Run `python -m unittest discover -s backend/tests -v` from the repository root after installing `requests` and `beautifulsoup4`.
