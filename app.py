
import streamlit as st
import html

from research.search import search_company
from research.analyzer import analyze_company
from research.pdf_export import build_pdf

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="CompanyIQ | Research Intelligence",
    page_icon="🔎",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
    .stApp {
        background-color: #111210;
        color: #F2F0E9;
    }

    h1, h2, h3, p, label {
        color: #F2F0E9 !important;
    }

    .main .block-container {
        max-width: 1200px;
        padding-top: 3rem;
    }

    div.stButton > button {
        background-color: #D6A85F;
        color: #111210;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.6rem 1.5rem;
    }

    div.stButton > button:hover {
        background-color: #E6BC79;
        color: #111210;
    }
</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

st.markdown(
    "## COMPANY<span style='color:#D6A85F'>IQ</span>",
    unsafe_allow_html=True
)

st.caption("AI-powered company research and business intelligence")

st.divider()


# ---------------- COMPANY SEARCH ----------------

st.markdown("### Research a company")

st.write(
    "Generate an evidence-backed company intelligence brief."
)

company_name = st.text_input(
    "Company name",
    placeholder="e.g. Tata Motors, Infosys, Zomato..."
)

generate = st.button("Generate Research")



# ---------------- RESEARCH PIPELINE ----------------

if generate:

    if not company_name.strip():
        st.warning("Please enter a company name.")

    else:
        try:
            with st.spinner("Generating your company intelligence brief..."):

                # Step 1: Search for company information
                search_data = search_company(company_name.strip())
                search_results = search_data["results"]

                if not search_results:
                    st.warning("No relevant company information was found.")
                    st.stop()

                # Step 2: Generate the research report
                report = analyze_company(
                    company_name.strip(),
                    search_results
                )

                st.session_state["company_report"] = report

            st.success("Your company research is ready!")

        except Exception as e:
            st.error(
                "We couldn't generate the research report. "
                "Please try again."
            )
            print(f"[ERROR] Research pipeline: {e}")



# ---------------- DISPLAY RESEARCH REPORT ----------------

if "company_report" in st.session_state:

    report = st.session_state["company_report"]

    # Create a lookup for source citations
    source_map = {
        source.source_id: source
        for source in report.sources
    }

    def show_citations(source_ids):
        """Display clickable references for a claim."""

        if not source_ids:
            st.caption("No sources cited.")
            return

        links = []

        for source_id in source_ids:
            source = source_map.get(source_id)

            if source:
                links.append(
                    f"[{source_id}: {source.title}]({source.url})"
                )

        if links:
            st.markdown("**Sources:** " + " · ".join(links))

    def show_fact(label, fact):
        """Display a fact with confidence and citations."""

        st.markdown(f"**{label}**")
        st.write(fact.value)

        st.caption(
            f"Confidence: {fact.confidence.upper()}"
        )

        show_citations(fact.source_ids)

    st.divider()

    # ---------------- PDF EXPORT ----------------

    st.divider()
    st.markdown("### Export Research")

    pdf_data = build_pdf(report)

    st.download_button(
        label="Download Research Brief (PDF)",
        data=pdf_data,
        file_name=f"{report.company_name.replace(' ', '_')}_CompanyIQ_Report.pdf",
        mime="application/pdf",
    )


    # ---------------- COMPANY OVERVIEW ----------------

    st.markdown(f"# {report.company_name}")
    st.markdown("### Company Overview")

    overview_fields = [
        ("Description", report.overview.description),
        ("Industry", report.overview.industry),
        ("Founded", report.overview.founded),
        ("Headquarters", report.overview.headquarters),
        ("Employee Count", report.overview.employee_count),
        ("Locations", report.overview.locations),
        ("Website", report.overview.website),
    ]

    table_rows = ""

    for label, fact in overview_fields:

        confidence = fact.confidence.upper()
        source_links = []

        for source_id in fact.source_ids:
            source = source_map.get(source_id)

            if source:
                source_links.append(
                    f'<a href="{html.escape(source.url, quote=True)}" '
                    f'target="_blank">{html.escape(source_id)}</a>'
                )

        citations = " · ".join(source_links) if source_links else "—"

        table_rows += (
            "<tr>"
            f"<td><strong>{html.escape(label)}</strong></td>"
            f"<td>{html.escape(fact.value)}</td>"
            f"<td>{html.escape(confidence)}</td>"
            f"<td>{citations}</td>"
            "</tr>"
        )

    overview_table = f"""
    <style>
    .company-table {{
        width: 100%;
        border-collapse: collapse;
        margin: 15px 0 25px 0;
        font-size: 14px;
    }}
    .company-table th {{
        background-color: #292824;
        color: #D6A85F;
        text-align: left;
        padding: 13px;
        border-bottom: 1px solid #55534C;
    }}
    .company-table td {{
        padding: 13px;
        border-bottom: 1px solid #383732;
        color: #E8E5DC;
        vertical-align: top;
    }}
    .company-table tr:hover {{
        background-color: #1C1B18;
    }}
    .company-table a {{
        color: #D6A85F;
        text-decoration: none;
    }}
    .company-table a:hover {{
        text-decoration: underline;
    }}
    </style>
    <table class="company-table">
    <thead>
    <tr>
    <th>Category</th>
    <th>Company Details</th>
    <th>Confidence</th>
    <th>Sources</th>
    </tr>
    </thead>
    <tbody>
    {table_rows}
    </tbody>
    </table>
    """

    st.markdown(overview_table, unsafe_allow_html=True)

    st.divider()

    # ---------------- DECISION MAKERS ----------------

    st.markdown("### Key Decision-Makers")

    if report.decision_makers:

        for person in report.decision_makers:

            with st.container(border=True):

                st.markdown(f"**{person.name}**")
                st.write(person.designation)

                if (
                    person.professional_profile
                    != "Not publicly verified"
                ):
                    st.markdown(
                        f"[Professional Profile]"
                        f"({person.professional_profile})"
                    )

                st.caption(
                    f"Public Contact: {person.public_contact}"
                )

                show_citations(person.source_ids)

    else:
        st.info("No verified decision-makers found.")

    st.divider()

    # ---------------- RECENT NEWS ----------------

    st.markdown("### Recent Company News")

    if report.recent_news:

        for news in report.recent_news:

            with st.container(border=True):

                st.markdown(f"**{news.headline}**")

                st.caption(f"Published: {news.date}")

                st.write(news.summary)

                if news.url:
                    st.markdown(
                        f"[Read Full Article]({news.url})"
                    )

                show_citations(news.source_ids)

    else:
        st.info("No recent news found.")

    st.divider()

    # ---------------- TALKING POINTS ----------------

    st.markdown("### Suggested Meeting Talking Points")

    for index, point in enumerate(
        report.talking_points,
        start=1
    ):

        with st.expander(
            f"{index}. {point.topic}",
            expanded=True
        ):

            st.markdown("**Why this matters**")
            st.write(point.rationale)

            st.markdown("**Suggested question**")
            st.write(point.suggested_question)

            show_citations(point.source_ids)

    st.divider()

    # ---------------- SOURCE DIRECTORY ----------------

    st.markdown("### Research Sources")

    st.caption(
        f"{len(report.sources)} sources collected during research."
    )

    for source in report.sources:

        with st.container():

            st.markdown(
                f"[{source.title}]({source.url})"
            )

            st.caption(
                f"{source.publisher} · "
                f"{source.category.replace('_', ' ').title()} · "
                f"{source.reliability.replace('_', ' ').title()}"
            )
