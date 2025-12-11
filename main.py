from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import joblib
import uvicorn

app = FastAPI(title="Health Risk Assessment API",
              description="API for smoking and drinking risk assessment",
              version="1.0.0")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PredictionInput(BaseModel):
    serum_creatinine: float
    hemoglobin: float
    triglyceride: float
    tot_chole: float

# Load your pre-trained model
try:
    model = joblib.load("classification2_model.pkl")
    print("✓ Model loaded successfully")
except Exception as e:
    print(f"✗ Error loading model: {e}")
    model = None

@app.get("/")
def root():
    return {
        "status": "online",
        "service": "Health Risk Assessment API",
        "version": "1.0.0",
        "endpoints": {
            "GET /": "API information",
            "POST /predict": "Make prediction with biomarkers"
        }
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "model_loaded": model is not None}

@app.post("/predict")
def predict(input_data: PredictionInput):
    if model is None:
        return {"error": "Model not loaded", "prediction": None}
    
    try:
        # Prepare features
        features = [
            input_data.serum_creatinine,
            input_data.hemoglobin,
            input_data.triglyceride,
            input_data.tot_chole
        ]
        
        # Make prediction
        prediction = model.predict([features])[0]
        prediction = int(prediction)
        
        # Log prediction
        result = "high_risk" if prediction == 0 else "low_risk"
        print(f"Prediction: {result}")
        
        return {
            "prediction": prediction,
            "risk_level": result,
            "message": "risk detected" if prediction == 0 else "NO risk detected"
        }
        
    except Exception as e:
        print(f"Prediction error: {e}")
        return {"error": str(e), "prediction": None}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)