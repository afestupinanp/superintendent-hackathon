import logging
import os
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .models import ChatRequest, ChatResponse
from .agent import chat_with_agent, list_active_sessions, clear_conversation_history, AUDIO_OUTPUT_DIR

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Verify OpenRouter API key is set
if not os.getenv("OPENROUTER_API_KEY"):
    logger.warning("OPENROUTER_API_KEY environment variable is not set. Chat functionality will fail.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events."""
    logger.info("FastAPI application starting up")
    yield
    logger.info("FastAPI application shutting down")


# Create FastAPI app with lifespan
app = FastAPI(
    title="AI Assistant API",
    description="AI-powered chatbot with structured output using OpenRouter",
    version="1.0.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount the audio directory to serve generated audio files
app.mount("/audio", StaticFiles(directory=AUDIO_OUTPUT_DIR), name="audio")


@app.get("/health")
def health_check():
    """Check if the API is running."""
    return {
        "status": "healthy",
        "service": "AI Assistant API",
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """
    Chat endpoint that processes user messages and returns structured responses.
    
    Args:
        request: ChatRequest containing message and optional user_id
        
    Returns:
        ChatResponse: Structured response with icon_type and message
        
    Raises:
        HTTPException: If processing fails
    """
    try:
        # Generate a default user_id if not provided
        user_id = request.user_id or "default_user"
        
        logger.info(f"Received chat request from user {user_id}")
        
        # Call the agent with the user's message
        response = await chat_with_agent(user_id, request.message, request.generate_voice)
        
        logger.info(f"Returning response: {response}")
        return response
        
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=f"Invalid request: {str(e)}")
    except Exception as e:
        logger.error(f"Error processing chat request: {e}")
        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing your message. Please try again."
        )


@app.get("/sessions")
def get_active_sessions():
    """Get list of active user sessions."""
    sessions = list_active_sessions()
    return {
        "active_sessions": sessions,
        "count": len(sessions),
    }


@app.delete("/sessions/{user_id}")
def clear_session(user_id: str):
    """Clear conversation history for a specific user."""
    try:
        clear_conversation_history(user_id)
        return {
            "message": f"Conversation history cleared for user {user_id}",
            "user_id": user_id,
        }
    except Exception as e:
        logger.error(f"Error clearing session: {e}")
        raise HTTPException(status_code=500, detail=f"Error clearing session: {str(e)}")
