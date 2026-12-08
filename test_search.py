
from research.search import search_company


def main():

    company = "Tata Motors"

    print("\n" + "=" * 50)
    print(f"COMPANYIQ RESEARCH: {company}")
    print("=" * 50 + "\n")

    data = search_company(company)

    print("\n" + "=" * 50)
    print("RESEARCH SUMMARY")
    print("=" * 50)

    print("Company:", data["company_name"])
    print("Total sources:", data["total_sources"])

    for result in data["results"]:

        print("\n" + "-" * 50)
        print("Category:", result["category"])
        print("Title:", result["title"])
        print("URL:", result["url"])
        print("Relevance:", result["score"])
        print("Content:", result["content"][:400])

    print("\nResearch completed!")


if __name__ == "__main__":
    main()
