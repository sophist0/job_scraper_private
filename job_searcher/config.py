import os
from dotenv import load_dotenv

class ConfigManager:
    """Handles loading configuration and secrets."""
    
    def __init__(self):
        load_dotenv() # Load from .env if present

    @property
    def api_key(self) -> str:
        """Retrieves the API key from environment."""
        key = os.getenv("JSEARCH_API_KEY") or os.getenv("RAPIDAPI_KEY") or os.getenv("SERPER_API_KEY")
        if not key:
            raise EnvironmentError(
                "API key not found. Please set JSEARCH_API_KEY, RAPIDAPI_KEY, or SERPER_API_KEY in your .env file."
            )
        return key
