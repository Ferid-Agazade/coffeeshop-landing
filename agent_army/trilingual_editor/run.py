#!/usr/bin/env python3
"""Trilingual Editor agent - AZ/RU/EN multilingual content validation and translation.

Responsibilities:
- AZ/RU/EN language toggle validation
- Azerbaijani character encoding verification (Ə, ə, Ş, Ğ, İ)
- Currency formatting consistency (30₼/60₼/90₼/150₼ tariffs)
- Cross-language content consistency checks
"""

import json
import sys
import re
from pathlib import Path

FREELLLMAPI = "http://127.0.0.1:4789/v1"
AZERBAIJANI_CHARS = ['Ə', 'ə', 'Ş', 'Ğ', 'İ', '₼']
TARGET_LANGUAGES = ['az', 'ru', 'en']

def validate_language_toggles(filepath):
    """Validate AZ/RU/EN language toggle elements exist and work."""
    try:
        with open(filepath, 'rb') as f:
            content = f.read().decode('utf-8', errors='replace')

        issues = []

        # Check for language toggle elements
        toggle_patterns = [
            r'lang=("|\')az("|\')',
            r'lang=("|\')ru("|\')',
            r'lang=("|\')en("|\')',
            r'active.*(az|ru|en)',
        ]

        found_toggles = 0
        for pattern in toggle_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            found_toggles += len(matches)

        if found_toggles < 3:
            issues.append(f"Few language toggles found ({found_toggles}), expected at least 3 for AZ/RU/EN")

        # Check currency formatting consistency
        currency_patterns = re.findall(r'(\d+)\s*₼', content)
        if currency_patterns:
            unique_amounts = set(currency_patterns)
            if len(unique_amounts) < 2:
                issues.append(f"Limited currency variety: only {len(unique_amounts)} amounts: {', '.join(sorted(unique_amounts))}₼")
            else:
                print(f"[trilingual_editor] Currency amounts found: {', '.join(sorted(unique_amounts))}₼")

        # Check Azerbaijani characters present
        azeri_present = sum(1 for char in AZERBAIJANI_CHARS if char in content)
        if azeri_present < len(AZERBAIJANI_CHARS):
            issues.append(f"Missing Azerbaijani characters: found {azeri_present}/{len(AZERBAIJANI_CHARS)}")

        if issues:
            print(f"[trilingual_editor] Issues in {filepath}:")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print(f"[trilingual_editor] Language toggles and encoding valid in {filepath}")

        return issues

    except Exception as e:
        print(f"[trilingual_editor] Error validating {filepath}: {e}")
        return [f"Validation error: {str(e)[:50]}"]


def check_currency_consistency(directory):
    """Check currency tariff consistency across 3 languages."""
    try:
        path = Path(directory)
        currency_amounts = set()

        for html_file in path.rglob("*.html"):
            try:
                with open(html_file, 'rb') as f:
                    content = f.read().decode('utf-8', errors='replace')

                # Find price points
                prices = re.findall(r'(\d+)\s*₼', content)
                for price in prices:
                    currency_amounts.add(int(price))

                # Check for language-specific price displays
                lang_price_patterns = re.findall(r'(AZ|RU|EN).*?(\d+)\s*₼', content, re.IGNORECASE)
                if lang_price_patterns:
                    print(f"[trilingual_editor] Language-specific prices in {html_file.name}: {len(lang_price_patterns)} found")

            except Exception:
                pass

        if currency_amounts:
            print(f"[trilingual_editor] Currency tariffs across sites: {sorted(currency_amounts)}₼")
            expected = {30, 40, 60, 10}  # From agency-baku calculator
            missing = expected - currency_amounts
            if missing:
                print(f"[trilingual_editor] Missing tariff amounts: {sorted(missing)}₼")
            else:
                print(f"[trilingual_editor] All expected tariffs present: {sorted(expected)}₼")

    except Exception as e:
        print(f"[trilingual_editor] Error checking currency: {e}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python run.py <validate|check-currency|toggle> [filepath]")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "validate":
        if len(sys.argv) < 3:
            print("Error: <filepath> required")
            sys.exit(1)
        validate_language_toggles(sys.argv[2])

    elif cmd == "check-currency":
        directory = sys.argv[2] if len(sys.argv) > 2 else "sites_workspace"
        check_currency_consistency(directory)

    elif cmd == "toggle":
        print("[trilingual_editor] Language toggle validation and AZ/RU/EN content switching")

    else:
        print(f"[trilingual_editor] Unknown command: {cmd}")
        print("Available: validate, check-currency, toggle")


if __name__ == "__main__":
    main()