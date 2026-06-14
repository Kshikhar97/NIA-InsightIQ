# ---------------------------------------------------
# Scrape homepage and important business pages.
#
# Also discovers:
# - Services
# - Products
# - About pages
# - Contact pages
# - Trust signals
#
# Returns:
# website_content
# contact_info
# trust_flags
# ---------------------------------------------------

import requests

from bs4 import BeautifulSoup

from urllib.parse import (urljoin, urlparse)

from scraper.contact_extractor import (extract_contact_info)

from utils.config import HEADERS

import streamlit as st


# To fetch data from the website
#def fetch_website_and_product_pages(url: str):

def fetch_website_and_product_pages(url):

    session = requests.Session()
    session.headers.update(HEADERS)

    try:

        response = session.get(
            url,
            timeout=15,
            allow_redirects=True
        )

        if response.status_code == 403:
            raise Exception(
                f"Website blocked scraping ({url})"
            )

        response.raise_for_status()

    except requests.exceptions.RequestException as e:

        raise Exception(
            f"Failed to access website: {str(e)}"
        )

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

        about_keywords = [
            "about",
            "about-us",
            "company",
            "who-we-are",
            "our-story",
            "brand",
            "group"
        ]

        if any(
            k in lower_url
            for k in about_keywords
        ):
            trust_flags["about"] = True


        contact_keywords = [
            "contact",
            "support",
            "help",
            "customer-care",
            "reach-us",
            "get-in-touch"
        ]

        if any(
            k in lower_url
            for k in contact_keywords
        ):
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
    relevant_links = relevant_links[:10]

    # Scrape product/service pages
    for link in relevant_links:

        try:
            page_response = requests.get(
                link,
                headers=HEADERS,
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
    combined_content[:12000],
    contact_info,
    trust_flags
)