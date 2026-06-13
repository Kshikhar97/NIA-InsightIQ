# ---------------------------------------------------
# Extract emails, phone numbers and social media links
# from website HTML content.
# ---------------------------------------------------

import re

def extract_contact_info(soup):
    contacts = {
        "emails": set(),
        "phones": set(),
        "social_links": set()
    }

    # Extract Emails
    emails = set(
        re.findall(
            r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}',
            soup.get_text()
        )
    )
    

    contacts["emails"].update(emails)
    for a in soup.find_all("a", href=True):

        href = a["href"]

        if href.startswith("mailto:"):

            email = href.replace("mailto:", "").strip()

            email = email.split("?")[0].strip()

            if re.match(r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$', email):
                emails.add(email)

                contacts["emails"].add(email)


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

        href = a["href"].strip().rstrip("/")

        href_lower = href.lower()

        # Skip security redirect URLs

        if (
            "urldefense.com" in href_lower
            or
            "proofpoint.com" in href_lower
        ):

            continue

        # Only keep actual social profiles

        if any(
            domain in href_lower
            
            for domain in social_domains):

            contacts["social_links"].add(href)
                

    return contacts