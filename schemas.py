"""JSON contracts for the hand-offs between agents."""
from pydantic import BaseModel, Field


class Plan(BaseModel):
    goal: str = Field(description="The task restated as one clear goal")
    questions: list[str] = Field(min_length=1, max_length=5, description="Questions to research")


class Finding(BaseModel):
    question: str
    answer: str
    confidence: str = Field(description="high, medium or low")


class Research(BaseModel):
    findings: list[Finding] = Field(min_length=1)


class Report(BaseModel):
    title: str
    body: str = Field(description="The final report in Markdown")
