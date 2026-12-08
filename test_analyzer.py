
from research.search import search_company
from research.analyzer import analyze_company


def main():

    company = "Tata Motors"

    print("\n========== COMPANYIQ ==========")

    # Stage 1: Web research
    print("\n[1] Searching the web...")

    research_data = search_company(company)

    sources = research_data["results"]

    print(f"Retrieved {len(sources)} sources.")

    # Stage 2: AI analysis
    print("\n[2] Analyzing with Gemini...")

    report = analyze_company(
        company_name=company,
        search_results=sources
    )

    # Stage 3: Display report
    print("\n========== GENERATED REPORT ==========")

    print(report.model_dump_json(indent=4))

    print("\n========== SUMMARY ==========")

    print("Company:", report.company_name)

    print(
        "Description:",
        report.overview.description.value
    )

    print(
        "Industry:",
        report.overview.industry.value
    )

    print(
        "Headquarters:",
        report.overview.headquarters.value
    )

    print("\nDecision Makers:", len(report.decision_makers))
    print("Recent News:", len(report.recent_news))
    print("Sources:", len(report.sources))

    print("\nTalking Points:")

    for index, point in enumerate(report.talking_points, 1):
        print(f"\n{index}. {point.topic}")
        print("Reason:", point.rationale)
        print("Question:", point.suggested_question)

    print("\nCompanyIQ analysis completed!")


if __name__ == "__main__":
    main()
