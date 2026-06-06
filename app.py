import os
import re
from dotenv import load_dotenv
import streamlit as st
from openai import OpenAI
from bs4 import BeautifulSoup
import requests
from urllib.parse import urljoin, urlparse
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, PageBreak)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from io import BytesIO
import whois
from datetime import datetime, timezone

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/137.0.0.0 Safari/537.36"
    )
}


# To fetch contact information before sending to AI

def extract_contact_info(soup):
    contacts = {
        "emails": set(),
        "phones": set(),
        "social_links": set()
    }

    # Extract Emails
    emails = re.findall(
        r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}',
        soup.get_text()
    )
    
    contacts["emails"].update(emails)
    # extract phone numbers
    raw_phones = re.findall(
        r'(?:\+\d{1,4}[\s\-]?)?(?:\(?\d{2,5}\)?[\s\-]?)?\d[\d\s\-\(\)]{7,}\d',
        soup.get_text()
    )

    phones = set()

    for p in raw_phones:

        p = p.strip()

        # Skip year ranges
        if re.match(r'^\d{4}\s*-\s*\d{4}$', p):
            continue

        digits_only = re.sub(r'\D', '', p)

        if 8 <= len(digits_only) <= 15:
            phones.add(p)

    contacts["phones"].update(phones)

    # Social Media Links
    social_domains = [
        "linkedin.com",
        "facebook.com",
        "instagram.com",
        "twitter.com",
        "x.com",
        "youtube.com",
        "tiktok.com",
        "pinterest.com"
    ]

    for a in soup.find_all("a", href=True):
        href = a["href"]

        for domain in social_domains:
            if domain in href:
                contacts["social_links"].add(href)

    return contacts


