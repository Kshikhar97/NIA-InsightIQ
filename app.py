import streamlit as st

import re

from ai.business_analysis import (summarize, generate_knowledge_pack)

from risk.trust_analysis import (calculate_trust_score)

from risk.risk_analysis import (generate_risk_assessment)

from competitor.competitor_analysis import (discover_competitors, analyze_competitor,
    generate_competitive_analysis, discover_competitors_fallback)

from chatbot.nia_assistant import (intelligence_chat)

from reports.pdf_export import create_pdf

from ai.gemini_client import google_api_key

from urllib.parse import urlparse

from ai.location_extractor import extract_business_locations

from utils.text_parser import extract_section

from ai.azure_analysis import analyze_with_azure



# Streamlit APP
st.set_page_config(
    page_title="NIA InsightIQ",
    page_icon="🎯",
    layout="wide"
)


st.markdown("""
<style>

.block-container{
max-width:1700px;
padding-top:1.5rem;
padding-left:2rem;
padding-right:2rem;
}

</style>
""", unsafe_allow_html=True)


st.markdown("""
<style>

.stTextInput input {
    border: 2px solid #3B82F6 !important;
    border-radius: 12px !important;
    padding: 12px !important;
    background-color: white !important;
}

</style>
""", unsafe_allow_html=True)


st.markdown("""
<style>

/* Tab Container */

div[role="radiogroup"]{

    background:linear-gradient(
        135deg,
        rgba(59,130,246,0.08),
        rgba(124,58,237,0.08)
    ) !important;

    backdrop-filter:blur(12px);

    padding:10px 14px;

    border-radius:18px;

    border:1px solid rgba(59,130,246,0.12);

    box-shadow:
    0 10px 30px rgba(59,130,246,0.08);
}

/* Tab Labels */

div[role="radiogroup"] label{

    border-radius:12px !important;

    padding:8px 14px !important;

    transition:all .25s ease;
}

/* Hover */

div[role="radiogroup"] label:hover{

    background:rgba(255,255,255,0.35);

    transform:translateY(-1px);
}

/* Active Tab */

div[role="radiogroup"] label:has(input:checked){

    background:linear-gradient(
        135deg,
        rgba(37,99,235,0.18),
        rgba(124,58,237,0.18)
    ) !important;

    border-radius:12px;

    box-shadow:
    0 6px 18px rgba(37,99,235,0.15);
}

/* Active Text */

div[role="radiogroup"] label:has(input:checked) p{

    color:#1D4ED8 !important;

    font-weight:700 !important;
}

</style>
""", unsafe_allow_html=True)


st.markdown("""
<style>

.stApp {

background:

radial-gradient(
circle at 0%,
rgba(59,130,246,0.12),
transparent 25%
),

radial-gradient(
circle at 100%,
rgba(139,92,246,0.12),
transparent 30%
),

radial-gradient(
circle at 80%,
rgba(59,130,246,0.06),
transparent 20%
),

linear-gradient(
135deg,
#F8FAFC 0%,
#EEF2FF 100%
);

}

</style>
""", unsafe_allow_html=True)


st.markdown("""
<style>

/* Top Left Glow */

.top-glow {

position:fixed;

top:-12vw;
left:-12vw;

width:28vw;
height:28vw;

min-width:180px;
min-height:180px;

max-width:420px;
max-height:420px;

background:
rgba(59,130,246,0.12);

border-radius:50%;

filter:blur(90px);

z-index:-1;

pointer-events:none;
}

/* Bottom Right Glow */

.bottom-glow {

position:fixed;

bottom:-12vw;
right:-12vw;

width:30vw;
height:30vw;

min-width:180px;
min-height:180px;

max-width:450px;
max-height:450px;

background:
rgba(139,92,246,0.10);

border-radius:50%;

filter:blur(100px);

z-index:-1;

pointer-events:none;
}

/* Mobile Optimisation */

@media (max-width: 768px) {

.top-glow {

width:45vw;
height:45vw;

filter:blur(70px);
}

.bottom-glow {

width:50vw;
height:50vw;

filter:blur(80px);
}

}

</style>

<div class="top-glow"></div>

<div class="bottom-glow"></div>

""", unsafe_allow_html=True)


