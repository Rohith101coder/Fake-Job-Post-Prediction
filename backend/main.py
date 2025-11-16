from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import sqlite3
from datetime import datetime
from transformers import pipeline
import os

app = FastAPI(title="Fake Job Post Prediction API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the transformer model
print("Loading transformer model...")
try:
    # Using a sentiment analysis model that can be adapted for fake detection
    # You can replace this with a fine-tuned model for fake job detection
    classifier = pipeline(
        "text-classification",
        model="distilbert-base-uncased-finetuned-sst-2-english",
        device=-1  # Use CPU, change to 0 for GPU if available
    )
    print("Model loaded successfully!")
except Exception as e:
    print(f"Error loading model: {e}")
    classifier = None

# Database setup
DB_PATH = "job_predictions.db"

def init_db():
    """Initialize the SQLite database"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_description TEXT NOT NULL,
            prediction TEXT NOT NULL,
            confidence REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

# Initialize database on startup
init_db()

# Pydantic models
class JobDescription(BaseModel):
    description: str

class PredictionResponse(BaseModel):
    prediction: str
    confidence: float
    id: Optional[int] = None

class PredictionHistory(BaseModel):
    id: int
    job_description: str
    prediction: str
    confidence: float
    created_at: str

@app.get("/")
def read_root():
    return {"message": "Fake Job Post Prediction API"}

@app.post("/predict", response_model=PredictionResponse)
async def predict_job_post(job: JobDescription):
    if not classifier:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    description = job.description.strip()
    if not description:
        raise HTTPException(status_code=400, detail="Job description cannot be empty")
    
    description_lower = description.lower()
    
    # --- Fake job detection model ---
    try:
        model_result = classifier(description[:512])[0]  # Returns POSITIVE or NEGATIVE
        model_label = model_result["label"]
        model_confidence = model_result["score"]
        
        # Map sentiment to fake/real: NEGATIVE sentiment -> FAKE, POSITIVE -> REAL
        # For fake detection: if NEGATIVE, use confidence as fake score; if POSITIVE, use (1 - confidence)
        model_fake_score = model_confidence if model_label == "NEGATIVE" else (1 - model_confidence)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Model error: {str(e)}")
    
    # --- Rule-based detection ---
    suspicious_keywords = [
        'work from home', 'wfh', 'earn money', 'quick money', 'easy money',
        'no experience needed', 'guaranteed income', 'make money fast',
        'work from anywhere', 'get rich', 'financial freedom', 'pyramid',
        'mlm', 'multi level', 'commission only', 'unlimited earning'
    ]
    
    suspicious_count = sum(1 for k in suspicious_keywords if k in description_lower)
    
    has_company_info = any(word in description_lower for word in ['company', 'organization', 'firm', 'corporation', 'inc', 'ltd'])
    has_location = any(word in description_lower for word in ['location', 'city', 'address', 'office', 'hybrid', 'remote', 'onsite'])
    has_responsibilities = any(word in description_lower for word in ['responsibilities', 'duties', 'role', 'will', 'must', 'should'])
    
    word_count = len(description.split())
    is_too_short = word_count < 20
    
    # Scoring
    rule_score = 0.0
    rule_score += min(0.5, suspicious_count * 0.2)
    if not has_company_info:
        rule_score += 0.15
    if not has_location:
        rule_score += 0.15
    if not has_responsibilities:
        rule_score += 0.15
    if is_too_short:
        rule_score += 0.2
    
    rule_score = min(1, rule_score)
    
    # Combine model + rules
    combined_fake_score = (model_fake_score * 0.6) + (rule_score * 0.4)
    combined_fake_score = min(1.0, combined_fake_score)
    
    # Final decision
    is_fake = combined_fake_score >= 0.45
    prediction = "FAKE" if is_fake else "REAL"
    confidence = round(combined_fake_score, 4)
    
    # Save to DB
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO predictions (job_description, prediction, confidence)
        VALUES (?, ?, ?)
    """, (job.description, prediction, confidence))
    prediction_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return PredictionResponse(prediction=prediction, confidence=confidence, id=prediction_id)

@app.get("/history", response_model=List[PredictionHistory])
async def get_prediction_history(limit: int = 10):
    """
    Get prediction history
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, job_description, prediction, confidence, created_at
            FROM predictions
            ORDER BY created_at DESC
            LIMIT ?
        """, (limit,))
        rows = cursor.fetchall()
        conn.close()
        
        history = [
            PredictionHistory(
                id=row[0],
                job_description=row[1],
                prediction=row[2],
                confidence=row[3],
                created_at=row[4]
            )
            for row in rows
        ]
        return history
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "model_loaded": classifier is not None
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