# To fetch data from the website
def fetch_website_and_product_pages(url: str):

    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()

    soup = BeautifulSoup(response.content, "html.parser")

    # Extract contact info
    contact_info = extract_contact_info(soup)

    title = soup.title.string if soup.title else "No Title Found"

    for tag in soup(["script", "style", "img", "input"]):
        tag.decompose()

    homepage_text = (
        soup.body.get_text(separator="\n", strip=True)
        if soup.body
        else ""
    )

    combined_content = (
        f"HOME PAGE\n\n{title}\n\n{homepage_text}"
    )

    # Trust Signals

    trust_flags = {
        "about": False,
        "contact": False,
        "privacy": False,
        "terms": False,
        "csr": False,
        "careers": False,
        "leadership": False,
        "locations": False
    }

    # Extract internal links

    business_links = []
    trust_links = []

    for a in soup.find_all("a", href=True):

        full_url = urljoin(url, a["href"])

        # Only same domain
        if urlparse(full_url).netloc != urlparse(url).netloc:
            continue

        lower_url = full_url.lower()
        link_text = a.get_text(strip=True).lower()

        # Trust Detection

        if "about" in lower_url or "about" in link_text:
            trust_flags["about"] = True

        if "contact" in lower_url or "contact" in link_text:
            trust_flags["contact"] = True

        privacy_keywords = [
            "privacy",
            "cookie",
            "cookies"
        ]

        if any(
            k in lower_url
            for k in privacy_keywords
        ) or any(
            k in link_text
            for k in privacy_keywords
        ):
            trust_flags["privacy"] = True

        terms_keywords = [
            "terms",
            "legal",
            "conditions",
            "agreement",
            "disclaimer",
            "policy"
        ]

        if any(
            k in lower_url
            for k in terms_keywords
        ) or any(
            k in link_text
            for k in terms_keywords
        ):
            trust_flags["terms"] = True

        csr_keywords = [
            "csr",
            "corporate social responsibility",
            "sustainability",
            "esg"
        ]

        if any(
            k in lower_url
            for k in csr_keywords
        ) or any(
            k in link_text
            for k in csr_keywords
        ):
            trust_flags["csr"] = True

        leadership_keywords = [
            "leadership",
            "management",
            "executive",
            "board"
        ]

        if any(
            k in lower_url
            for k in leadership_keywords
        ) or any(
            k in link_text
            for k in leadership_keywords
        ):
            trust_flags["leadership"] = True

        careers_keywords = [
            "career",
            "careers",
            "jobs",
            "join us"
        ]

        if any(
            k in lower_url
            for k in careers_keywords
        ) or any(
            k in link_text
            for k in careers_keywords
        ):
            trust_flags["careers"] = True

        location_keywords = [
            "location",
            "locations",
            "offices",
            "global presence"
        ]

        if any(
            k in lower_url
            for k in location_keywords
        ) or any(
            k in link_text
            for k in location_keywords
        ):
            trust_flags["locations"] = True   

        # Business pages
        if any(keyword in lower_url for keyword in [
            "product",
            "products",
            "service",
            "services",
            "solution",
            "solutions"
        ]):
            business_links.append(full_url)

        # Trust pages
        if any(keyword in lower_url for keyword in [
            "about",
            "contact",
            "privacy",
            "terms",
            "legal",
            "policy",
            "leadership",
            "company",
            "locations",
            "careers",
            "jobs",
            "staffing",
            "consulting",
            "technology",
            "solutions"
        ]):
            trust_links.append(full_url)

    # Combine both
    relevant_links = list(
        set(
            business_links +
            trust_links
        )
    )

    print("Relevant Links:")
    for link in relevant_links:
        print(link)

    # Limit pages
    relevant_links = relevant_links[:20]

    # Scrape product/service pages
    for link in relevant_links:

        try:
            page_response = requests.get(
                link,
                headers=headers,
                timeout=10
            )

            page_response.raise_for_status()

            page_soup = BeautifulSoup(
                page_response.content,
                "html.parser"
            )
            page_contacts = extract_contact_info(page_soup)

            contact_info["emails"].update(page_contacts["emails"])
            contact_info["phones"].update(page_contacts["phones"])
            contact_info["social_links"].update(page_contacts["social_links"])


            for tag in page_soup(["script", "style", "img", "input"]):
                tag.decompose()

            page_title = (
                page_soup.title.string
                if page_soup.title
                else link
            )

            page_text = (
                page_soup.body.get_text(
                    separator="\n",
                    strip=True
                )
                if page_soup.body
                else ""
            )

            combined_content += (
                f"\n\n{'='*50}\n"
                f"PAGE: {page_title}\n"
                f"URL: {link}\n\n"
                f"{page_text[:3000]}"
            )

        except Exception as e:
            print(f"Failed to scrape {link}: {e}")
    combined_content = f"""
    EXTRACTED CONTACT INFO

    Emails:
    {list(contact_info['emails'])}

    Phones:
    {list(contact_info['phones'])}

    Social Links:
    {list(contact_info['social_links'])}

    ==================================================

    """ + combined_content
    
    print("Trust Flags:", trust_flags)
    return (
    combined_content[:15000],
    contact_info,
    trust_flags
)
            

# To get the API key
load_dotenv()
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
google_api_key = os.getenv("GEMINI_API_KEY")
client = OpenAI(base_url=GEMINI_BASE_URL, api_key=google_api_key)
MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
]

def call_gemini_with_fallback(messages):

    models = [
        "gemini-2.5-flash",
        "gemini-2.5-flash-lite",
    ]

    last_error = None

    for model in models:

        try:

            response = client.chat.completions.create(
            model=model,
            messages=messages
        )

            print(f"Using model: {model}")

            return response

        except Exception as e:

            print(f"Failed model {model}: {e}")

            last_error = e

            if "429" in str(e):
                continue

            continue

    raise Exception(
        f"All Gemini fallback models failed.\n{last_error}"
    )

# Calling Gemini

system_prompt = """
You are an expert business analyst.

Analyze website content and provide a structured report.

If information is not available, write 'Not Found'.
"""

chat_system_prompt = """
You are an AI business analyst.

Answer questions ONLY using the website content provided.

If information is unavailable, say:

'This information was not found in the website.'

Do not make assumptions.

Output should look like a professional consulting report.

Bad:
- **AI Solutions:** Offers solutions...
- **Outcome-Focused Approach:** ...

Good:

AI Solutions
Offers solutions...

Outcome-Focused Approach
Emphasizes...
"""