st.markdown("""
<style>

.stButton button{

background:
linear-gradient(
90deg,
#2563EB,
#7C3AED
) !important;

color:white !important;

font-weight:700 !important;

border:none !important;

border-radius:14px !important;

padding:14px 28px !important;

box-shadow:
0 10px 30px rgba(99,102,241,0.40) !important;

transition:all .3s ease !important;
}

.stButton button:hover{

transform:translateY(-3px);

box-shadow:
0 16px 40px rgba(99,102,241,0.50) !important;
}

</style>
""", unsafe_allow_html=True)


# Hero Banner
st.markdown("""
<div style="position:relative;overflow:hidden;padding:40px 40px;border-radius:24px;background:linear-gradient(135deg,#020617 0%,#0F172A 30%,#172554 70%,#2563EB 100%);box-shadow:0px 20px 60px rgba(37,99,235,0.35);color:white;text-align:center;margin-bottom:35px;">

<div style="
position:absolute;
top:-50px;
right:-50px;
width:250px;
height:250px;
border-radius:50%;
background:rgba(255,255,255,0.05);
filter:blur(40px);
"></div>

<div style="
position:absolute;
bottom:-60px;
left:-60px;
width:220px;
height:220px;
border-radius:50%;
background:rgba(59,130,246,0.18);
filter:blur(50px);
"></div>

<h1 style="
font-size:52px;
font-weight:800;
margin-bottom:8px;
line-height:1.1;
">
🎯 NIA InsightIQ
</h1>

<h2 style="
font-size:42px;
font-weight:700;
line-height:1.15;
margin-top:0px;margin-bottom:4px;
padding:0;
">
Transform Any Website into Executive-Ready Business Intelligence
</h2>

<p style="
font-size:18px;
opacity:0.9;
max-width:1000px;
margin-top:0px;
margin-bottom:0px;
line-height:1.4;
">
            
Analyze companies, assess trust, benchmark competitors,
discover opportunities and generate executive-ready insights.
</p>

</div>
""", unsafe_allow_html=True)

st.markdown("""

<div style="
display:flex;
gap:14px;
flex-wrap:wrap;
margin-top:20px;
margin-bottom:25px;
">

<!-- Card 1 -->

<div style="
flex:1;
min-width:220px;
background:linear-gradient(
135deg,
#BFDBFE,
#BFDBFE
);
backdrop-filter:blur(12px);
padding:16px 18px;
min-height:78px;
border-radius:18px;
box-shadow:0 8px 24px rgba(0,0,0,0.05);
">

<div style="
display:flex;
align-items:flex-start;
gap:12px;
">

<div style="
font-size:24px;
line-height:1;
">
🛡️
</div>

<div>

<div style="
font-size:16px;
font-weight:700;
margin-bottom:2px;
color:#111827;
">
Trust Score
</div>

<div style="
font-size:14px;
color:#64748B;
line-height:1.35;
">
Trust & credibility assessment
</div>

</div>
</div>
</div>

<!-- Card 2 -->

<div style="
flex:1;
min-width:220px;
background:linear-gradient(
135deg,
#C7D2FE,
#FDE68A
);
backdrop-filter:blur(12px);
padding:16px 18px;
min-height:78px;
border-radius:18px;
box-shadow:0 8px 24px rgba(0,0,0,0.05);
">

<div style="
display:flex;
align-items:flex-start;
gap:12px;
">

<div style="
font-size:24px;
line-height:1;
">
⚔️
</div>

<div>

<div style="
font-size:16px;
font-weight:700;
margin-bottom:2px;
color:#111827;
">
Competitive Benchmarking
</div>

<div style="
font-size:14px;
color:#64748B;
line-height:1.35;
">
Benchmark competitors
</div>

</div>
</div>
</div>

<!-- Card 3 -->

<div style="
flex:1;
min-width:220px;
background:linear-gradient(
135deg,
#DDD6FE,
#DDD6FE
);
backdrop-filter:blur(12px);
padding:16px 18px;
min-height:78px;
border-radius:18px;
box-shadow:0 8px 24px rgba(0,0,0,0.05);
">

<div style="
display:flex;
align-items:flex-start;
gap:12px;
">

<div style="
font-size:24px;
line-height:1;
">
🧠
</div>

<div>

<div style="
font-size:16px;
font-weight:700;
margin-bottom:2px;
color:#111827;
">
Strategic Advisor
</div>

<div style="
font-size:14px;
color:#64748B;
line-height:1.35;
">
Strategic Q&A
</div>

</div>
</div>
</div>

<!-- Card 4 -->

<div style="
flex:1;
min-width:220px;
background:linear-gradient(
135deg,
#E9D5FF,
#FECACA
);
backdrop-filter:blur(12px);
padding:16px 18px;
min-height:78px;
border-radius:18px;
box-shadow:0 8px 24px rgba(0,0,0,0.05);
">

<div style="
display:flex;
align-items:flex-start;
gap:12px;
">

<div style="
font-size:24px;
line-height:1;
">
🚨
</div>

<div>

<div style="
font-size:16px;
font-weight:700;
margin-bottom:2px;
color:#111827;
">
Risk Intelligence
</div>

<div style="
font-size:14px;
color:#64748B;
line-height:1.35;
">
Identify business risks
</div>

</div>
</div>
</div>

</div>

""", unsafe_allow_html=True)


