"""AI Agent factory using OpenRouterLLM and LangChain."""
import asyncio
import logging
import os
import shutil
import uuid
from os import getenv
from time import sleep
from typing import Optional
from dotenv import load_dotenv
import httpx
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_classic.memory import ConversationBufferMemory
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_ollama import ChatOllama

from .llm import OpenRouterLLM
from .tools import TOOLS
from .models import ChatResponse, parse_response
from .constants import SYSTEM_PROMPT

load_dotenv()  # Load environment variables from .env file

logger = logging.getLogger(__name__)

# Setup for generated audio files
AUDIO_OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "generated_audio")
if not os.path.exists(AUDIO_OUTPUT_DIR):
    os.makedirs(AUDIO_OUTPUT_DIR, exist_ok=True)

# In-memory store for conversation histories per user
_conversation_histories: dict[str, BaseChatMessageHistory] = {}
_agents: dict[str, AgentExecutor] = {}
_user_languages: dict[str, str] = {}  # Track detected language per user


def generate_voice(text: str, sample_audio_path: str = None, language_code: str = "en") -> Optional[str]:
    """
    Generate voice from text using Chatterbox TTS API.
    
    Args:
        text: The text to convert to speech
        sample_audio_path: Path to the reference audio file for voice cloning. If None, uses predefined voice.
        language_code: ISO 639-1 language code (e.g., 'en', 'es', 'fr'). Defaults to 'en'.
        
    Returns:
        The relative URL path to the generated audio file, or None if generation fails
    """
    try:
        logger.info(f"Generating voice for text: {text}")
        logger.info(f"Language code: {language_code}")
        
        # Determine voice mode and prepare request data
        if sample_audio_path is None:
            # Use predefined voice
            request_data = {
                "text": text,
                "voice_mode": "predefined",
                "predefined_voice_id": "sample.wav",  # Using default predefined voice
                "output_format": "wav",
                "split_text": True,
                "chunk_size": 120,
                "language": language_code,
            }
            logger.info("Using predefined voice mode")
        else:
            # Use voice cloning mode
            logger.info(f"Using voice cloning with reference audio: {sample_audio_path}")
            reference_filename = os.path.basename(sample_audio_path)
            request_data = {
                "text": text,
                "voice_mode": "clone",
                "reference_audio_filename": reference_filename,
                "output_format": "wav",
                "split_text": True,
                "chunk_size": 120,
                "exaggeration": 0.7,
                "cfg_weight": 0,
                "language": language_code,
            }
        
        logger.info(f"Sending TTS request to 0.0.0.0:8004/tts with language code: {language_code}")
        
        # Make POST request to Chatterbox TTS API
        with httpx.Client(timeout=60.0) as client:
            response = client.post("http://0.0.0.0:8004/tts", json=request_data)
            response.raise_for_status()
        
        logger.info(f"Voice generated successfully from Chatterbox TTS")
        
        # Save the audio response to our output directory
        unique_filename = f"audio_{uuid.uuid4()}.wav"
        output_path = os.path.join(AUDIO_OUTPUT_DIR, unique_filename)
        
        # Write the audio content to file
        with open(output_path, 'wb') as f:
            f.write(response.content)
        
        # Return the URL path (relative to the FastAPI app)
        audio_url = f"/audio/{unique_filename}"
        logger.info(f"Audio saved to: {output_path}, URL: {audio_url}")
        return audio_url
        
    except Exception as e:
        logger.error(f"Error generating voice: {e}", exc_info=True)
        return None


def get_conversation_history(user_id: str) -> BaseChatMessageHistory:
    """Get or create a conversation history for a user."""
    if user_id not in _conversation_histories:
        _conversation_histories[user_id] = ChatMessageHistory()
    return _conversation_histories[user_id]


def initialize_llm() -> OpenRouterLLM:
    """Initialize the OpenRouterLLM with Qwen model."""
    # API_KEY = getenv("OPENROUTER_API_KEY")
    llm = ChatOllama(
        model="gemma4:e2b",
        temperature=0.5,
    )
    llm.with_structured_output(ChatResponse, method="json_mode")
    return llm


