"""
AI summarization using OpenAI GPT.
Falls back to a simple extractive summary if the API key is not set.
"""

import os

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

SYSTEM_PROMPT = (
    "You are a professional document summarizer. "
    "Given the text of a document, produce a clear and concise summary of 5-10 sentences. "
    "Focus on the main purpose, key points, and conclusions of the document. "
    "Write in a neutral, informative tone."
)


def summarize_text(text: str, filename: str = "") -> str:
    """
    Summarize the given text using OpenAI GPT-4o-mini.
    Falls back to extractive summary if no API key is configured.
    """
    if not text or not text.strip():
        return "No readable text could be extracted from this document."

    # Truncate to avoid token limits (~12,000 chars ≈ ~3,000 tokens)
    truncated = text[:12000]

    if OPENAI_API_KEY:
        return _openai_summarize(truncated, filename)
    else:
        return _fallback_summary(truncated, filename)


def _openai_summarize(text: str, filename: str) -> str:
    """Call OpenAI Chat Completions API."""
    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Document: {filename}\n\n{text}"}
            ],
            max_tokens=512,
            temperature=0.3,
        )
        return response.choices[0].message.content.strip()
    except ImportError:
        raise ImportError("OpenAI package not installed. Run: pip install openai")
    except Exception as e:
        return f"OpenAI summarization failed: {str(e)}"


def _fallback_summary(text: str, filename: str) -> str:
    """
    Simple extractive fallback: return the first ~5 sentences.
    Used when no OPENAI_API_KEY is set.
    """
    import re
    sentences = re.split(r'(?<=[.!?])\s+', text.replace('\n', ' '))
    sentences = [s.strip() for s in sentences if len(s.strip()) > 20][:6]
    if not sentences:
        return "Could not extract a meaningful summary from this document."
    note = " [Note: This is an extractive summary. Set OPENAI_API_KEY for AI-powered summaries.]"
    return " ".join(sentences) + note