url = st.text_input(
    "🌐 Analyze a Company Website",
    placeholder="https://www.company.com"
)

# Analyze Button
if st.button(" Analyze Website"):

    st.session_state.pop("risk_generated", None)
    st.session_state.pop("analysis_complete", None)
    st.session_state.pop("summary", None)
    st.session_state.pop("contact_info", None)
    st.session_state.pop("knowledge_pack", None)
    st.session_state.pop("raw_website_content", None)
    st.session_state.pop("trust_data", None)
    st.session_state.pop("risk_assessment", None)
    st.session_state.pop("competitors", None)
    st.session_state.pop("competitors_generated", None)
    st.session_state.pop("selected_competitors", None)
    st.session_state.pop("comparison_report", None)
    st.session_state.pop("comparison_data", None)
    st.session_state.pop("selected_answer", None)
    st.session_state.pop("selected_question", None)
    st.session_state.pop("competitive_analysis_generated", None)
    st.session_state.pop("assistant_chat_history", None)
    st.session_state.pop("main_company", None)

    if not google_api_key:
        st.error(
            "Google API not found. Please set the GEMINI_API_KEY environment variable."
        )

    elif url:

        with st.spinner("🧠 Running AI analysis..."):
            status = st.empty()

            try:
                    status.info("🔍 Analyzing website...")
                    summary, contact_info, website_content, trust_flags = summarize(url)

                    st.session_state["trust_flags"] = trust_flags

                    trust_data = calculate_trust_score(
                    url,
                    website_content,
                    contact_info,
                    trust_flags
                    )
                    st.session_state["trust_data"] = trust_data

                    status.info("📊 Generating executive report...")
 
                    knowledge_pack = generate_knowledge_pack(website_content)

                    company_name = extract_section(knowledge_pack, "Company Name")

                    industry = extract_section(knowledge_pack, "Industry")

                    confidence = extract_section(summary, "Analysis Confidence")

                    azure_result = analyze_with_azure(knowledge_pack)
                    st.session_state["azure_result"] = azure_result

                    st.session_state["main_company"] = {

                    "url": url,
                    "summary": summary,
                    "trust_score": trust_data["score"],
                    "domain_info": trust_data["domain_info"],
                    "company_name": company_name,
                    "industry": industry,
                    "Analysis Confidence" : confidence,
                    "azure_sentiment": azure_result["sentiment"]
                    }

                    status.info("🌍 Extracting business presence...")

                    business_locations = extract_business_locations(website_content)

                    status.success("✅ Report ready")

                    st.session_state["business_locations"] = (business_locations)

                    st.session_state["raw_website_content"] = website_content

                    st.session_state["summary"] = summary

                    st.session_state["knowledge_pack"] = knowledge_pack

                    st.session_state["contact_info"] = contact_info

                    st.session_state["analysis_complete"] = True

            except Exception as e:

                    if "429" in str(e):
                        st.error(
                            "Daily Gemini API quota exceeded. Please try again later."
                        )
                    else:
                        st.error(f"An error occurred: {e}")  
                            

    else:
        st.error("Please enter a valid URL.")


# ==========================================
# SHOW RESULTS FROM SESSION STATE
# ==========================================

