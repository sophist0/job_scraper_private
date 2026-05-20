from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict

class JobModel(BaseModel):
    """Represents a single job listing."""
    model_config = ConfigDict(populate_by_name=True)

    job_id: str = Field(..., alias="jobId")
    title: str
    company: str
    location: str
    description: str
    via: str
    posted_at: Optional[str] = Field(None, alias="postedAt")
    apply_link: Optional[str] = Field(None, alias="applyLink")
    thumbnail: Optional[str] = None


class SearchResponse(BaseModel):
    """Represents the full API response from Serper.dev."""
    jobs: List[JobModel] = []
    # Serper often includes 'searchParameters' and other metadata, 
    # but we primarily care about the 'jobs' list.
