"""AI Agent factory using OpenRouterLLM and LangChain."""
import logging
from os import getenv
from typing import Optional
from dotenv import load_dotenv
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

# In-memory store for conversation histories per user
_conversation_histories: dict[str, BaseChatMessageHistory] = {}
_agents: dict[str, AgentExecutor] = {}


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


async def chat_with_agent(user_id: str, user_message: str) -> ChatResponse:
    """
    Send a message to the agent and get a structured response.
    
    Args:
        user_id: Unique identifier for the user/session
        user_message: The user's input message
        
    Returns:
        ChatResponse: Structured response with icon_type and message
        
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
