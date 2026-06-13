# ---------------------------------------------------
# Trust & Risk Scoring Engine
#
# Calculates:
# - Domain trust
# - Contact transparency
# - Website credibility
# - Corporate indicators
# ---------------------------------------------------

import whois

from datetime import (datetime, timezone)

from urllib.parse import urlparse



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