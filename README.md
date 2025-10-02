# VoiceBot Backend API

A FastAPI backend service that powers the VoiceAI Assistant chatbot with Google Gemini AI integration.

## 🚀 Features

- **RESTful API** for voice and text conversations
- **Google Gemini AI** integration for intelligent responses
- **CORS enabled** for frontend integration
- **Professional error handling** and logging
- **Health monitoring** endpoints

## 📚 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/chat` | Text-based conversations |
| `POST` | `/api/voice-chat` | Voice transcript processing |
| `GET` | `/api/health` | Service status monitoring |
| `GET` | `/` | Root endpoint with service info |

## 🛠️ Tech Stack

- **FastAPI** - Modern Python web framework
- **Google Generative AI** - Gemini AI integration
- **Uvicorn** - ASGI server
- **Pydantic** - Data validation

## 📦 Installation

1. Clone the repository:
```bash
git clone https://github.com/SiddheshToraskar03/voicebot-backend.git
cd voicebot-backend