user_prompt_prefix = """
Analyze the website content thoroughly.

First determine what type of website it is. Possible categories include:
- Company / Business
- E-commerce
- Blog
- News
- Educational
- Government
- Nonprofit
- Personal Portfolio
- Documentation
- Community / Forum
- Other

# Industry

Identify the primary industry or domain of the website.

Examples:
- Automotive
- Banking & Finance
- Insurance
- Healthcare
- Education
- Information Technology
- E-commerce
- Manufacturing
- Real Estate
- Travel & Hospitality
- Media & Entertainment
- Government
- Nonprofit
- Telecommunications
- Consulting
- Energy & Utilities
- Logistics & Supply Chain
- Other

Then generate a structured report tailored to the website type.

Include the following sections:

# Website Type
Identify the most likely category of the website.

# Industry
Identify the primary industry or business domain the website belongs to.

# Purpose
Explain the primary purpose and goals of the website.

# Target Audience
Who is this website intended for?

# Key Topics
List the main topics, products, services, categories, or content areas covered.

# Important Information
Summarize the most important information a visitor should know.

# Navigation Insights
Describe the major sections, pages, products, services, or resources discovered from the website content.

# Key Features
Highlight unique capabilities, offerings, strengths, or differentiators.

# Products and Services
If applicable, list products, services, plans, solutions, or offerings with short descriptions.
If not applicable, state "Not Applicable".

# Contact Information

- Contact information will be displayed separately by the application.
- Do not create a Contact Information section in your response.

# Business Insights
If this is a company/business website, provide:
- Value proposition
- Customer segments
- Competitive advantages

Otherwise state "Not Applicable".

# Content Insights
If this is a blog, news, educational, documentation, or content-focused website, provide:
- Main themes
- Content focus
- Noteworthy resources
-Do not display sections that are not relevant to the website type.

# Executive Summary
Provide a concise summary in 5-10 bullet points.

# Analysis Confidence
High / Medium / Low

Explain briefly how much information was available on the website.

Important:
- Be factual and avoid assumptions.
- Clearly indicate when information is not available.
- Use clean markdown formatting.
- Base the analysis only on the provided website content.
- Use markdown headings exactly as provided.
- Do not skip any section.
- If information is unavailable, write "Not Found".
- Only include sections that contain meaningful information.
- Do not create empty sections.
- Do not display sections that are not relevant to the website type.

Website Content:

"""

knowledge_pack_prompt = """
Create a BUSINESS KNOWLEDGE PACK.

Include exactly:

# Company Name

# Founded Year

# Headquarters

# Leadership

# Company Overview

# Industry

# Business Model

# Products and Services

# Target Customers

# Value Proposition

# Key Features

# Competitors

# Growth Opportunities

# Risks

# SWOT Analysis

# Investor Summary

# Frequently Asked Questions

Generate as much useful business intelligence as possible.

If information is unavailable write:
Not Found.
"""

risk_assessment_prompt = """
You are a senior business risk analyst.

Using the business knowledge pack and trust signals,
evaluate the website.

Return ONLY these sections:

# Executive Assessment

Provide a concise professional assessment.

# Strengths

List the strongest trust indicators.

# Concerns

List any concerns or missing signals.

# Recommendation

Provide a final recommendation regarding
the credibility of the website.
"""

# summarize the content
def summarize(url: str) -> str:
    website, contact_info, trust_flags = \
        fetch_website_and_product_pages(url)
    response = call_gemini_with_fallback([
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt_prefix + "\n\nEXTRACTED CONTACT INFO:\n" +
                f"Emails: {list(contact_info['emails'])}\n" +
                f"Phones: {list(contact_info['phones'])}\n" +
                f"Social Links: {list(contact_info['social_links'])}\n\n" + website}
                
            ])
    
    return (response.choices[0].message.content, contact_info, website,  trust_flags)

# For creating a knowledge pack
def generate_knowledge_pack(website_content):

    response = call_gemini_with_fallback([

            {
                "role": "system",
                "content": "You are a senior business strategist."
            },
            {
                "role": "user",
                "content":
                    knowledge_pack_prompt
                    + "\n\n"
                    + website_content
            }
        ])

    return response.choices[0].message.content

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

