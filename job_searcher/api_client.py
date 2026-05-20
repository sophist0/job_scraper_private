import requests
import logging
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception

logger = logging.getLogger(__name__)

def is_retryable_exception(exception: Exception) -> bool:
    """Only retry on network timeouts, connection drops, 429 rate limit, or 5xx server issues."""
    if isinstance(exception, requests.exceptions.HTTPError):
        status_code = exception.response.status_code if exception.response is not None else None
        return status_code == 429 or (status_code is not None and 500 <= status_code < 600)
    return isinstance(exception, (
        requests.exceptions.ConnectionError,
        requests.exceptions.Timeout,
        requests.exceptions.ChunkedEncodingError
    ))

class SerperApiClient:
    """Client for interacting with the JSearch API (supporting both RapidAPI and direct OpenWeb Ninja)."""

    def __init__(self, api_key: str):
        if not api_key:
            raise ValueError("API key must be provided.")
        self.api_key = api_key
        self.session = requests.Session()

        # Check if this is a direct OpenWeb Ninja key (starts with "ak_")
        if self.api_key.startswith("ak_"):
            self.base_url = "https://api.openwebninja.com/jsearch/search"
            self.session.headers.update({
                "x-api-key": self.api_key
            })
            logger.info("Detected direct OpenWeb Ninja JSearch API key (ak_ prefix). Using direct OpenWeb Ninja endpoint.")
        else:
            self.base_url = "https://jsearch.p.rapidapi.com/search"
            self.session.headers.update({
                "X-RapidAPI-Key": self.api_key,
                "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
            })
            logger.info("Using RapidAPI JSearch endpoint.")

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=4, max=10),
        retry=retry_if_exception(is_retryable_exception),
        reraise=True
    )
    def fetch_jobs(self, query: str, location: str = None, page: int = 1):
        """
        Fetches job search results from JSearch API.

        Args:
            query: The search query (e.g., 'Software Engineer').
            location: The location for the search.
            page: The page number for pagination.

        Returns:
            dict: The JSON response from the API.
        """
        query_string = f"{query} jobs"
        if location:
            query_string += f" in {location}"

        params = {
            "query": query_string,
            "page": page,
            "num_pages": 20,
            "radius": 80
        }

        logger.info(f"Fetching JSearch results for '{query_string}' (Page {page})...")

        try:
            response = self.session.get(self.base_url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 429:
                logger.warning("Rate limit hit (429). Retrying...")
            raise
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed: {e}")
            raise