def create_agent(user_id: str) -> AgentExecutor:
    """
    Create or retrieve an agent for a specific user with conversation memory.
    
    Args:
        user_id: Unique identifier for the user/session
        
    Returns:
        AgentExecutor: A configured agent that maintains conversation history
    """
    if user_id not in _agents:
        llm = initialize_llm()
        
        # Create the prompt template with message history placeholder
        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", SYSTEM_PROMPT),
                MessagesPlaceholder(variable_name="chat_history"),
                ("human", "{input}"),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ]
        )

        # Create the agent with structured output LLM
        agent = create_tool_calling_agent(llm, TOOLS, prompt)
        
        # Create the executor with memory
        conversation_history = get_conversation_history(user_id)
        memory = ConversationBufferMemory(
            chat_memory=conversation_history,
            memory_key="chat_history",
            return_messages=True,
        )
        
        agent_executor = AgentExecutor(
            agent=agent,
            tools=TOOLS,
            memory=memory,
            verbose=True,  # Set to False in production
            handle_parsing_errors=True,
        )
        
        _agents[user_id] = agent_executor
        logger.info(f"Created new agent for user: {user_id}")
    
    return _agents[user_id]


async def chat_with_agent(user_id: str, user_message: str, should_generate_voice: bool = True) -> ChatResponse:
    """
    Send a message to the agent and get a structured response with generated voice.
    
    Args:
        user_id: Unique identifier for the user/session
        user_message: The user's input message
        
    Returns:
        ChatResponse: Structured response with icon_type, message, and optional audio_url
        
    Raises:
        Exception: If agent fails or response cannot be parsed
    """
    try:
        agent = create_agent(user_id)
        
        logger.info(f"Processing message from user {user_id}: {user_message}")
        
        # Invoke the agent with the user message
        # The structured output should return a ChatResponse object directly
        result = agent.invoke(
            {"input": user_message},
            # return_only_outputs=True
        )
        
        # Extract the output from the agent result
        agent_output = result.get("output", "")
        logger.info(f"Agent output: {agent_output}")
        
        # Parse and validate the response (handles both dict and ChatResponse objects)
        if isinstance(agent_output, ChatResponse):
            chat_response = agent_output
        else:
            # Fallback parsing if output is string
            chat_response = parse_response(str(agent_output))
        
        logger.info(f"Parsed response: {chat_response}")
        
        # Store the detected language code for this user
        if chat_response.language_code:
            _user_languages[user_id] = chat_response.language_code
            logger.info(f"Detected language for user {user_id}: {chat_response.language_code}")
        else:
            # Use stored language or default to English
            chat_response.language_code = _user_languages.get(user_id, "en")
        
        # Generate voice from the response message with the detected language
        if should_generate_voice:
            try:
                audio_url = await asyncio.to_thread(
                    generate_voice,
                    chat_response.message,
                    None,  # sample_audio_path
                    chat_response.language_code
                )
                if audio_url:
                    chat_response.audio_url = audio_url
                    logger.info(f"Added audio URL to response: {audio_url}")
            except Exception as voice_error:
                logger.warning(f"Failed to generate voice: {voice_error}")
                # Continue without audio, don't fail the entire request
        
        return chat_response
        
    except Exception as e:
        logger.error(f"Error during agent execution: {e}")
        # Return a safe fallback response
        return ChatResponse(
            icon_type="sad",
            message="I encountered an error processing your request. Please try again."
        )


def clear_conversation_history(user_id: str) -> None:
    """Clear the conversation history for a specific user."""
    if user_id in _conversation_histories:
        del _conversation_histories[user_id]
    if user_id in _agents:
        del _agents[user_id]
    logger.info(f"Cleared conversation history for user: {user_id}")


def list_active_sessions() -> list[str]:
    """Get list of all active user sessions."""
    return list(_agents.keys())
