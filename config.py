# config.py
import os
from dotenv import load_dotenv

# Load environment variables from .env file (for local development)
load_dotenv()

class Settings:
    def __init__(self):
        # For production (Render), these will come from environment variables
        # For local development, they'll come from .env file
        self.GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
        self.APP_HOST = os.getenv("APP_HOST", "0.0.0.0")
        self.APP_PORT = int(os.getenv("PORT", os.getenv("APP_PORT", "8000")))
        
        self._validate_settings()
    
    def _validate_settings(self):
        """Validate that required settings are present"""
        if not self.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is required")
        
        if len(self.GEMINI_API_KEY) < 10:
            raise ValueError("GEMINI_API_KEY appears to be invalid")
        
        print(f"🔧 Configuration loaded:")
        print(f"   Host: {self.APP_HOST}")
        print(f"   Port: {self.APP_PORT}")
        print(f"   API Key configured: {bool(self.GEMINI_API_KEY)}")

# Create global settings instance
settings = Settings()