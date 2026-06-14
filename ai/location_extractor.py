# ---------------------------------------------------
# Location Extractor
#
# Uses:
# - Gemini to extract physical location addresses from the website
# ---------------------------------------------------


from ai.gemini_client import call_gemini_with_fallback


def extract_business_locations(website_content):

    prompt = f"""
You are a business intelligence analyst specializing in corporate geographic footprint analysis.

Your task is to identify and extract the company's physical presence and operating regions from the website content.

Extract:

1. Headquarters
2. Office Locations
3. Branch Locations
4. Delivery Centers
5. Global Offices
6. Countries Served
7. Regions Served
8. Global Presence

Important Rules:

* Extract only real company locations.
* Ignore IP addresses.
* Ignore URLs.
* Ignore email addresses.
* Ignore privacy policies.
* Ignore cookie notices.
* Ignore legal disclaimers.
* Ignore postal addresses unrelated to company operations.
* Ignore customer addresses and user-submitted addresses.

If a precise address is unavailable, provide the city, state, country, office name, region, or geographic presence mentioned.

Return STRICT markdown.

Format exactly like this:

## Headquarters

* Chennai, India

## Offices

* Bangalore, India
* Mumbai, India

## Countries Served

* India
* Nepal
* Sri Lanka

Rules for Output:

* Use bullet points only.

* Do not write paragraphs.

* Do not repeat company names.

* Do not repeat country names multiple times.

* Remove duplicate locations.

* Only include sections where information exists.

* Do not create empty sections.

* If no geographic information is found anywhere, return exactly:

* No business locations identified.

Example:

## Headquarters

* California, USA

## Offices

* Bangalore, India
* London, United Kingdom

## Countries Served

* India
* United Kingdom
* United States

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