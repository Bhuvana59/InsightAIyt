import re
import spacy

# Load the spaCy model once at import time, not per-function-call.
# Loading a language model is expensive (disk I/O + initialization),
# so doing it once and reusing it across all 500 comments is critical for speed.
nlp = spacy.load("en_core_web_sm")


def _remove_noise(text: str) -> str:
    """
    Strips out URLs, HTML entities, and excessive whitespace/punctuation
    that add no value to either keyword extraction or LLM prompts.
    This is shared by both cleaning levels below.
    """
    text = re.sub(r"http\S+|www\.\S+", "", text)          # remove URLs
    text = re.sub(r"&\w+;", "", text)                       # remove leftover HTML entities e.g. &amp;
    text = re.sub(r"@\w+", "", text)                        # remove @mentions
    text = re.sub(r"[^\w\s.,!?']", "", text)                # remove emojis/special symbols, keep basic punctuation
    text = re.sub(r"\s+", " ", text).strip()                # collapse multiple spaces/newlines into one
    return text


def clean_for_llm(text: str) -> str:
    """
    Light cleaning: removes noise but preserves full sentence structure.
    Used for KeyBERT context AND Ollama prompts — LLMs understand
    grammatical sentences far better than fragmented word lists.
    """
    text = _remove_noise(text)
    return text


def clean_for_keywords(text: str) -> str:
    """
    Aggressive cleaning: lemmatized, stopwords and punctuation removed.
    Used for KeyBERT, since keyword extraction benefits from
    reducing words to their base form and stripping low-signal words.
    """
    text = _remove_noise(text)
    doc = nlp(text)

    tokens = [
        token.lemma_.lower()
        for token in doc
        if not token.is_stop            # skip common words like "the", "is"
        and not token.is_punct          # skip punctuation tokens
        and not token.is_space          # skip whitespace tokens
        and len(token.lemma_) > 2       # skip very short/meaningless tokens like "ok", "hi" edge noise
    ]

    return " ".join(tokens)


def preprocess_comments(comments: list[dict]) -> list[dict]:
    """
    Takes the raw comment list (from youtube_utils) and adds two new
    cleaned fields to each comment dict, WITHOUT modifying the original text.

    Input: [{"text": "...", "author": "...", ...}, ...]
    Output: same list, each dict gains:
        - "clean_for_llm": lightly cleaned version
        - "clean_for_keywords": aggressively cleaned version
    """
    for comment in comments:
        original = comment["text"]
        comment["clean_for_llm"] = clean_for_llm(original)
        comment["clean_for_keywords"] = clean_for_keywords(original)

    return comments