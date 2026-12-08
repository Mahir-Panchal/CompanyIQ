
from urllib.parse import urlparse


def validate_evidence(report):
    """
    Perform basic evidence-quality checks on a company report.

    This checks citation availability and source quality.
    It does not independently prove that a source supports a claim.
    """

    warnings = []

    source_registry = {
        source.source_id: source
        for source in report.sources
    }

    def check_fact(fact, location):
        if not fact.source_ids:
            warnings.append(
                f"{location}: No sources cited."
            )
            return

        cited_sources = [
            source_registry[source_id]
            for source_id in fact.source_ids
            if source_id in source_registry
        ]

        if len(cited_sources) != len(fact.source_ids):
            warnings.append(
                f"{location}: Contains invalid source references."
            )

        if fact.confidence == "high":
            if not any(
                source.reliability == "official"
                for source in cited_sources
            ) and len([
                source for source in cited_sources
                if source.reliability == "reputable"
            ]) < 2:
                warnings.append(
                    f"{location}: High confidence is not supported "
                    "by strong enough sources."
                )

        if (
            fact.confidence == "high"
            and len(cited_sources) == 1
            and cited_sources[0].reliability == "third_party"
        ):
            warnings.append(
                f"{location}: High confidence relies on one "
                "third-party source."
            )

    # Validate company overview facts.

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
            getattr(report.overview, field_name),
            f"overview.{field_name}"
        )

    # Validate decision-makers.

    for index, person in enumerate(report.decision_makers):

        location = f"decision_makers[{index}]"

        if not person.source_ids:
            warnings.append(
                f"{location}: No sources cited for this person."
            )
            continue

        cited_sources = [
            source_registry[source_id]
            for source_id in person.source_ids
            if source_id in source_registry
        ]

        if not any(
            source.reliability == "official"
            for source in cited_sources
        ):
            warnings.append(
                f"{location}: No official source cited for "
                "leadership verification."
            )

    # Validate news items.

    for index, news in enumerate(report.recent_news):

        location = f"recent_news[{index}]"

        if not news.source_ids:
            warnings.append(
                f"{location}: No sources cited."
            )

        if not news.url.startswith(("https://", "http://")):
            warnings.append(
                f"{location}: News URL is missing or invalid."
            )

        if news.date == "Date not verified":
            warnings.append(
                f"{location}: Publication date is unverified."
            )

    # Validate talking points.

    for index, point in enumerate(report.talking_points):

        if not point.source_ids:
            warnings.append(
                f"talking_points[{index}]: No supporting sources cited."
            )

    return warnings
