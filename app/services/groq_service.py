import json
from groq import Groq
from app.config import Config

# Created once at module level — same reasoning as every other
# client/model in this project (spaCy, VADER, KeyBERT).
client = Groq(api_key=Config.GROQ_API_KEY)

MODEL_NAME = "llama-3.1-8b-instant"


def select_representative_comments(comments: list[dict], target_count: int = 100) -> list[dict]:
    """
    UNCHANGED from the Ollama version. Stratified sampling by sentiment,
    preferring higher like_count within each bucket.
    Requires "sentiment_label" to already be set (Module 5 dependency).
    """
    buckets = {"positive": [], "neutral": [], "negative": []}
    for comment in comments:
        buckets[comment["sentiment_label"]].append(comment)

    total = len(comments)
    if total == 0:
        return []

    sample = []
    for label, bucket in buckets.items():
        bucket_sorted = sorted(bucket, key=lambda c: c["like_count"], reverse=True)
        proportion = len(bucket) / total
        bucket_target = round(proportion * target_count)
        sample.extend(bucket_sorted[:bucket_target])

    return sample[:target_count]


def build_prompt(sample_comments: list[dict], video_title: str) -> str:
    """
    UNCHANGED from the Ollama version. Same schema-constrained
    JSON instruction technique.
    """
    comments_block = "\n".join(
        f"- {c['clean_for_llm']}" for c in sample_comments if c["clean_for_llm"].strip()
    )

    prompt = f"""You are analyzing YouTube comments for the video titled "{video_title}".

Below is a representative sample of viewer comments:

{comments_block}

Based ONLY on these comments, respond with ONLY a valid JSON object (no other text, no markdown formatting, no explanation) in exactly this structure:

{{
  "summary": "A 3-4 sentence overall summary of what viewers think",
  "top_positive_points": ["point 1", "point 2", "point 3"],
  "top_negative_points": ["point 1", "point 2", "point 3"],
  "final_recommendation": "A 1-2 sentence verdict on whether this video is worth watching based on audience opinion"
}}
"""
    return prompt


def query_groq(prompt: str) -> str:
    """
    Sends the prompt to Groq's cloud API and returns the raw text response.
    This is the ONLY function that structurally differs from the Ollama version.
    """
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"},  # Groq's equivalent of Ollama's format="json"
        temperature=0.3,   # low temperature = more consistent, less "creative" output
        max_tokens=1000
    )

    return response.choices[0].message.content


def parse_groq_response(raw_response: str) -> dict:
    """
    UNCHANGED logic from the Ollama version — defensive parsing
    with safe fallback, since malformed output is still possible
    even with JSON mode enabled.
    """
    try:
        parsed = json.loads(raw_response)

        return {
            "summary": parsed.get("summary", "Summary unavailable."),
            "top_positive_points": parsed.get("top_positive_points", []),
            "top_negative_points": parsed.get("top_negative_points", []),
            "final_recommendation": parsed.get("final_recommendation", "Recommendation unavailable.")
        }

    except json.JSONDecodeError:
        print("Failed to parse Groq JSON response:", raw_response[:200])
        return {
            "summary": "Unable to generate summary due to a processing error.",
            "top_positive_points": [],
            "top_negative_points": [],
            "final_recommendation": "Unable to generate recommendation."
        }


def generate_insights(comments: list[dict], video_title: str) -> dict:
    """
    UNCHANGED orchestration logic — sample -> prompt -> query -> parse.
    Only the internal query_groq() call is new.
    """
    sample = select_representative_comments(comments, target_count=100)

    if not sample:
        return parse_groq_response("")

    prompt = build_prompt(sample, video_title)
    raw_response = query_groq(prompt)
    return parse_groq_response(raw_response)