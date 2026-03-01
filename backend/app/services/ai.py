import json
import re

from openai import AsyncOpenAI

from app.core.config import get_settings
from app.core.logging import get_logger

THEMES = ["boredom", "fear", "insecurity", "restlessness", "gossip", "silence_aversion"]

FALLBACK_KEYWORDS: dict[str, tuple[str, ...]] = {
    "boredom": ("bored", "empty", "numb", "meaningless", "dull"),
    "fear": ("afraid", "fear", "anxious", "scared", "panic"),
    "insecurity": ("not enough", "insecure", "worthless", "compare", "validation"),
    "restlessness": ("restless", "can't sit", "fidget", "uneasy", "agitated"),
    "gossip": ("gossip", "talking about", "judging", "rumors", "criticize"),
    "silence_aversion": ("need noise", "can't be silent", "avoid silence", "background sound", "always on"),
}

logger = get_logger(service="theme_detector")


class ThemeDetectorService:
    def __init__(self) -> None:
        settings = get_settings()
        self.settings = settings
        self.client = AsyncOpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None

    async def detect_themes(self, text: str) -> list[str]:
        if not text.strip():
            return []

        if self.settings.use_mock_ai or not self.client:
            return self._fallback_detect(text)

        prompt = (
            "You are a theme classifier for reflective journaling.\n"
            f"Allowed themes only: {', '.join(THEMES)}.\n"
            'Return strict JSON: {"themes": ["..."]}.'
        )
        try:
            response = await self.client.responses.create(
                model=self.settings.openai_model,
                temperature=0,
                input=[
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": text[:5000]},
                ],
            )
            parsed = self._parse_response(response.output_text)
            if parsed:
                return parsed
        except Exception as exc:  # noqa: BLE001
            logger.warning("openai_fallback_triggered", error=str(exc))
        return self._fallback_detect(text)

    def _parse_response(self, output_text: str | None) -> list[str]:
        if not output_text:
            return []
        try:
            payload = json.loads(output_text)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", output_text, re.DOTALL)
            if not match:
                return []
            payload = json.loads(match.group(0))
        raw_themes = payload.get("themes", [])
        return [theme for theme in raw_themes if theme in THEMES]

    def _fallback_detect(self, text: str) -> list[str]:
        text_lower = text.lower()
        matched: list[str] = []
        for theme, keywords in FALLBACK_KEYWORDS.items():
            if any(keyword in text_lower for keyword in keywords):
                matched.append(theme)
        return matched or ["restlessness"]

