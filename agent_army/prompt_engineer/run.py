#!/usr/bin/env python3
"""Prompt Engineer agent - optimizes and engineers prompts for FreeLLMAPI.

Responsibilities:
- Prompt optimization and quality enhancement
- AI cliché avoidance (per CLAUDE.md 80/20 anti-AI filter)
- Human language quality assurance
- Azerbaijani language prompt validation
"""

import json
import sys
import requests
from pathlib import Path

FREELLLMAPI = "http://127.0.0.1:4789/v1"

# CLAUDE.md 80/20 anti-AI filter forbidden patterns
FORBIDDEN_PATTERNS = [
    "не просто",  # "not just X, but Y" construction
    "тройка",     # triple adjectives
    "—",          # long dash instead of comma (though - is ok)
    "ключевой",   # marker word
    "погрузиться", # marker word
    "уникальный", # marker word
    "бесшовный",  # marker word
    "crafted with intent",  # AI marker
    "elevate",      # AI marker word
    "дежурные выводы",  # routine conclusions
]

FORBIDDEN_PREFIX_PATTERNS = [
    "**",  # bold lists **Term:** text
]

FORBIDDEN_SUBSTITUTION_PATTERNS = [
    "AZN",  # prefer numbers over currency names in some contexts
]


def validate_prompt_quality(text):
    """Validate text quality per CLAUDE.md anti-AI filter rules."""
    issues = []

    # Check for forbidden patterns
    for pattern in FORBIDDEN_PATTERNS:
        if pattern in text:
            issues.append(f"Forbidden pattern found: '{pattern}'")

    # Check for bold list pattern **Term:** text
    import re
    bold_list_pattern = r'\*\*.+:\*\*'
    matches = re.findall(bold_list_pattern, text)
    if matches:
        issues.append(f"Bold list pattern found: {matches}")

    # Check for adjective triples (3+ adjectives in a row)
    # Simple heuristic: look for multiple adjectives before a noun
    adj_pattern = r'\b\w+\s+\w+\s+\w+\b'
    # This is a basic check - real implementation would be more sophisticated
    words = text.split()
    adj_count = 0
    for i, word in enumerate(words):
        # Skip Azerbaijani proper nouns and technical terms
        if word.lower() in ['ə', 'ə', 'sə', '']:
            continue
        adj_count += 1
        if adj_count >= 3:
            issues.append(f"Potential adjective triple at position {i}")
            break

    return issues


def check_azerbaijani_prompts(text):
    """Check that Azerbaijani prompts use proper language without clichés."""
    issues = []

    # Check for proper use of Azerbaijani characters
    azerbaijani_chars = ['Ə', 'ə', 'Ş', 'Ğ', 'İ']
    for char in azerbaijani_chars:
        if char not in text and any(c for c in [char] if c in text):
            # Character should be present if discussing Azerbaijani content
            pass  # Character presence is good, not an issue if absent

    # Avoid Russian/English clichés mixed with Azerbaijani
    mixed_markers = ['уникальный опыт', 'бесшовный переход', 'crafted with intent']
    for marker in mixed_markers:
        if marker in text:
            issues.append(f"AI cliché marker found (mixed language): '{marker}'")

    return issues


def main():
    if len(sys.argv) < 2:
        print("Usage: python run.py <validate|optimize> <text_or_file>")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "validate":
        if len(sys.argv) < 3:
            print("Error: <text_or_file> required")
            sys.exit(1)

        input_text = sys.argv[2]

        print(f"[prompt_engineer] Validating prompt quality...")

        issues = validate_prompt_quality(input_text)

        if issues:
            print(f"[prompt_engineer] Found {len(issues)} quality issues:")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print("[prompt_engineer] Prompt quality OK - no CLAUDE.md violations detected")

        # Also check Azerbaijani-specific aspects
        az_issues = check_azerbaijani_prompts(input_text)
        if az_issues:
            print(f"[prompt_engineer] Azerbaijani-specific issues:")
            for issue in az_issues:
                print(f"  - {issue}")

    elif cmd == "optimize":
        if len(sys.argv) < 3:
            print("Error: <text_or_file> required")
            sys.exit(1)

        input_path = sys.argv[2]

        if os.path.isfile(input_text):
            with open(input_path, 'r', encoding='utf-8', errors='replace') as f:
                text = f.read()
        else:
            text = input_text

        print(f"[prompt_engineer] Optimizing prompt from {input_path}...")

        # Remove known clichés and replace with concrete language
        optimized = text

        # Replace forbidden patterns with concrete alternatives
        replacements = {
            "не просто X, а Y": "X с конкретными особенностями, например: цены начинаются от 30₼",
            "тройки прилагательных": "2-3 характеристики: цены 30₼, 60₼, 90₼",
            "жирные списки **Термин:** текст": "конкретные пункты: цена 30₼, доставка AZN",
            "ключевой": "главный",
            "погрузиться": "протестировать",
            "уникальный": "специфический для Baku",
            "бесшовный": "гладкий",
            "crafted with intent": "с намерением",
            "elevate": "улучшить",
            "дежурные выводы": "результаты проверки",
        }

        for forbidden, replacement in replacements.items():
            optimized = optimized.replace(forbidden, replacement)

        # Write optimized version
        output_path = Path(input_path).with_name(Path(input_path).stem + "_optimized" + Path(input_path).suffix)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(optimized)

        print(f"[prompt_engineer] Optimized prompt written to {output_path}")
        print(f"[prompt_engineer] Original issues removed, concrete language added")

    else:
        print(f"[prompt_engineer] Unknown command: {cmd}")
        print("Available: validate, optimize")

if __name__ == "__main__":
    main()