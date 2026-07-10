from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# Loaded once at module level — same reasoning as spaCy in Module 4:
# initializing the analyzer is a fixed cost we don't want to repeat
# for every single comment.
analyzer = SentimentIntensityAnalyzer()


def classify_compound(compound: float) -> str:
    """
    Applies VADER's official documented thresholds to convert
    a compound score into a human-readable sentiment label.
    """
    if compound >= 0.05:
        return "positive"
    elif compound <= -0.05:
        return "negative"
    else:
        return "neutral"


def analyze_sentiment(comments: list[dict]) -> list[dict]:
    """
    Scores each comment's ORIGINAL text using VADER and attaches
    the sentiment scores + label to each comment dict.

    Adds these new keys to every comment:
        - "sentiment_scores": {"neg", "neu", "pos", "compound"}
        - "sentiment_label": "positive" | "neutral" | "negative"
    """
    for comment in comments:
        original_text = comment["text"]  # explicitly the RAW text, not cleaned
        scores = analyzer.polarity_scores(original_text)

        comment["sentiment_scores"] = scores
        comment["sentiment_label"] = classify_compound(scores["compound"])

    return comments


def aggregate_sentiment(comments: list[dict]) -> dict:
    """
    Aggregates per-comment sentiment labels into dashboard-ready
    percentages and an overall sentiment verdict for the whole video.
    """
    total = len(comments)

    if total == 0:
        # Defensive case: no comments to analyze (e.g. disabled comments)
        return {
            "total_comments": 0,
            "positive_percent": 0,
            "neutral_percent": 0,
            "negative_percent": 0,
            "overall_sentiment": "unknown"
        }

    counts = {"positive": 0, "neutral": 0, "negative": 0}
    for comment in comments:
        counts[comment["sentiment_label"]] += 1

    positive_percent = round((counts["positive"] / total) * 100, 1)
    neutral_percent = round((counts["neutral"] / total) * 100, 1)
    negative_percent = round((counts["negative"] / total) * 100, 1)

    # Overall sentiment = whichever label has the highest share
    overall_sentiment = max(counts, key=counts.get)

    return {
        "total_comments": total,
        "positive_percent": positive_percent,
        "neutral_percent": neutral_percent,
        "negative_percent": negative_percent,
        "overall_sentiment": overall_sentiment
    }