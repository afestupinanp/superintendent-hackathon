"""Template tools for the LangChain agent."""
from langchain_core.tools import tool
import logging

logger = logging.getLogger(__name__)


@tool
def web_search(query: str) -> str:
    """
    Search the web for information. (Template tool - not yet connected to real search API)
    
    Args:
        query: The search query string
        
    Returns:
        Search results as a formatted string
    """
    # TODO: Wire this to a real search API (e.g., Google Search, SerpAPI, etc.)
    logger.info(f"web_search called with query: {query}")
    return f"Search results for '{query}': [Placeholder - real search API not yet implemented]"


@tool
def echo(text: str) -> str:
    """
    Echo back the provided text. (Proof-of-concept tool for testing)
    
    Args:
        text: The text to echo
        
    Returns:
        The echoed text
    """
    logger.info(f"echo called with text: {text}")
    return f"Echo: {text}"


# Export tools as a list for agent initialization
TOOLS = [web_search, echo]
