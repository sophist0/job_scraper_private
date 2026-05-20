import logging
from typing import List
from .api_client import SerperApiClient
from .models import JobModel

logger = logging.getLogger(__name__)

class JobOrchestrator:
    """Orchestrates the job fetching and extraction process from JSearch."""

    def __init__(self, api_client: SerperApiClient):
        self.api_client = api_client

    def get_jobs(self, query: str, location: str = None, limit: int = 100) -> List[JobModel]:
        """
        Fetches up to 'limit' jobs across multiple pages using JSearch.

        Args:
            query: The search query.
            location: The location for the search.
            limit: Maximum number of jobs to retrieve.

        Returns:
            List[JobModel]: A list of validated JobModel objects.
        """
        all_jobs = []
        page = 1

        while len(all_jobs) < limit:
            raw_data = self.api_client.fetch_jobs(query, location, page)

            raw_jobs = raw_data.get("data", [])
            if not raw_jobs:
                logger.info("No more jobs found.")
                break

            page_jobs = []
            for item in raw_jobs:
                try:
                    # Construct clean location representation
                    city = item.get("job_city")
                    state = item.get("job_state")
                    if city and state:
                        loc_str = f"{city}, {state}"
                    else:
                        loc_str = city or state or item.get("job_country") or location or "Unknown"

                    # Map standard JSearch fields to Pydantic JobModel schema
                    job_data = {
                        "jobId": item.get("job_id") or f"pos_{item.get('position', 1)}",
                        "title": item.get("job_title", "Untitled Job"),
                        "company": item.get("employer_name", "Unknown Company"),
                        "location": loc_str,
                        "description": item.get("job_description"),
                        "via": item.get("job_publisher", "JSearch"),
                        "postedAt": item.get("job_posted_at_datetime_utc"),
                        "applyLink": item.get("job_apply_link"),
                        "thumbnail": item.get("employer_logo")
                    }
                    job = JobModel.model_validate(job_data)
                    page_jobs.append(job)
                except Exception as val_err:
                    logger.warning(f"Filtered out incomplete/malformed job listing: {val_err}")

            all_jobs.extend(page_jobs)
            logger.info(f"Retrieved {len(all_jobs)} jobs so far...")

            page += 1

        return all_jobs[:limit]
