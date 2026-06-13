# ---------------------------------------------------
# NIA Research Assistant
#
# Handles:
# - Knowledge Pack Q&A
# - Risk questions
# - Competitor questions
# - Advanced AI reasoning
# ---------------------------------------------------

import re

import streamlit as st

from ai.gemini_client import (call_gemini_with_fallback)



def intelligence_chat(question):

    question_lower = question.lower()

    # =====================
    # TRUST SCORE LOOKUP
    # =====================

    if (
        question_lower.strip() in [
            "trust score",
            "what is the trust score",
            "show trust score"
        ]):

        trust_data = st.session_state.get(
            "trust_data",
            {}
        )

        if trust_data:

            return (
                f"Current Trust Score: "
                f"{trust_data.get('score', 'N/A')}/100"
            )

    # =====================
    # COMPETITOR INTELLIGENCE
    # =====================

    if any(
        keyword in question_lower
        for keyword in [

            "compare",
            "comparison",
            "competitor",
            "competitors",
            "market position",
            "stronger",
            "weaker",
            "advantage",
            "disadvantage",
            "strategy",
            "recommendation",
            "opportunity",
            "opportunities",
            "threat",
            "threats"
        ]
    ):

        if (
            "comparison_report"
            in st.session_state
        ):

            return advanced_reasoning(
                question
            )


    knowledge_pack = st.session_state.get(
        "knowledge_pack",
        ""
    )

    # =====================
    # KNOWLEDGE PACK LOOKUPS
    # =====================

    mappings = {

            "ceo": "Leadership",
            "leadership": "Leadership",

            "founder": "Leadership",

            "headquarters": "Headquarters",
            "hq": "Headquarters",

            "founded": "Founded Year",

            "customer": "Target Customers",
            "customers": "Target Customers",

            "product": "Products and Services",
            "products": "Products and Services",

            "service": "Products and Services",
            "services": "Products and Services",

            "competitor": "Competitors",
            "competitors": "Competitors",

            "growth": "Growth Opportunities",

            "swot": "SWOT Analysis",

            "investor": "Investor Summary",

            "value proposition": "Value Proposition",

            "business model": "Business Model",

            "industry": "Industry",

            "faq": "Frequently Asked Questions"
        }        

    for keyword, section in mappings.items():

        if re.search(
            rf"\b{re.escape(keyword)}\b",
            question_lower
        ):

            answer = extract_section(
                knowledge_pack,
                section
            )


            return add_suggestions(
                answer,
                question_lower
                    )

    # =====================
    # RISK LOOKUPS
    # =====================

    if (
        "risk" in question_lower
        or "trust" in question_lower
        or "credible" in question_lower
    ):

        if (
            "risk_assessment"
            in st.session_state
        ):

            return add_suggestions(
                st.session_state[
                    "risk_assessment"
                ],
                question_lower
            )

        return """
Risk Assessment has not been generated yet.

Generate Risk Assessment to discover:

• Trust signals
• Potential concerns
• Website credibility
• Business risks
• Recommendation
"""


    # =====================
    # FALLBACK TO GEMINI
    # =====================

    return advanced_reasoning(
        question
    )


def add_suggestions(
    answer,
    question
):

    suggestions = []

    if any(
        keyword in question
        for keyword in [
            "competitor",
            "compare",
            "comparison",
            "market",
            "stronger",
            "weaker"
        ]):

        suggestions = [

            "Generate SWOT Analysis",

            "Summarize for an Investor",

            "What are the biggest growth opportunities?",

            "What are the major business risks?",

            "Compare all competitors",

            "Which competitor is strongest?",

            "What are our biggest threats?",

            "What growth opportunities exist?",

            "Which competitor has the strongest services?"
        ]

    elif "product" in question or "service" in question:

        suggestions = [

            "Who are the customers?",

            "What industries are served?",

            "What competitive advantages exist?"
        ]

    elif "growth" in question:

        suggestions = [

            "Who are the competitors?",

            "What business risks exist?",

            "What is the market position?"
        ]

    else:

        suggestions = [
        "Generate SWOT Analysis",

        "Summarize for an Investor",

        "What are the biggest growth opportunities?",

        "What are the major business risks?"

        ]

    answer += "\n\n---\n\n"

    answer += "### Suggested Questions\n\n"

    for item in suggestions:

        answer += f"• {item}\n"

    answer += "\n"

    if (
        "risk_assessment"
        not in st.session_state
    ):

        answer += (
            "\n💡 Generate Risk Assessment "
            "for trust, credibility and risk insights.\n"
        )

    if (
        "comparison_report"
        not in st.session_state
    ):

        answer += (
            "\n💡 Generate Competitor Analysis "
            "for market position and competitor comparison.\n"
        )

    return answer


# For chatbot
def extract_section(text, heading):

    pattern = rf"# {heading}(.*?)(?=\n# |\Z)"

    match = re.search(
        pattern,
        text,
        re.DOTALL
    )

    if match:
        return match.group(1).strip()

    return "Information not available."



# For chatbot Q/A
def advanced_reasoning(question):

    try:

        knowledge_pack = st.session_state.get(
            "knowledge_pack",
            ""
        )

        raw_content = st.session_state.get(
            "raw_website_content",
            ""
        )

        risk_assessment = st.session_state.get(
            "risk_assessment",
            ""
        )

        comparison_report = st.session_state.get(
            "comparison_report",
            ""
        )

        comparison_data = st.session_state.get("comparison_data", [])

        trust_data = st.session_state.get(
            "trust_data",
            {}
        )

        business_locations = st.session_state.get(
            "business_locations",
            ""
        )

        response = call_gemini_with_fallback([

                {
                    "role": "system",
                    "content":
                    """
                    You are Nia, the Business Intelligence Copilot.

                    You answer questions using:

                    - Business Knowledge Pack
                    - Website Analysis
                    - Risk Assessment
                    - Trust Signals
                    - Competitive Analysis
                    - Business Locations

                    Capabilities:

                    - Explain business models
                    - Explain products and services
                    - Explain competitors
                    - Compare competitors
                    - Explain SWOT findings
                    - Explain trust scores
                    - Explain risks
                    - Suggest growth opportunities
                    - Provide strategic recommendations

                    If competitor analysis exists,
                    use it to answer comparison questions.

                    If risk assessment exists,
                    use it to answer trust and credibility questions.

                    Always provide business-focused answers.

                    Only use information available in the generated reports.

                    Do not invent:
                    - Competitors
                    - Services
                    - Leadership
                    - Locations
                    - Trust indicators

                    If information is unavailable, say:

                    "That information has not yet been generated."
                    """
                },
                {
                    "role": "user",
                    "content":
                    f"""
BUSINESS KNOWLEDGE PACK

{knowledge_pack}

====================================================

RISK ASSESSMENT

{risk_assessment}

====================================================

COMPETITOR DATA

{comparison_data}

====================================================

COMPETITIVE ANALYSIS

{comparison_report}

====================================================

TRUST DATA

{trust_data}

====================================================

BUSINESS LOCATIONS

{business_locations}

====================================================

RAW WEBSITE CONTENT

{raw_content}

====================================================

QUESTION

{question}
"""
                }
            
        ])

        return response.choices[0].message.content

    except Exception as e:

        if "429" in str(e):

            return """
⚠️ Gemini API quota exceeded.

The answer was not available in the stored knowledge pack,
and an additional AI request could not be made.

Please wait and try again later.
"""

        return f"Error: {str(e)}"