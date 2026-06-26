"""Internationalization helpers."""

from __future__ import annotations

from app.i18n.messages import MESSAGES


def normalize_lang(lang: str | None) -> str:
    if not lang:
        return "zh"
    lang = lang.lower().strip()
    return "en" if lang.startswith("en") else "zh"


def t(key: str, lang: str = "zh", **kwargs) -> str:
    lang = normalize_lang(lang)
    text = MESSAGES.get(lang, {}).get(key) or MESSAGES["zh"].get(key, key)
    if kwargs:
        try:
            return text.format(**kwargs)
        except (KeyError, IndexError):
            return text
    return text
