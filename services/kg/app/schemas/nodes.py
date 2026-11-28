from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

VALID_LABELS = {
    "Gene", "Protein", "Disease", "Drug", "Target", "Mutation",
    "Publication", "Patent", "ClinicalTrial", "Company", "Conference",
    "Biomarker"
}

class NodeCreate(BaseModel):
    label: str
    id: UUID | None = None
    name: str
    description: str | None = None
    source: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime | None = None
    updated_at: datetime | None = None

    @field_validator("label")
    @classmethod
    def validate_label(cls, v: str) -> str:
        if v not in VALID_LABELS:
            raise ValueError(f"Invalid node label: '{v}'. Must be one of: {sorted(VALID_LABELS)}")
        return v

class NodeUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    source: str | None = None
    metadata: dict[str, Any] | None = None
    updated_at: datetime | None = None

class NodeResponse(BaseModel):
    id: UUID
    label: str
    name: str
    description: str | None = None
    source: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime
    version: int | None = None

class NodeListResponse(BaseModel):
    nodes: list[NodeResponse]
    total: int
    page: int
    size: int
