# ---------------------------------------------------
# Application Configuration
#
# Stores:
# - HTTP headers
# - Global settings
# - Limits
# ---------------------------------------------------


from scraper.contact_extractor import extract_contact_info


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/137.0.0.0 Safari/537.36"
    )
}
