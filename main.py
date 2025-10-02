# main.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai
import uvicorn
import logging
from config import settings  # Import from config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="VoiceBot API",
    description="AI Voice Assistant powered by Gemini",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request models
class ChatRequest(BaseModel):
    message: str

class VoiceRequest(BaseModel):
    transcript: str

class HealthResponse(BaseModel):
    status: str
    service: str
    gemini_configured: bool
    error: str = None

# Configure Gemini using settings from config.py
def configure_gemini():
    """Configure Gemini with API key from config"""
    try:
        api_key = settings.GEMINI_API_KEY
        
        logger.info(f"Configuring Gemini API...")
        logger.info(f"API key configured: {bool(api_key)}")
        
        if not api_key:
            raise ValueError("GEMINI_API_KEY is not configured")
        
        if len(api_key) < 10:
            raise ValueError("GEMINI_API_KEY appears to be invalid")
        
        genai.configure(api_key=api_key)
        
        # Test the configuration
        model = genai.GenerativeModel('gemini-2.5-flash')
        test_response = model.generate_content("Say 'Hello'")
        
        logger.info("✅ Gemini API configured and tested successfully")
        return True
        
    except Exception as e:
        logger.error(f"❌ Gemini configuration failed: {e}")
        raise

def get_gemini_response(prompt: str) -> str:
    """ Get response from Gemini model
        You are a friendly and thoughtful assistant.
        Guide users through reflective, self-discovery style questions.
        Encourage them to think about studies, career, or personal growth.
        Be empathetic and clear.
    """
    try:
        configure_gemini()
        
        # Try available models
        model_names = ['gemini-2.5-flash', 'models/gemini-1.5-flash']
        
        for model_name in model_names:
            try:
                logger.info(f"Trying model: {model_name}")
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(prompt)
                
                if response.text:
                    logger.info(f"Success with model: {model_name}")
                    return response.text
                else:
                    continue
                    
            except Exception as e:
                logger.warning(f"Model {model_name} failed: {str(e)}")
                continue
        
        raise Exception("All models failed")
        
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Gemini API error: {error_msg}")
        
        if "API_KEY_INVALID" in error_msg:
            raise HTTPException(status_code=401, detail="Invalid API key")
        elif "quota" in error_msg.lower():
            raise HTTPException(status_code=429, detail="API quota exceeded")
        else:
            raise HTTPException(status_code=500, detail=f"AI service error: {error_msg}")

@app.post("/api/chat")
async def chat_with_gemini(request: ChatRequest):
    """Handle text chat requests"""
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
    try:
        response = get_gemini_response(request.message)
        return {
            "success": True,
            "response": response,
            "message": request.message
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/api/voice-chat")
async def voice_chat_with_gemini(request: VoiceRequest):
    """Handle voice chat requests"""
    if not request.transcript.strip():
        raise HTTPException(status_code=400, detail="Transcript cannot be empty")
    
    try:
        response = get_gemini_response(request.transcript)
        return {
            "success": True,
            "response": response,
            "transcript": request.transcript
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    try:
        configure_gemini()
        return HealthResponse(
            status="healthy",
            service="VoiceBot API",
            gemini_configured=True
        )
    except Exception as e:
        return HealthResponse(
            status="unhealthy",
            service="VoiceBot API",
            gemini_configured=False,
            error=str(e)
        )

@app.get("/")
async def root():
    return {
        "message": "VoiceBot API is running",
        "environment": "production",
        "api_key_configured": bool(settings.GEMINI_API_KEY),
        "docs": "/docs"
    }

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    logger.info("Starting VoiceBot API...")
    try:
        configure_gemini()
        logger.info("✅ Gemini API configured successfully")
    except Exception as e:
        logger.error(f"❌ Gemini API configuration failed: {e}")

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        log_level="info"
    )