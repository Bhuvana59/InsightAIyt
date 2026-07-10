from keybert import KeyBERT

# Loaded once at module level — same reasoning as spaCy and VADER.
# KeyBERT internally loads the sentence-transformer embedding model,
# which is the expensive part; we don't want to reload it per request.
kw_model = KeyBERT(model="all-MiniLM-L6-v2")


def extract_keywords(comments: list[dict], top_n: int = 15) -> list[dict]:
    """
    Combines all cleaned comments into one document and extracts
    the top_n most semantically relevant keywords/phrases.

    Returns a list of dicts: [{"keyword": "...", "score": 0.63}, ...]
    sorted by relevance score, descending.
    """
    # Combine all clean_for_keywords text into one big document.
    # Filter out empty strings (can happen if a comment was ALL stopwords, per Module 4).
    combined_text = " ".join(
        comment["clean_for_keywords"]
        for comment in comments
        if comment["clean_for_keywords"].strip()
    )

    if not combined_text.strip():
        # Defensive case: every comment was empty after cleaning
        return []

    keywords = kw_model.extract_keywords(
        combined_text,
        keyphrase_ngram_range=(1, 2),   # extract both single words AND 2-word phrases
        stop_words=None,                # we already removed stopwords in Module 4 — avoid double-filtering
        use_mmr=True,                   # Maximal Marginal Relevance: reduces redundant/near-duplicate keywords
        diversity=0.5,                  # balances relevance vs. diversity (0=only relevance, 1=only diversity)
        top_n=top_n
    )

    return [
        {"keyword": kw, "score": round(score, 3)}
        for kw, score in keywords
    ]