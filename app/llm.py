import time
from functools import lru_cache

from google import genai
from google.genai import errors, types
from groq import Groq

from app.config import settings

RETRYABLE = (429, 500, 503)


class QuotaError(Exception):
    pass


@lru_cache
def _gclient():
    return genai.Client(api_key=settings.gemini_api_key)


def _embed(texts):
    out = []
    for i in range(0, len(texts), 50):
        contents = [types.Content(parts=[types.Part(text=t)]) for t in texts[i:i + 50]]
        for attempt in range(4):
            try:
                r = _gclient().models.embed_content(
                    model=settings.embed_model, contents=contents,
                    config=types.EmbedContentConfig(output_dimensionality=768))
                break
            except errors.APIError as e:
                if e.code not in RETRYABLE:
                    raise
                if attempt == 3:
                    raise QuotaError("Embedding limit reached. Try again later.") from e
                time.sleep(20 * (attempt + 1))
        out.extend(e.values for e in r.embeddings)
    return out


def embed_documents(texts):
    return _embed([f"title: none | text: {t}" for t in texts])


def embed_query(text):
    return _embed([f"task: search result | query: {text}"])[0]


def _gemini(system, prompt):
    r = _gclient().models.generate_content(
        model=settings.gemini_model, contents=prompt,
        config=types.GenerateContentConfig(system_instruction=system, temperature=0.2))
    return r.text or "", settings.gemini_model, r.usage_metadata.total_token_count or 0


def _groq(system, prompt):
    r = Groq(api_key=settings.groq_api_key).chat.completions.create(
        model=settings.groq_model, temperature=0.2,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}])
    return r.choices[0].message.content or "", settings.groq_model, r.usage.total_tokens


def generate(system: str, prompt: str) -> tuple[str, str, int]:
    try:
        return _gemini(system, prompt)
    except errors.APIError as e:
        if e.code not in RETRYABLE:
            raise
    try:
        return _groq(system, prompt)
    except Exception as e:
        raise QuotaError("The free model limit is reached. Please try again later.") from e
