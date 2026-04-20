from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator
import json
import logging

logger = logging.getLogger(__name__)


class ChatResponse(BaseModel):
    """Structured response from the AI assistant with emoji sentiment, message, optional audio, and language code."""
    icon_type: Literal["happy", "normal", "angry", "sad"] = Field(
        ..., description="String representation of your sentiment: 'happy', 'normal', 'angry', 'sad'"
    )
    message: str = Field(..., description="The assistant's response message")
    audio_url: Optional[str] = Field(None, description="Optional URL to the generated audio file")
    language_code: str = Field("en", description="ISO 639-1 language code (e.g., 'en', 'es', 'fr')")

    class Config:
        json_schema_extra = {
            "example": {
                "icon_type": "happy",
                "message": "That's great! I can help you with that.",
                "audio_url": "/audio/generated_audio_123.wav",
                "language_code": "en"
            }
        }


class ChatRequest(BaseModel):
    """User message request to the chat endpoint."""
    message: str = Field(..., min_length=1, description="User's message")
    user_id: Optional[str] = Field(None, description="Optional user session ID")
    generate_voice: bool = Field(True, description="Whether to generate voice response (default: True)")

    @field_validator("message")
    @classmethod
    def message_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Message cannot be empty or whitespace only")
        return v.strip()


def parse_response(response_text: str) -> ChatResponse:
    """
    Parse and validate the agent's response to ensure it matches the ChatResponse schema.
    
    Args:
        response_text: Raw text response from the LLM agent
        
    Returns:
        ChatResponse: Validated structured response
        
    Raises:
        ValueError: If the response cannot be parsed or validated
    """
    # Try to extract JSON from the response
    try:
        # First, try parsing as-is
        response_data = json.loads(response_text)
    except json.JSONDecodeError:
        # Try to find JSON object in the text
        import re
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            try:
                response_data = json.loads(json_match.group())
            except json.JSONDecodeError as e:
                logger.warning(f"Failed to parse JSON from response: {response_text}")
                # Fallback: return a default response
                return ChatResponse(
                    icon_type="normal",
                    message=response_text[:200] if response_text else "I couldn't process that properly."
                )
        else:
            logger.warning(f"No JSON found in response: {response_text}")
            # Fallback: return a default response
            return ChatResponse(
                icon_type="normal",
                message=response_text[:200] if response_text else "I couldn't process that properly."
            )

    # Validate the parsed data against ChatResponse schema
    try:
        return ChatResponse(**response_data)
    except Exception as e:
        logger.error(f"Failed to validate response data: {response_data}, Error: {e}")
        # Fallback: return a default response with the received message
        message = response_data.get("message", "I had trouble understanding that.")
        return ChatResponse(
            icon_type="normal",
            message=message[:200] if message else "I couldn't process that properly."
        )
