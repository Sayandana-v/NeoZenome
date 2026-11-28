from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class GraphVersionResponse(BaseModel):
    id: UUID
    version_number: int
    description: str | None = None
    status: str
    created_at: datetime

class VersionListResponse(BaseModel):
    versions: list[GraphVersionResponse]
