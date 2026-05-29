from __future__ import annotations


def estimate_tokens(text: str) -> int:
    """Estimate tokens using a deterministic, provider-neutral heuristic."""
    if not text:
        return 0

    ascii_chars = sum(1 for char in text if ord(char) < 128)
    non_ascii_chars = len(text) - ascii_chars

    ascii_tokens = (ascii_chars + 3) // 4
    non_ascii_tokens = (non_ascii_chars + 1) // 2
    return max(1, ascii_tokens + non_ascii_tokens)

