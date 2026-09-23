from pydantic import BaseModel, Field


class QuerySource(BaseModel):
    detail: str = "OS"
    source_id: int


class QueryRequest(BaseModel):
    query: str = Field(min_length=1)


class QueryResponse(BaseModel):
    answer: str
    sources: list[QuerySource] | None = None
