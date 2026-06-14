# ---------------------------------------------------
# Competitive Intelligence Module
#
# Features:
# - Competitor discovery
# - Competitor website analysis
# - Market comparison
# - Competitive positioning
# ---------------------------------------------------

import json

from urllib.parse import urlparse

from ai.gemini_client import (call_gemini_with_fallback)

from ai.prompts import (competitor_prompt, comparison_prompt)

from ai.business_analysis import (summarize)

from risk.trust_analysis import (calculate_trust_score)

from utils.text_parser import extract_section

from ai.business_analysis import generate_knowledge_pack

import streamlit as st


def discover_competitors(knowledge_pack):

    response = call_gemini_with_fallback([

        {
            "role": "system",
            "content":
            "You are a market intelligence analyst."
        },

        {
            "role": "user",
            "content":
            competitor_prompt
            + "\n\n"
            + knowledge_pack
        }
    ])

    result = response.choices[0].message.content

    # For Debugging
    #print("RAW COMPETITOR RESPONSE:")
    #print(result)

    try:

        competitors = json.loads(result)

        return competitors

    except Exception as e:

        print("JSON ERROR:", e)

        return []

def discover_competitors_fallback(
    company_name,
    industry
):

    response = call_gemini_with_fallback([

        {
            "role": "system",
            "content":
            "You are a market intelligence analyst."
        },

        {
            "role": "user",
            "content": f"""

Generate 5 competitors for this company.

Company:
{company_name}

Industry:
{industry}

Return ONLY valid JSON.

Example:

[
    {{
        "name":"Competitor 1",
        "website":"https://example.com",
        "reason":"Operates in the same market"
    }}
]

"""
        }
    ])

    result = response.choices[0].message.content

    try:

        return json.loads(result)

    except:

        return []


# For Competitor Analysis

def analyze_competitor(url):

    try:

        summary, contact_info, website_content, trust_flags = summarize(url)

        knowledge_pack = generate_knowledge_pack(website_content)
     

        trust_data = calculate_trust_score(
            url,
            website_content,
            contact_info,
            trust_flags
        )

        # For checking purpose
        #print("\n===================")
        #print("COMPETITOR SUMMARY")
        #print("===================")
        #print(summary[:3000])


        company_name = extract_section(
            knowledge_pack,
            "Company Name"
        )
        if not company_name or company_name == "Not Found":
            company_name = urlparse(url).netloc

        industry = extract_section(
            knowledge_pack,
            "Industry"
        )

        website_type = extract_section(
            summary,
            "Website Type"
        )

        # For debugging only
        #print("\nCOMPETITOR RESULT")
        #print("Company:", company_name)
        #print("Trust Score:", trust_data["score"])
        #print("Domain Info:", trust_data["domain_info"])


        
        return {

            "url": url,

            "company_name": company_name,

            "industry": industry,

            "website_type": website_type,

            "knowledge_pack": knowledge_pack,

            "summary": summary,

            "trust_score": trust_data["score"],

            "domain_info": trust_data["domain_info"]
        }

    except Exception as e:

        return {
            "company_name": url,
            "url": url,
            "summary": "Analysis Failed",
            "trust_score": 0,
            "domain_info": {},
            "error": str(e)
        }


# Generating compartive analysis
def generate_competitive_analysis(company_data):

    compact_data = []

    for company in company_data:

        compact_data.append({

        "company_name":
        company.get("company_name"),

        "industry":
        company.get("industry"),

        "website_type":
        company.get("website_type"),

        "trust_score":
        company.get("trust_score"),

        "domain_age":
        company.get("domain_info", {}).get(
            "age_years"
        ),

        "summary":
        company.get("summary", "")[:2000]

    })

    response = call_gemini_with_fallback([

        {
            "role": "system",
            "content":
            "You are a competitive intelligence analyst."
        },

        {
            "role": "user",
            "content":
            comparison_prompt
            + "\n\n"
            + str(compact_data)
        }
    ])

    report = response.choices[0].message.content

    for tag in [
        "<br>",
        "<br/>",
        "<br />"
    ]:
        report = report.replace(tag, "\n")

    return report