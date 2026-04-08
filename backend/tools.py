"""Template tools for the LangChain agent."""
from langchain_core.tools import tool
from langchain_community.tools.tavily_search import TavilySearch
import logging
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# Initialize Tavily Search
tavily_search = TavilySearch(
    max_results=3,
    api_key=os.getenv("TAVILY_API_KEY")
)


@tool
def web_search(query: str) -> str:
    """
    Search the web for information using Tavily Search API.
    
    Args:
        query: The search query string
        
    Returns:
        Search results as a formatted string
    """
    logger.info(f"web_search called with query: {query}")
    try:
        results = tavily_search.run(query)
        logger.info(f"web_search results: {results}")
        return results
    except Exception as e:
        logger.error(f"Error during web search: {e}")
        return f"Error searching the web: {str(e)}"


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
