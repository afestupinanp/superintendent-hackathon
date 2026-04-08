"""Custom LLM class for OpenRouter integration using ChatOpenAI."""
import logging
from langchain_openai import ChatOpenAI

logger = logging.getLogger(__name__)


class OpenRouterLLM(ChatOpenAI):
    """
    Custom ChatOpenAI implementation configured for OpenRouter API endpoint.
    
    Extends ChatOpenAI to provide:
    - OpenRouter endpoint configuration
    - Pre-configured model selection
    - Support for structured outputs via tool binding
    """
    
    def __init__(
        self,
        model: str = "qwen/qwen-vl-plus",
        temperature: float = 0.5,
        max_tokens: int = 1024,
        **kwargs
    ):
        """
        Initialize the OpenRouterLLM.
        
        Args:
            model: Model identifier (default: qwen/qwen-vl-plus)
            temperature: Model temperature (default: 0.5)
            max_tokens: Maximum tokens in response (default: 1024)
            **kwargs: Additional arguments to pass to ChatOpenAI
        """
        super().__init__(
            model=model,
            base_url="https://openrouter.ai/api/v1",
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs
        )
        logger.info(f"Initialized OpenRouterLLM with model: {model}")
