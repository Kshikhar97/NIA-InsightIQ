# ---------------------------------------------------
# Core Business Intelligence Engine
#
# Generates:
# - Website Analysis
# - Executive Summary
# - Business Insights
# - Knowledge Pack
# ---------------------------------------------------

from scraper.website_scraper import fetch_website_and_product_pages

from ai.gemini_client import call_gemini_with_fallback

from ai.prompts import (system_prompt, user_prompt_prefix, knowledge_pack_prompt)

import streamlit as st


#def summarize(url: str) -> str:

def summarize(url):
    website, contact_info, trust_flags = \
        fetch_website_and_product_pages(url)
    response = call_gemini_with_fallback([
    {
        "role": "system",
        "content": system_prompt
    },
    {
        "role": "user",
        "content":
            user_prompt_prefix
            + "\n\nEXTRACTED CONTACT INFO:\n"
            + f"Emails: {list(contact_info['emails'])}\n"
            + f"Phones: {list(contact_info['phones'])}\n"
            + f"Social Links: {list(contact_info['social_links'])}\n"
            + website
    }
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