import os
import logging
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from services.predictor import predict
from services.validator import is_urdu
from services.url_extractor import extract_text_from_url
from services.llm_service import explain_bias, rewrite_unbiased

app = FastAPI(title="Urdu Bias Detection API")
logger = logging.getLogger(__name__)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",") if origin.strip()],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_INPUT_LENGTH = 15000  # Max characters to prevent SHAP from hanging

class RequestData(BaseModel):
    text: Optional[str] = Field(default=None, max_length=15000)
    url: Optional[str] = Field(default=None, max_length=2048)

@app.get("/")
async def root():
    return {"message": "Urdu Bias Detection API is running"}

@app.post("/predict")
def classify(data: RequestData):
    input_text = ""
    
    if data.url:
        logger.info("Extracting article text")
        input_text = extract_text_from_url(data.url)
        if not input_text:
            raise HTTPException(status_code=400, detail="Could not extract text from the provided URL")
    elif data.text:
        input_text = data.text
    else:
        raise HTTPException(status_code=400, detail="No input provided. Please provide 'text' or 'url'.")

    # Validate input length
    if len(input_text) > MAX_INPUT_LENGTH:
        raise HTTPException(
            status_code=400, 
            detail=f"Input text too long ({len(input_text)} chars). Maximum allowed is {MAX_INPUT_LENGTH} characters."
        )

    # Validate if it's Urdu
    if not is_urdu(input_text):
        raise HTTPException(status_code=400, detail="The input text does not appear to be in Urdu.")

    try:
        pred, prob, sentence_scores, semantic_signal = predict(input_text)
        return {
            "prediction": pred,
            "confidence": round(prob, 4),
            "sentence_scores": sentence_scores,
            "semantic_signal": semantic_signal,
            "text_preview": input_text[:200] + "..." if len(input_text) > 200 else input_text
        }
    except Exception as e:
        logger.exception("Prediction failed")
        raise HTTPException(status_code=500, detail="An error occurred during prediction.")

class LLMRequest(BaseModel):
    sentence: str = Field(..., max_length=2000)

class LLMExplainRequest(BaseModel):
    data: dict

@app.post("/explain")
def explain(req: LLMExplainRequest):
    print(f"\n[API] Received /explain request for grounded analysis")
    try:
        explanation = explain_bias(req.data)
        return {"explanation": explanation}
    except Exception as e:
        logger.exception("Explanation failed")
        raise HTTPException(status_code=500, detail="The requested operation failed.")

@app.post("/rewrite")
def rewrite(data: LLMRequest):
    print(f"\n[API] Received /rewrite request for sentence")
    try:
        rewritten = rewrite_unbiased(data.sentence)
        return {"rewritten": rewritten}
    except Exception as e:
        logger.exception("Rewrite failed")
        raise HTTPException(status_code=500, detail="The requested operation failed.")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
