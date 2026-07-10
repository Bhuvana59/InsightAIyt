import requests
import json
import random

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:3b"


def select_representative_comments(comments: list[dict], target_count: int = 100) -> list[dict]:
    """
    Selects a stratified sample of comments by sentiment label,
    preferring higher like_count within each bucket.

    Requires comments to already have "sentiment_label" set
    (i.e. analyze_sentiment() must run before this function).
    """
    buckets = {"positive": [], "neutral": [], "negative": []}
    for comment in comments:
        buckets[comment["sentiment_label"]].append(comment)

    total = len(comments)
    if total == 0:
        return []

    sample = []
    for label, bucket in buckets.items():
        # Sort each bucket by like_count descending, so the most "endorsed"
        # comments in that sentiment category are prioritized in the sample.
        bucket_sorted = sorted(bucket, key=lambda c: c["like_count"], reverse=True)

        # Proportional share of target_count based on this bucket's real-world share
        proportion = len(bucket) / total
        bucket_target = round(proportion * target_count)

        sample.extend(bucket_sorted[:bucket_target])

    # Safety trim in case rounding pushed us slightly over target_count
    return sample[:target_count]


def build_prompt(sample_comments: list[dict], video_title: str) -> str:
    """
    Constructs the instruction prompt sent to Ollama, including
    the cleaned comment text and a strict JSON schema instruction.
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


def query_ollama(prompt: str) -> str:
    """
    Sends the prompt to the local Ollama API and returns the raw
    text response. Uses stream=False to get the full response at once
    rather than handling token-by-token streaming.
    """
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "format": "json"   # Ollama-native option: hints the model to output JSON
    }

    response = requests.post(OLLAMA_URL, json=payload, timeout=120)
    response.raise_for_status()

    result = response.json()
    return result.get("response", "")


def parse_ollama_response(raw_response: str) -> dict:
    """
    Attempts to parse the LLM's output as JSON. Falls back to a safe
    default structure if parsing fails, since local LLMs occasionally
    add stray text even when instructed not to.
    """
    try:
        parsed = json.loads(raw_response)

        # Validate expected keys exist; fill in defaults for any missing ones
        return {
            "summary": parsed.get("summary", "Summary unavailable."),
            "top_positive_points": parsed.get("top_positive_points", []),
            "top_negative_points": parsed.get("top_negative_points", []),
            "final_recommendation": parsed.get("final_recommendation", "Recommendation unavailable.")
        }

    except json.JSONDecodeError:
        print("Failed to parse Ollama JSON response:", raw_response[:200])
        return {
            "summary": "Unable to generate summary due to a processing error.",
            "top_positive_points": [],
            "top_negative_points": [],
            "final_recommendation": "Unable to generate recommendation."
        }


def generate_insights(comments: list[dict], video_title: str) -> dict:
    """
    Full pipeline for this module: sample comments -> build prompt
    -> query Ollama -> parse structured JSON result.
    """
    sample = select_representative_comments(comments, target_count=100)

    if not sample:
        return parse_ollama_response("")  # returns the safe fallback structure

    prompt = build_prompt(sample, video_title)
    raw_response = query_ollama(prompt)
    return parse_ollama_response(raw_response)