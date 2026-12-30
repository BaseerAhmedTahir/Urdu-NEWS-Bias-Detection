# Urdu Bias Detection Web Application

Paste an Urdu news article to see the model’s bias estimate and the words that influenced it. A Next.js interface displays right-to-left text and calls a FastAPI backend.

## Features
- **Direct Text Input:** Paste Urdu text to analyze its bias.
- **URL-based Extraction:** Optional. Enable specific news sites in the backend configuration below.
- **Urdu Validation:** Ensures the input is in Urdu.
- **ML Pipeline:** Uses TF-IDF and LaBSE embeddings with a Logistic Regression classifier.

## Project Structure
- `backend/`: FastAPI server with the ML model and services.
- `frontend/`: Next.js web interface with RTL support.
- `backend/model/`: Saved classifier, scaler, TF-IDF vectorizer and SHAP background artifacts.

## Setup & Running

### Prerequisites
- Python 3.10+
- Node.js 22 LTS and npm

### Run the API

Start in the repository root. The saved classifier, vectorizer, scaler and SHAP background data are in `backend/model/`. Only load serialized files you trust. The training script and dataset are unavailable, so this checkout supports inference only.

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell users can activate with .\.venv\Scripts\Activate.ps1 instead
python -m pip install -r requirements.txt
cd backend
python app.py
```

The first launch may download LaBSE. Open [the API status page](http://localhost:8000/) once startup completes.

### Run the web app

In a second terminal, start from the repository root.

```bash
cd frontend
npm install
npm run dev
```

Open [the web app](http://localhost:3000/) and paste an Urdu article to try a prediction.

### Optional features

Set these variables in the backend environment before startup. Keep credentials out of Git.

| Variable | Purpose |
| --- | --- |
| `DEEPSEEK_API_KEY` | Enables LLM explanations and rewrites. The local classifier works without this key. |
| `ARTICLE_ALLOWED_HOSTS` | Comma-separated trusted hostnames for HTTPS imports. With no hosts set, paste text directly. Redirects are disabled. |
| `CORS_ORIGINS` | Comma-separated frontend origins. The defaults allow localhost and 127.0.0.1 on port 3000. |

For production, restrict outbound network access and apply rate limits before enabling article imports.

## Research limitations

Predictions and SHAP attributions are model estimates, not definitive judgments of editorial intent or factual accuracy. Document dataset provenance, held-out evaluation and reproducible training before consequential use.

## Regression tests

Run `python -m unittest discover -s backend/tests -v` from the repository root after installing `requests` and `beautifulsoup4`.
