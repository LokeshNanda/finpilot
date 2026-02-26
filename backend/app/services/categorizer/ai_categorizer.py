"""
Optional AI-powered categorizer using OpenAI.

Gracefully falls back to uncategorized if no API key is configured.
"""

import json
import logging
from typing import Any

from app.core.config import settings
from app.services.categorizer.rule_engine import categorize

logger = logging.getLogger(__name__)


def ai_categorize(description: str) -> tuple[str | None, str | None]:
    """
    Categorize transaction using AI if API key is available.

    Falls back to rule-based categorization if no OpenAI key.
    Returns (category, subcategory).
    """
    if not settings.OPENAI_API_KEY:
        logger.debug("No OpenAI API key - using rule engine only")
        return categorize(description)

    try:
        from openai import OpenAI

        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You categorize Indian bank transaction descriptions. "
                        "Return ONLY a JSON object: {\"category\": \"...\", \"subcategory\": \"...\"}. "
                        "Categories: income, emi, food, groceries, utilities, investment, "
                        "upi, atm, transfer, entertainment, transport. "
                        "Be concise."
                    ),
                },
                {"role": "user", "content": description},
            ],
            max_tokens=50,
        )
        text = response.choices[0].message.content or ""
        data = json.loads(text.strip().strip("`").replace("json\n", ""))
        return (data.get("category"), data.get("subcategory"))
    except Exception as e:
        logger.warning("AI categorization failed, using rules: %s", e)
        return categorize(description)
