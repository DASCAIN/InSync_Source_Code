import re


def option_body(letter: str, text: str) -> str:
    """Remove a matching MCQ label while preserving answer text such as A.length."""
    if not re.fullmatch(r'[a-zA-Z]', letter):
        return text
    prefix = rf'^\s*(?:{letter}\)\s*|(?:{letter}\.|\({letter}\))\s+)(?=\S)'
    return re.sub(prefix, '', text, count=1, flags=re.IGNORECASE)
