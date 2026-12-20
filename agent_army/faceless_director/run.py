#!/usr/bin/env python3
"""Faceless Director agent - coordinates site-wide content and structural elements.

Responsibilities:
- WhatsApp number injection across all sites
- Cross-site optimization coordination
- Global asset validation
- Header and footer content consistency
"""

import json
import sys
import re
from pathlib import Path

FREELLLMAPI = "http://127.0.0.1:4789/v1"
SITES_DIR = Path("sites_workspace")


def find_whatsapp_buttons(directory):
    """Find all WhatsApp buttons across site files."""
    try:
        path = Path(directory)
        wa_buttons = []

        for html_file in path.rglob("*.html"):
            try:
                with open(html_file, 'rb') as f:
                    content = f.read().decode('utf-8', errors='replace')

                # Find WhatsApp buttons
                wa_pattern = r'<a\s+class="btn\s+wa"[^>]*>'
                matches = re.findall(wa_pattern, content, re.IGNORECASE)

                for match in matches:
                    wa_buttons.append({
                        'file': str(html_file.relative_to(path)),
                        'content': match
                    })

            except Exception:
                pass

        return wa_buttons

    except Exception as e:
        print(f"[faceless_director] Error finding WhatsApp buttons: {e}")
        return []


def inject_whatsapp_numbers(sites_dir, phone_number):
    """Inject WhatsApp number into all site buttons."""
    try:
        path = Path(sites_dir)
        injected = 0

        for html_file in path.rglob("*.html"):
            try:
                with open(html_file, 'rb') as f:
                    content = f.read().decode('utf-8', errors='replace')

                # Find empty/placeholder WhatsApp buttons
                # Pattern: wa button with no text or 'xxx' or empty
                wa_empty_pattern = r'<a\s+class="btn\s+wa"[^>]*>\s*(?:xxx|<\/a>|<\s*\/a>)'

                if re.search(wa_empty_pattern, content, re.IGNORECASE):
                    # Replace with working number
                    new_href = f'href="https://wa.me/{phone_number}"'
                    new_text = f'{phone_number}'

                    # Replace the entire button anchor tag
                    wa_button_pattern = r'<a\s+class="btn\s+wa"[^>]*>.*?<\/a>'
                    replacement = f'<a class="btn wa" {new_href} target="_blank" rel="noopener noreferrer">{new_text}</a>'

                    new_content = re.sub(wa_button_pattern, replacement, content, flags=re.IGNORECASE | re.DOTALL)

                    if new_content != content:
                        with open(html_file, 'w', encoding='utf-8') as f:
                            f.write(new_content)
                        injected += 1
                        print(f"[faceless_director] ✓ Injected WhatsApp number into {html_file.name}")

            except Exception as e:
                print(f"[faceless_director] Error injecting into {html_file.name}: {e}")

        return injected

    except Exception as e:
        print(f"[faceless_director] Error in batch injection: {e}")
        return 0


def validate_header_consistency(directory):
    """Validate header structure consistency across sites."""
    try:
        path = Path(directory)
        issues = []

        for html_file in path.rglob("*.html"):
            try:
                with open(html_file, 'rb') as f:
                    content = f.read().decode('utf-8', errors='replace')

                # Check for expected header elements
                header_checks = {
                    'logo': '<img' in content or 'logo' in content.lower(),
                    'navigation': 'nav' in content.lower() or 'menu' in content.lower(),
                    'whatsapp': 'btn wa' in content,
                    'currency': '₼' in content or 'manat' in content.lower(),
                }

                missing = [k for k, v in header_checks.items() if not v]
                if missing:
                    issues.append(f"{html_file.name}: missing {', '.join(missing)}")

                # Check UTF-8 encoding
                content.encode('utf-8')  # Will raise if invalid

            except Exception as e:
                issues.append(f"Error checking {html_file.name}: {str(e)[:50]}")

        if issues:
            print(f"[faceless_director] Header consistency issues:")
            for issue in issues[:5]:
                print(f"  - {issue}")

        return issues

    except Exception as e:
        print(f"[faceless_director] Error validating headers: {e}")
        return [f"Validation error: {str(e)[:50]}"]


def main():
    if len(sys.argv) < 2:
        print("Usage: python run.py <inject-whatsapp|validate-headers> [phone_number]")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "inject-whatsapp":
        if len(sys.argv) < 3:
            print("Error: <phone_number> required")
            sys.exit(1)
        number = sys.argv[2]
        injected = inject_whatsapp_numbers("sites_workspace", number)
        print(f"[faceless_director] Total buttons injected: {injected}")

    elif cmd == "validate-headers":
        validate_header_consistency("sites_workspace")

    else:
        print(f"[faceless_director] Unknown command: {cmd}")
        print("Available: inject-whatsapp, validate-headers")


if __name__ == "__main__":
    main()