
from research.schemas import (
    CompanyResearch,
    CompanyOverview,
    EvidenceFact
)


def main():

    report = CompanyResearch(
        company_name="Tata Motors",

        overview=CompanyOverview(
            description=EvidenceFact(
                value="Automotive manufacturer",
                source_ids=["S1"],
                confidence="high"
            ),
            industry=EvidenceFact(
                value="Automotive",
                source_ids=["S1"],
                confidence="high"
            ),
            founded=EvidenceFact(
                value="1945",
                source_ids=["S1"],
                confidence="high"
            ),
            headquarters=EvidenceFact(
                value="Mumbai, India",
                source_ids=["S1"],
                confidence="high"
            ),
            employee_count=EvidenceFact(
                value="Not publicly verified"
            ),
            locations=EvidenceFact(
                value="Multiple international locations"
            ),
            website=EvidenceFact(
                value="https://www.tatamotors.com",
                source_ids=["S1"],
                confidence="high"
            )
        )
    )

    print("Schema validation successful!")
    print(report.model_dump_json(indent=4))


if __name__ == "__main__":
    main()