if st.session_state.get("analysis_complete", False):

    summary = st.session_state["summary"]
    contact_info = st.session_state["contact_info"]

    emails = "\n".join(contact_info["emails"])
    phones = "\n".join(contact_info["phones"])
    socials = "\n".join(contact_info["social_links"])

    clean_summary = summary

    # remove bold
    clean_summary = re.sub(
        r"\*\*(.*?)\*\*",
        r"\1",
        clean_summary
    )

    # remove standalone markdown bullets
    clean_summary = re.sub(
        r"^\s*[\-\*]\s+",
        "• ",
        clean_summary,
        flags=re.MULTILINE
    )

    # remove double bullets
    clean_summary = clean_summary.replace(
        "• *",
        "•"
    )

    # remove remaining isolated stars
    clean_summary = clean_summary.replace("*", "")

    full_report = f"""
{clean_summary}

========================================

EXTRACTED CONTACT INFORMATION

Emails:
{emails}

Phones:
{phones}

Social Links:
{socials}
"""

    pdf_file = create_pdf(summary, contact_info, url)

    st.divider()

    if "main_tab" not in st.session_state:
        st.session_state["main_tab"] = 0
    
    tabs = [
    "📊 Business Intelligence",
    "🏢 Company Profile",
    "☁️ Azure Business Signals",
    "🛡️ Trust & Risk",
    "⚔️ Competitive Intelligence"
]



    selected_tab = st.radio(
    "",
    tabs,
    horizontal=True,
    key="main_tabs_radio"
    )   


    st.session_state["main_tab"] = tabs.index(selected_tab)

    # =====================
    # TAB 1
    # =====================

    if selected_tab == "📊 Business Intelligence":

           # Download Buttons
        col1, col2 = st.columns(2)

        with col1:
            st.download_button(
                label="📥 Download TXT Report",
                data=full_report,
                file_name="website_analysis.txt",
                mime="text/plain"
            )

        with col2:
            st.download_button(
                label="📄 Download PDF Report",
                data=pdf_file,
                file_name="website_analysis.pdf",
                mime="application/pdf"
            )

        st.markdown(summary)

        st.divider()
        
        if st.session_state.get("analysis_complete", False):

            with st.sidebar:

                st.markdown("""
                <div style="
                background:linear-gradient(
                135deg,
                rgba(37,99,235,0.12),
                rgba(124,58,237,0.10)
                );
                backdrop-filter:blur(12px);
                padding:20px;
                border-radius:16px;
                border:1px solid rgba(59,130,246,0.15);
                margin-bottom:15px;
                ">

                <div style="
                display:flex;
                align-items:center;
                gap:12px;
                ">

                <div style="
                font-size:42px;
                ">
                🎯
                </div>

                <div>

                <div style="
                font-size:22px;
                font-weight:700;
                color:#1E3A8A;
                ">
                NIA Copilot
                </div>

                <div style="
                font-size:13px;
                color:#6B7280;
                ">
                Business Intelligence Assistant
                </div>

                </div>

                </div>

                <hr>

                <div style="
                font-size:14px;
                line-height:1.9;
                ">

                <b>Ask about:</b><br>

                📊 Competitors<br>
                📈 SWOT Analysis<br>
                🚀 Growth Opportunities<br>
                🛡️ Trust & Risk<br>
                ⚔️ Market Positioning<br>
                💡 Strategic Recommendations

                </div>

                </div>
                """, unsafe_allow_html=True)

                # Chat History

                if "assistant_chat_history" in st.session_state:

                    for item in st.session_state["assistant_chat_history"]:

                        with st.chat_message("user"):
                            st.write(item["question"])

                        with st.chat_message("assistant"):
                            st.markdown(item["answer"])

                # Chat Input

                custom_question = st.chat_input(
                    "Ask about SWOT, competitors, customers, growth opportunities..."
                )

                if custom_question:

                    answer = intelligence_chat(custom_question)


                    if "assistant_chat_history" not in st.session_state:
                        st.session_state["assistant_chat_history"] = []

                    st.session_state["assistant_chat_history"].append({
                        "question": custom_question,
                        "answer": answer
                    })

                    st.rerun()
        
            
    # =====================
    # TAB 2
    # =====================

    elif selected_tab == "🏢 Company Profile":

        if contact_info["emails"]:

            for email in contact_info["emails"]:
                st.info(f"📧 {email}")

        else:
            st.warning("No emails found.")


        st.subheader("Phone Numbers")

        if contact_info["phones"]:
            for phone in contact_info["phones"]:
                st.success(phone)
        else:
            st.warning("No phone numbers found.")

        st.subheader("Social Links")

        if contact_info["social_links"]:
            for link in contact_info["social_links"]:
                st.markdown(f"- [{link}]({link})")
        else:
            st.warning("No social links found.")  

        st.subheader("Business Locations")

        if "business_locations" in st.session_state:

            locations = st.session_state[
            "business_locations"
        ]

            locations = re.sub(
                r'^#\s*Business Locations\s*',
                '',
                locations,
                flags=re.MULTILINE
            ).strip()


            locations = locations.replace(
                "## Offices",
                "**Offices**"
            )

            locations = locations.replace(
                "## Headquarters",
                "**Headquarters**"
            )

            locations = locations.replace(
                "## Countries Served",
                "**Countries Served**"
            )
            st.markdown(locations)

        else:

            st.warning("No business locations found.")  



    # =====================
    # TAB 3
    # =====================   
    elif selected_tab == "☁️ Azure Business Signals":

        azure = st.session_state.get("azure_result")

        if not azure:

            st.warning(
                "Azure AI analysis not available."
            )

        else:

            st.subheader(
                "☁️ Microsoft Azure AI Insights"
            )

            st.caption(
                "Powered by Azure AI Language Services"
            )

            signal_count = len(azure["key_phrases"])

            signal_strength = (
                "High" if signal_count > 8
                else "Medium" if signal_count > 4
                else "Low"
            )

            col1, col2 = st.columns(2)

            with col1:

                st.markdown(f"""
                <div style="
                padding:18px;
                border-radius:16px;
                background:linear-gradient(
                135deg,
                rgba(59,130,246,0.12),
                rgba(59,130,246,0.04)
                );
                border:1px solid rgba(59,130,246,0.15);
                ">

                <h4>😊 Market Sentiment</h4>

                <h2>{azure['sentiment'].title()}</h2>

                <small>
                Overall business perception detected by Azure AI
                </small>

                </div>
                """, unsafe_allow_html=True)

            with col2:

                st.markdown(f"""
                <div style="
                padding:18px;
                border-radius:16px;
                background:linear-gradient(
                135deg,
                rgba(16,185,129,0.12),
                rgba(16,185,129,0.04)
                );
                border:1px solid rgba(16,185,129,0.15);
                ">

                <h4>📈 Business Signals</h4>

                <h2>{signal_count}</h2>

                <small>
                Strategic business indicators identified
                </small>

                </div>
                """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            col3, col4 = st.columns(2)

            with col3:

                st.markdown(f"""
                <div style="
                padding:18px;
                border-radius:16px;
                background:linear-gradient(
                135deg,
                rgba(245,158,11,0.12),
                rgba(245,158,11,0.04)
                );
                border:1px solid rgba(245,158,11,0.15);
                ">

                <h4>🚀 Growth Signals</h4>

                <h2>{min(signal_count,10)}/10</h2>

                <small>
                Innovation and expansion indicators
                </small>

                </div>
                """, unsafe_allow_html=True)

            with col4:

                st.markdown(f"""
                <div style="
                padding:18px;
                border-radius:16px;
                background:linear-gradient(
                135deg,
                rgba(124,58,237,0.12),
                rgba(124,58,237,0.04)
                );
                border:1px solid rgba(124,58,237,0.15);
                ">

                <h4>🛡 Signal Strength</h4>

                <h2>{signal_strength}</h2>

                <small>
                Confidence level of extracted signals
                </small>

                </div>
                """, unsafe_allow_html=True)


            st.divider()

            st.markdown(
            f"""
            <div style="
            padding:20px;
            border-radius:14px;
            background:linear-gradient(
            135deg,
            rgba(59,130,246,0.08),
            rgba(124,58,237,0.08)
            );
            border:1px solid rgba(59,130,246,0.15);
            margin-bottom:20px;
            ">

            <h4>☁️ Azure Business Signal Assessment</h4>

            Azure AI detected a
            <b>{azure['sentiment'].lower()}</b>
            business sentiment and identified
            <b>{len(azure['key_phrases'])}</b>
            market signals related to products,
            customer engagement, digital presence,
            competitive positioning and business operations.

            </div>
            """,
            unsafe_allow_html=True
)

            # Topics

            st.subheader(
                "🏷️ Top Business Signals"
            )
            
            if azure["key_phrases"]:

                for topic in azure["key_phrases"][:5]:
                    st.markdown(
                        f"""
                        <div style="
                        padding:10px 14px;
                        margin-bottom:8px;
                        border-radius:10px;
                        background:#EEF4FF;
                        border-left:4px solid #2563EB;
                        ">
                        {topic}
                        </div>
                        """,
                        unsafe_allow_html=True
                        )
            else:
                st.info(
                    "No significant business signals detected."
                )

            st.divider()




    # =====================
    # TAB 4
    # ===================== 
    elif selected_tab == "🛡️ Trust & Risk":

        if not st.session_state.get("risk_generated", False):

            if st.button(
                "🚨 Generate Risk Assessment"
            ):

                with st.spinner(
                    "Generating risk assessment..."
                ):

                    risk_assessment = generate_risk_assessment(
                        st.session_state["summary"],
                        st.session_state["trust_data"],
                        st.session_state["raw_website_content"]
                    )

                    st.session_state["risk_assessment"] = risk_assessment
                    st.session_state["risk_generated"] = True
                    st.session_state["main_tab"] = 2

                    st.rerun()

            st.info(
                "Click Generate Risk Assessment to perform AI-powered trust analysis."
            )

            st.stop()



        trust = st.session_state["trust_data"]

        score = trust["score"]

        st.subheader(
            "🛡️ Website Trust Analysis"
        )

        st.progress(score / 100)

        st.metric(
            "Trust Score",
            f"{score}/100"
        )

        # Trust Status

        if score >= 80:

            st.success(
                "Highly Trustworthy"
            )

        elif score >= 60:

            st.warning(
                "Moderately Trustworthy"
            )

        else:

            st.error(
                "Exercise Caution"
            )

        st.divider()

        # Domain Information

        if trust["domain_info"]:

            st.subheader(
                "🌍 Domain Information"
            )

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "Domain Age",
                    f"{trust['domain_info']['age_years']} Years"
                )

                st.metric(
                    "Registered On",
                    trust["domain_info"]["registration_date"]
                )

            with col2:

                st.metric(
                    "Expires On",
                    trust["domain_info"]["expiration_date"]
                )

                st.metric(
                    "Registrar",
                    trust["domain_info"]["registrar"]
                )

        st.divider()

        st.subheader(
            "✅ Trust Signals"
        )

        trust_signals = []

        # Existing positives
        trust_signals.extend(
            trust["positives"]
        )

        # Corporate indicators

        trust_flags = st.session_state.get(
            "trust_flags",
            {}
        )

        if trust_flags.get("leadership"):
            trust_signals.append(
                "Leadership Information Available"
            )

        if trust_flags.get("csr"):
            trust_signals.append(
                "CSR / Sustainability Information Available"
            )

        if trust_flags.get("careers"):
            trust_signals.append(
                "Careers Page Available"
            )

        if trust_flags.get("locations"):
            trust_signals.append(
                "Business Locations Available"
            )

        for item in trust_signals:

            st.success(
                f"✓ {item}"
            )

        st.divider()

        st.subheader("⚠ Potential Risks")

        if trust["risks"]:

            for item in trust["risks"]:
                st.warning(f"⚠ {item}")

        else:

            st.success(
                "✓ No significant risk indicators detected."
            )          

        st.divider()

        st.subheader(
            "🚨 AI Risk Assessment"
        )
        if "risk_assessment" in st.session_state:
            st.markdown(
                st.session_state[
                    "risk_assessment"
                ]
            )


    # ==========================
    # Tab 5
    # ==========================
    elif selected_tab == "⚔️ Competitive Intelligence":

        st.subheader("⚔️ Competitive Intelligence")

        st.info("""Discover competitors automatically or add your own competitor websites for benchmarking.""")

        # ==========================
        # STEP 1 - DISCOVER
        # ==========================

        if not st.session_state.get(
            "competitors_generated",
            False
        ):

            if st.button("🔍 Discover Competitors"):

                with st.spinner(
                    "Finding competitors..."
                ):

                    competitors = discover_competitors(
                    st.session_state["knowledge_pack"]
                )

                    if len(competitors) < 3:

                        st.warning(
                            "Primary competitor discovery returned limited results. Running fallback search..."
                        )

                        competitors = discover_competitors_fallback(

                            st.session_state["main_company"]["company_name"],

                            st.session_state["main_company"]["industry"]
                        )

                    st.session_state[
                        "competitors"
                    ] = competitors

                    st.session_state[
                        "competitors_generated"
                    ] = True

                    st.rerun()

        # ==========================
        # STEP 2 - SHOW COMPETITORS
        # ==========================

        if "competitors" in st.session_state:

            competitors = st.session_state[
                "competitors"
            ]

            selected_competitors = []

            for comp in competitors:

                st.markdown(
                    f"""
    **{comp['name']}**

    🌐 {comp['website']}

    {comp['reason']}
    """
                )

                if st.checkbox(
                    f"Select {comp['name']}",
                    key=f"select_{comp['name']}"
                ):
                    selected_competitors.append(comp)

                st.divider()

            custom_competitors = st.text_area(
                "Add Competitor Websites (one per line)",
                height=120
            )

            # ==========================
            # SAVE COMPETITORS
            # ==========================

            if st.button("💾 Save Competitors"):

                final_competitors = (
                    selected_competitors.copy()
                )

                custom_urls = [

                    x.strip()

                    for x in custom_competitors.split("\n")

                    if x.strip()
                ]

                for custom_url in custom_urls:

                    domain = urlparse(
                        custom_url
                    ).netloc

                    if not domain:
                        domain = custom_url

                    domain = domain.replace(
                        "www.",
                        ""
                    )

                    final_competitors.append({

                        "name": domain,

                        "website": custom_url,

                        "reason": "User Added"
                    })

                st.session_state[
                    "selected_competitors"
                ] = final_competitors

                st.success(
                    "Competitors saved."
                )

                st.rerun()

        # ==========================
        # SHOW SAVED COMPETITORS
        # ==========================

        if "selected_competitors" in st.session_state:

            st.subheader(
                "📌 Selected Competitors"
            )

            for comp in st.session_state[
                "selected_competitors"
            ]:

                if comp["reason"] == "User Added":

                    st.markdown(
                        f"""
    <div style="
    padding:12px;
    border-radius:8px;
    background:#eef4ff;
    ">

    🏢 <b>{comp['name']}</b><br>

    <span style="
    font-size:12px;
    color:gray;
    ">
    User Added
    </span>

    </div>
    """,
                        unsafe_allow_html=True
                    )

                else:

                    st.success(
                        f"🏢 {comp['name']}"
                    )

        # ==========================
        # STEP 3 - GENERATE ANALYSIS
        # ==========================

        if (
            "selected_competitors"
            in st.session_state
#           and
#         not st.session_state.get(
#               "competitive_analysis_generated",
#               False
#            )
        ):

            if st.button(
                "🚀 Generate Competitive Analysis"
            ):

                selected = st.session_state[
                    "selected_competitors"
                ]

                comparison_data = []

                with st.spinner(
                    "Analyzing competitors..."
                ):

                    selected = selected[:3]

                    for comp in selected:

                        competitor_result = (
                            analyze_competitor(
                                comp["website"]
                            )
                        )

                        comparison_data.append(
                            competitor_result
                        )

                    if (
                        "main_company"
                        not in st.session_state
                    ):

                        st.error(
                            "Please analyze a website first."
                        )

                        st.stop()

                    comparison_data.insert(
                        0,
                        st.session_state[
                            "main_company"
                        ]
                    )

                    st.session_state[
                        "comparison_data"
                    ] = comparison_data

                   
                    comparison_report = (
                        generate_competitive_analysis(
                            comparison_data
                        )
                    )

                    st.session_state[
                        "comparison_report"
                    ] = comparison_report

                    st.session_state[
                        "competitive_analysis_generated"
                    ] = True

                    st.rerun()

        # ==========================
        # STEP 4 - SHOW REPORT
        # ==========================

        if "comparison_report" in st.session_state:

            st.divider()
    

            st.subheader(
                "🧠 AI Competitive Analysis"
            )

            st.markdown(
                st.session_state[
                    "comparison_report"
                ]
            )  

