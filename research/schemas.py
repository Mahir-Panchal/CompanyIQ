
from typing import Literal
from pydantic import BaseModel, Field


class Source(BaseModel):
    """A source used to support research findings."""

    source_id: str
    title: str
    url: str
    category: str

    publisher: str = "Unknown"

    reliability: Literal[
        "official",
        "reputable",
        "third_party",
        "unverified"
    ] = "unverified"


class EvidenceFact(BaseModel):
    """A factual claim supported by one or more sources."""

    value: str = Field(
        description=(
            "Evidence-based information. Use 'Not publicly verified' "
            "when sufficient evidence is unavailable."
        )
    )

    source_ids: list[str] = Field(
        default_factory=list,
        description="Only sources that directly support this specific claim."
    )

    confidence: Literal[
        "high",
        "medium",
        "low",
        "unverified"
    ] = "unverified"


class CompanyOverview(BaseModel):
    """Basic information about the researched company."""

    description: EvidenceFact
    industry: EvidenceFact
    founded: EvidenceFact
    headquarters: EvidenceFact
    employee_count: EvidenceFact
    locations: EvidenceFact
    website: EvidenceFact


class DecisionMaker(BaseModel):
    """Publicly listed company leadership information."""

    name: str
    designation: str

    professional_profile: str = Field(
        default="Not publicly verified",
        description="Verified public professional profile URL."
    )

    public_contact: str = Field(
        default="Not publicly available",
        description=(
            "Only an explicitly published professional business contact. "
            "Never infer or construct an email address."
        )
    )

    source_ids: list[str] = Field(
        default_factory=list,
        description="Sources directly supporting the person's identity and designation."
    )


class NewsItem(BaseModel):
    """A recent news item concerning the company."""

    headline: str
    date: str = "Date not verified"
    summary: str
    url: str
    source_ids: list[str] = Field(default_factory=list)


class TalkingPoint(BaseModel):
    """Suggested topic for an introductory business meeting."""

    topic: str
    rationale: str
    suggested_question: str
    source_ids: list[str] = Field(default_factory=list)


class CompanyResearch(BaseModel):
    """Complete CompanyIQ research report."""

    company_name: str
    overview: CompanyOverview

    decision_makers: list[DecisionMaker] = Field(
        default_factory=list
    )

    recent_news: list[NewsItem] = Field(
        default_factory=list
    )

    talking_points: list[TalkingPoint] = Field(
        default_factory=list,
        description="Generate exactly three talking points."
    )

    sources: list[Source] = Field(
        default_factory=list
    )
