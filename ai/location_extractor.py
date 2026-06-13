# ---------------------------------------------------
# Location Extractor
#
# Uses:
# - Gemini to extract physical location addresses from the website
# ---------------------------------------------------


from ai.gemini_client import call_gemini_with_fallback


def extract_business_locations(website_content):

    prompt = f"""
You are a business intelligence analyst.

Extract all geographic presence information about the company.

Include:

# Headquarters

# Office Locations

# Global Offices

# Delivery Centers

# Branch Locations

# Countries Served

# Regions Served

# Global Presence

Rules:

- Extract only real company locations.
- Ignore IP addresses.
- Ignore browser addresses.
- Ignore privacy policies.
- Ignore cookie policies.
- Ignore legal disclaimers.
- Ignore email addresses.
- Ignore URLs.
- Ignore mailing list addresses.

If exact street addresses are unavailable,
extract cities, states, countries, regions,
office names or geographic presence.

Format exactly as:

Extract:

## Headquarters
## Offices
## Countries Served

Rules:

If exact address unavailable:

Provide:

Office Name
Country

Example:

Headquarters:
Acme Corp - California, USA

Offices:
Acme India - Bangalore, India
Acme UK - London, UK

Countries Served:
USA
India
UK

Never return empty sections.

Website Content:

{website_content[:15000]}
"""
    
    response = call_gemini_with_fallback(
    [
        {
            "role": "system",
            "content": "You extract business locations."
        },
        {
            "role": "user",
            "content": prompt
        }
    ]
)

    result = response.choices[0].message.content.strip()

    if not result:

        return """
    Headquarters

    Information unavailable

    Countries Served

    Could not determine
    """

    return result