def chat_with_website(question):

    knowledge_pack = st.session_state["knowledge_pack"]

    lower_q = question.lower()

    if "competitor" in lower_q:
        return extract_section(
            knowledge_pack,
            "Competitors"
        )

    if "risk" in lower_q:
        return extract_section(
            knowledge_pack,
            "Risks"
        )

    if "growth" in lower_q:
        return extract_section(
            knowledge_pack,
            "Growth Opportunities"
        )

    if "swot" in lower_q:
        return extract_section(
            knowledge_pack,
            "SWOT Analysis"
        )

    lower_q = question.lower()

    if "founded" in lower_q:
        return extract_section(
            knowledge_pack,
            "Founded Year"
        )

    if "headquarters" in lower_q:
        return extract_section(
            knowledge_pack,
            "Headquarters"
        )

    if "ceo" in lower_q:
        return extract_section(
            knowledge_pack,
            "Leadership"
        )

    if "leadership" in lower_q:
        return extract_section(
            knowledge_pack,
            "Leadership"
        )

    return advanced_reasoning(question)

# For chatbot Q/A
def advanced_reasoning(question):

    try:

        knowledge_pack = st.session_state["knowledge_pack"]

        raw_content = st.session_state["raw_website_content"]

        response = call_gemini_with_fallback([

                {
                    "role": "system",
                    "content":
                    """
                    Answer using the provided business knowledge pack
                    and raw website content.

                    If the answer is not available,
                    clearly say so.
                    """
                },
                {
                    "role": "user",
                    "content":
                    f"""
BUSINESS KNOWLEDGE PACK

{knowledge_pack}

===================================

RAW WEBSITE CONTENT

{raw_content}

===================================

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

# Function to generate pdf report
def create_pdf(summary, contact_info):

    buffer = BytesIO()

    doc = SimpleDocTemplate(buffer)

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
    "CustomTitle",
    parent=styles["Title"],
    fontSize=24,
    spaceAfter=20
)

    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading1"],
        fontSize=16,
        spaceAfter=10
    )

    body_style = ParagraphStyle(
        "CustomBody",
        parent=styles["BodyText"],
        leading=18
    )

    story = []

    # Title
    story.append(Paragraph("Website Intelligence Report", title_style))
    story.append(
    Paragraph(
        "AI Website Intelligence Agent",
        title_style
    )
)

    story.append(
        Paragraph(
            "Business Intelligence Report",
            heading_style
        )
    )

    story.append(
        Paragraph(
            f"Generated for: {url}",
            body_style
        )
    )
    story.append(Spacer(1, 20))

    # Summary Section
    story.append(Paragraph("Analysis Report", styles["Heading1"]))
    story.append(Spacer(1, 10))
    summary = re.sub(
        r"\*\*(.*?)\*\*",
        r"\1",
        summary
    )

    summary = summary.replace("**", "")
    for line in summary.split("\n"):

        line = line.strip()

        if not line:
            continue

        if line.startswith("#"):

            heading = line.replace("#", "").strip()

            story.append(
                Paragraph(
                    heading,
                    styles["Heading2"]
                )
            )

        elif line.startswith("-"):

            bullet = line.lstrip("-").strip()

            story.append(
                Paragraph(
                    f"• {bullet}",
                    styles["BodyText"]
                )
            )

        else:

            story.append(
                Paragraph(
                    line,
                    styles["BodyText"]
                )
            )
    
    # Contact Information
    story.append(Spacer(1, 20))

    story.append(
        Paragraph("Contact Information", styles["Heading1"]))

    # Emails
    story.append(Paragraph("Emails", styles["Heading2"]))
    for email in contact_info["emails"]:
        story.append(Paragraph(email, styles["BodyText"]))

    # Phones
    story.append(Paragraph("Phone Numbers", styles["Heading2"]))
    for phone in contact_info["phones"]:
        story.append(Paragraph(phone, styles["BodyText"]))  

    # Social Links
    story.append(Paragraph("Social Links", styles["Heading2"]))
    for link in contact_info["social_links"]:
        story.append(Paragraph(link, styles["BodyText"]))  

    # Footer
    story.append(Spacer(1, 30))
    story.append(Paragraph("Generated by AI Website Intelligence Analyzer", styles["Italic"]))

    # Finish
    doc.build(story)

    buffer.seek(0)

    return buffer

# For Risk Assessment
def get_domain_info(url):

    try:

        domain = urlparse(url).netloc.replace(
            "www.",
            ""
        )
        print("Domain:", domain)
        domain_info = whois.whois(domain)
        print("DOMAIN INFO:", domain_info)

        creation_date = domain_info.creation_date
        print("Creation Date:", domain_info.creation_date)

        if isinstance(creation_date, list):
            creation_date = creation_date[0]

        if not creation_date:
            return None

        age_years = round(
            (
                datetime.now(timezone.utc) -
                creation_date
            ).days / 365,
            1
        )
        print(
        "DOMAIN INFO RETURNING:",
        {
            "registration_date":
            creation_date.strftime("%d %B %Y"),

            "age_years":
            age_years
        })

        expiration_date = domain_info.expiration_date

        if isinstance(expiration_date, list):
            expiration_date = expiration_date[0]

        return {

            "registration_date":
                creation_date.strftime(
                    "%d %B %Y"
                ),

            "age_years":
                age_years,

            "registrar":
                domain_info.registrar,

            "expiration_date":
                expiration_date.strftime(
                    "%d %B %Y"
                )
                if expiration_date
                else "Unknown"
        }

    except Exception:

        return None
    
def calculate_trust_score(
    url,
    website_content,
    contact_info,
    trust_flags
):

    score = 0

    positives = []
    risks = []

    # HTTPS
    if url.startswith("https://"):

        score += 10

        positives.append(
            "HTTPS Enabled"
        )

    else:

        risks.append(
            "Website does not use HTTPS"
        )

    # Email
    if contact_info["emails"]:

        score += 10

        positives.append(
            "Business Email Found"
        )

    else:

        risks.append(
            "No Email Found"
        )

    # Phone
    if contact_info["phones"]:

        score += 10

        positives.append(
            "Phone Number Found"
        )

    else:

        risks.append(
            "No Phone Number Found"
        )

    # Social Media
    if contact_info["social_links"]:

        score += 5

        positives.append(
            "Social Media Presence Found"
        )

    else:

        risks.append(
            "No Social Media Presence"
        )

    content = website_content.lower()

    # About
    if trust_flags["about"]:

        score += 10

        positives.append(
            "About Information Available"
        )

    else:

        risks.append(
            "No About Information Detected"
        )

    # Privacy
    if trust_flags["privacy"]:

        score += 10

        positives.append(
            "Privacy Policy Found"
        )

    else:

        risks.append(
            "Privacy Policy Missing"
        )

    # Terms
    if trust_flags["terms"]:

        score += 10

        positives.append(
            "Terms & Conditions Found"
        )

    else:

        risks.append(
            "Terms & Conditions Missing"
        )

    # Contact
    if trust_flags["contact"]:

        score += 10

        positives.append(
            "Contact Information Page Found"
        )

    else:

        risks.append(
            "Contact Page Missing"
        )

    # CSR

    if trust_flags["csr"]:

        score += 3

        positives.append(
            "Corporate Responsibility Information Found"
        )

    # Leadership

    if trust_flags["leadership"]:

        score += 5

        positives.append(
            "Leadership Information Available"
        )

    # Careers

    if trust_flags["careers"]:

        score += 3

        positives.append(
            "Careers Page Available"
        )

    # Locations

    if trust_flags["locations"]:

        score += 4

        positives.append(
            "Physical Locations Available"
        )    

    # Domain Info
    domain_info = get_domain_info(url)

    if domain_info:

        age = domain_info["age_years"]

        if age >= 10:

            score += 25

        elif age >= 5:

            score += 20

        elif age >= 2:

            score += 10

        else:

            score += 5

            risks.append(
                f"Recently Registered Domain ({age} years)"
            )

        positives.append(
            f"Domain Registered On "
            f"{domain_info['registration_date']} "
            f"({age} years old)"
        )

    else:

        risks.append(
            "Domain Registration Data Unavailable"
        )

    return {
        "score": min(score, 100),
        "positives": positives,
        "risks": risks,
        "domain_info": domain_info
    }


# For AI-based Risk Assessment
def generate_risk_assessment(
    summary,
    trust_data,
    website_content
):

    response = call_gemini_with_fallback([

        {
            "role": "system",
            "content":
            "You are a professional cyber risk analyst."
        },

        {
            "role": "user",
            "content":
            risk_assessment_prompt
            + "\n\nSUMMARY:\n"
            + summary
            + "\n\nTRUST DATA:\n"
            + str(trust_data)
            + "\n\nWEBSITE CONTENT:\n"
            + website_content[:8000]
        }
    ])

    return response.choices[0].message.content


# Streamlit APP
st.set_page_config(
    page_title="AI Website Intelligence Agent",
    page_icon="🤖",
    layout="wide"
)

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

.stApp {
    background: linear-gradient(
        135deg,
        #f8fbff 0%,
        #eef4ff 40%,
        #fdfdff 100%
    );
}

</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>

.stButton button {
    background-color: #2563EB;
    color: white;
    border-radius: 10px;
    font-weight: bold;
    padding: 10px 20px;
}

</style>
""", unsafe_allow_html=True)

st.markdown("""
# 🤖 AI Website Intelligence Agent

### Transform any website into actionable business intelligence

Analyze industries, extract contacts, discover products & services, and generate AI-powered reports.
""")

st.write("Enter a website URL to generate an AI-powered intelligence report.")

url = st.text_input("Enter Website URL")

# Analyze Button
if st.button("🔍 Analyze Website"):

    if not google_api_key:
        st.error(
            "Google API not found. Please set the GEMINI_API_KEY environment variable."
        )

    elif url:

        with st.spinner("Analyzing website and generating report..."):

            try:

                summary, contact_info, website_content, trust_flags = summarize(url)

                st.session_state["trust_flags"] = trust_flags

                trust_data = calculate_trust_score(
                url,
                website_content,
                contact_info,
                trust_flags
                )

                st.session_state["trust_data"] = trust_data

                knowledge_pack = generate_knowledge_pack(website_content)

                risk_assessment = generate_risk_assessment(
                    summary,
                    trust_data,
                    website_content
                )

                st.session_state[
                    "risk_assessment"
                ] = risk_assessment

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

    pdf_file = create_pdf(summary, contact_info)

    st.divider()

    tab1, tab2, tab3 = st.tabs(
        [
            "📊 Analysis Report",
            "📞 Contact Information",
            "🛡️ AI Risk Assessment"
        ]
    )

    # =====================
    # TAB 1
    # =====================

    with tab1:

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

        st.subheader("💡 Ask AI About This Website")

        suggestions = [
            "Who are the likely competitors?",
            "What growth opportunities exist?",
            "What business risks can be identified?",
            "Give me SWOT Analysis for this website",
            "Summarize this company for an investor.",
            "What products and services generate revenue?"
        ]

        for i, q in enumerate(suggestions):

            if st.button(q, key=f"suggestion_{i}"):

                answer = chat_with_website(q)

                st.session_state["selected_answer"] = answer
                st.session_state["selected_question"] = q

        st.divider()

        st.subheader("💬 Ask Your Own Question")

        custom_question = st.text_input(
            "Ask anything about this website",
            key="custom_question"
        )

        if st.button("Ask AI", key="ask_ai_button"):

            if custom_question:

                answer = chat_with_website(custom_question)

                st.session_state["selected_answer"] = answer
                st.session_state["selected_question"] = custom_question

        if "selected_answer" in st.session_state:

            st.divider()

            st.markdown(
                f"### ❓ {st.session_state['selected_question']}"
            )

            st.write(
                st.session_state["selected_answer"]
            )

    # =====================
    # TAB 2
    # =====================

    with tab2:

        st.subheader("Emails")

        if contact_info["emails"]:
            for email in contact_info["emails"]:
                st.info(email)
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

    # =====================
    # TAB 3
    # ===================== 
    with tab3:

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

        score = trust["score"]
        print("TRUST SCORE: ", score)

        if score >= 80:

            st.success(
                "🟢 Low Risk Website"
            )

        elif score >= 60:

            st.warning(
                "🟡 Medium Risk Website"
            )

        else:

            st.error(
                "🔴 High Risk Website"
            )
        
        risk_text = st.session_state[
        "risk_assessment"]

        st.markdown(risk_text)