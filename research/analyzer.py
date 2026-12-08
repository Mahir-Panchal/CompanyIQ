
import os
from urllib.parse import urlparse

from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError

from research.schemas import CompanyResearch, Source
from research.prompts import build_research_prompt
from research.validator import validate_evidence

load_dotenv()


REPUTABLE_DOMAINS = {
    "reuters.com",
    "bloomberg.com",
    "bbc.com",
    "bbc.co.uk",
    "economictimes.indiatimes.com",
    "timesofindia.indiatimes.com",
    "ndtv.com",
    "thehindu.com",
    "livemint.com",
    "business-standard.com",
    "moneycontrol.com",
}


OFFICIAL_DOMAINS = {
    "tatamotors.com",
    "cv.tatamotors.com",
    "tatamotors.co.id",
    "tatamotorsdesigntech.com",
    "sec.gov",
    "mca.gov.in",
    "bseindia.com",
    "nseindia.com",
}

def classify_source(source):
    domain = urlparse(source["url"]).netloc.lower()
    domain = domain.removeprefix("www.")

    if any(
        domain == official or domain.endswith("." + official)
        for official in OFFICIAL_DOMAINS
    ):
        return "official"

    if any(
        domain == trusted or domain.endswith("." + trusted)
        for trusted in REPUTABLE_DOMAINS
    ):
        return "reputable"

    return "third_party"


def get_gemini_client():
    """Initialize Gemini API client."""

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing.")

    return genai.Client(api_key=api_key)



def prepare_sources(search_results):
    """
    Assign unique IDs and organize research sources.
    """

    prepared_sources = []

    for index, result in enumerate(search_results, start=1):

        url = result.get("url", "")

        publisher = result.get("domain") or (
            urlparse(url).netloc.lower().removeprefix("www.")
        )

        prepared_sources.append({
            "source_id": f"S{index}",
            "title": result.get("title", "Untitled"),
            "url": url,
            "category": result.get("category", "general"),
            "publisher": publisher or "Unknown",
            "content": result.get("content", ""),
            "published_date": result.get("published_date"),
            "score": result.get("score", 0)
        })

    return prepared_sources


def validate_source_references(report):
    """
    Check that all cited source IDs exist in the report.
    """

    valid_ids = {
        source.source_id
        for source in report.sources
    }

    invalid_references = []

    def check_fact(fact, location):
        for source_id in fact.source_ids:
            if source_id not in valid_ids:
                invalid_references.append(
                    f"{location}: {source_id}"
                )

    overview = report.overview

    for field_name in [
        "description",
        "industry",
        "founded",
        "headquarters",
        "employee_count",
        "locations",
        "website"
    ]:
        check_fact(
            getattr(overview, field_name),
            f"overview.{field_name}"
        )

    for index, person in enumerate(report.decision_makers):
        for source_id in person.source_ids:
            if source_id not in valid_ids:
                invalid_references.append(
                    f"decision_makers[{index}]: {source_id}"
                )

    for index, news in enumerate(report.recent_news):
        for source_id in news.source_ids:
            if source_id not in valid_ids:
                invalid_references.append(
                    f"recent_news[{index}]: {source_id}"
                )

    for index, point in enumerate(report.talking_points):
        for source_id in point.source_ids:
            if source_id not in valid_ids:
                invalid_references.append(
                    f"talking_points[{index}]: {source_id}"
                )

    return invalid_references


def analyze_company(company_name, search_results):
    """
    Generate a structured company research report using Gemini.
    """

    if not search_results:
        raise ValueError("No research sources were provided.")

    client = get_gemini_client()

    model = os.getenv(
        "GEMINI_MODEL",
        "gemini-2.5-flash"
    )

    prepared_sources = prepare_sources(search_results)

    prompt = build_research_prompt(
        company_name,
        prepared_sources
    )

    print(f"\nAnalyzing {company_name} using {model}...")

    try:
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.2,
                response_mime_type="application/json",
                response_schema=CompanyResearch
            )
        )

    except APIError as error:
        raise RuntimeError(
            f"Gemini API request failed: {error}"
        ) from error

    if response.parsed is not None:
        report = CompanyResearch.model_validate(response.parsed)

    elif response.text:
        report = CompanyResearch.model_validate_json(response.text)

    else:
        raise ValueError("Gemini returned an empty response.")

    
    # Build a trusted source registry using original Tavily results.

    valid_sources = {
        source["source_id"]: source
        for source in prepared_sources
    }

    # Keep only sources referenced by Gemini.
    # Construct proper Pydantic Source objects.

    report.sources = [
        Source(
            source_id=source["source_id"],
            title=source["title"],
            url=source["url"],
            category=source["category"],
            publisher=source["publisher"],
            reliability=classify_source(source)
        )
        for source in prepared_sources
    ]

    # Validate all source references.

    invalid_references = validate_source_references(report)

    if invalid_references:
        raise ValueError(
            "Invalid source references detected: "
            + ", ".join(invalid_references)
        )

    if len(report.talking_points) != 3:
        raise ValueError(
            "Gemini must generate exactly three talking points."
        )

    # Run evidence quality checks
    warnings = validate_evidence(report)

    if warnings:
        print("\n[WARNING] Evidence quality checks:")
        for warning in warnings:
            print(f"- {warning}")
    else:
        print("[SUCCESS] Evidence quality checks passed.")

    print("[SUCCESS] Gemini analysis completed.")

    return report

