from ai.azure_client import client


def analyze_with_azure(text):

    text = text[:5000]

    documents = [text]

    result = {}

    try:

        sentiment = client.analyze_sentiment(documents)[0]

        result["sentiment"] = sentiment.sentiment

    except:
        result["sentiment"] = "Unknown"

    
    # -------------------------
    # Key Phrases
    # -------------------------

    try:

        phrases = client.extract_key_phrases(documents)[0]

        result["key_phrases"] = phrases.key_phrases[:15]

    except:

        result["key_phrases"] = []

    return result