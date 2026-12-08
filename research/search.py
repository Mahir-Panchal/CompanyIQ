
import os
from urllib.parse import urlparse, urlunparse, parse_qsl, urlencode
from datetime import datetime

from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()


def get_tavily_client():
    """Initialize Tavily API client."""

    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        raise ValueError("TAVILY_API_KEY is missing from .env")

    return TavilyClient(api_key=api_key)


def normalize_url(url):
    """
    Normalize URLs to prevent duplicate search results.

    Removes tracking parameters and fragments while
    preserving meaningful URL parameters.
    """

    if not url:
        return ""

    try:
        parsed = urlparse(url)

        ignored_parameters = {
            "utm_source",
            "utm_medium",
            "utm_campaign",
            "utm_term",
            "utm_content",
            "fbclid",
            "gclid"
        }

        query = [
            (key, value)
            for key, value in parse_qsl(parsed.query)
            if key.lower() not in ignored_parameters
        ]

        normalized = parsed._replace(
            scheme=parsed.scheme.lower(),
            netloc=parsed.netloc.lower(),
            path=parsed.path.rstrip("/"),
            query=urlencode(query),
            fragment=""
        )

        return urlunparse(normalized)

    except Exception:
        return url


def perform_search(client, query, category, topic="general"):
    """Search the web and return organized source information."""

    try:
        response = client.search(
            query=query,
            search_depth="advanced",
            topic=topic,
            max_results=5,
            include_answer=False
        )

        results = []

        for item in response.get("results", []):

            url = item.get("url", "")

            if not url:
                continue

            domain = urlparse(url).netloc.lower()
            domain = domain.removeprefix("www.")

            results.append({
                "category": category,
                "title": item.get("title", ""),
                "url": url,
                "normalized_url": normalize_url(url),
                "domain": domain,
                "content": item.get("content", ""),
                "score": item.get("score", 0),
                "published_date": item.get("published_date")
            })

        return results

    except Exception as error:
        print(f"[ERROR] {category}: {error}")
        return []


def search_company(company_name):
    """
    Conduct categorized company research.

    Categories:
    1. Company overview
    2. Leadership
    3. Company details
    4. Recent news
    5. Contact information
    """

    client = get_tavily_client()

    current_year = datetime.now().year

    queries = [
        {
            "query": (
                f"{company_name} official website about us "
                "products services business"
            ),
            "category": "overview",
            "topic": "general"
        },
        {
            "query": (
                f"{company_name} official leadership management "
                "team CEO founders directors"
            ),
            "category": "leadership",
            "topic": "general"
        },
        {
            "query": (
                f"{company_name} annual report employee count "
                "headquarters offices locations"
            ),
            "category": "company_details",
            "topic": "general"
        },
        {
            "query": (
                f"{company_name} latest news announcements "
                f"developments {current_year}"
            ),
            "category": "news",
            "topic": "news"
        },
        {
            "query": (
                f"{company_name} official contact page "
                "corporate email phone investor relations"
            ),
            "category": "contacts",
            "topic": "general"
        }
    ]

    all_results = []
    seen_urls = set()

    for search in queries:

        category = search["category"]

        print(
            f"[SEARCHING] {category.replace('_', ' ').title()}..."
        )

        results = perform_search(
            client=client,
            query=search["query"],
            category=category,
            topic=search["topic"]
        )

        added_count = 0

        for result in results:

            normalized_url = result["normalized_url"]

            if normalized_url and normalized_url not in seen_urls:

                seen_urls.add(normalized_url)
                all_results.append(result)
                added_count += 1

        print(f"[FOUND] {added_count} unique sources")

    print(
        f"\n[COMPLETE] Retrieved {len(all_results)} unique sources."
    )

    return {
        "company_name": company_name,
        "total_sources": len(all_results),
        "results": all_results
    }
