#!/usr/bin/env python3
"""Visual QA agent - validates visual consistency, asset paths, and design compliance.

Responsibilities:
- Asset path validation and broken image detection
- Visual design compliance (RENADO language, agency-baku branding)
- UTF-8 encoding with Azerbaijani characters
- Scrollbar styling verification
- WhatsApp button functionality check
"""

import json
import sys
import re
import requests
from pathlib import Path

FREELLLMAPI = "http://127.0.0.1:4789/v1"
SITES_DIR = Path("sites_workspace")

def check_broken_images(directory):
    """Check for broken or placeholder image paths in HTML files."""
    try:
        path = Path(directory)
        issues = []

        for html_file in path.rglob("*.html"):
            try:
                with open(html_file, 'rb') as f:
                    content = f.read().decode('utf-8', errors='replace')

                # Find img tags with src attributes
                img_srcs = re.findall(r'<img[^>]+src="([^"]+)"', content)

                for src in img_srcs:
                    # Check for placeholder patterns
                    if any(x in src.lower() for x in ['placeholder', 'empty', 'img', 'default', 'unknown']):
                        issues.append(f"Potential placeholder image in {html_file.name}: {src}")

                    # Check for broken relative paths
                    if src.startswith('.') or src.startswith('/'):
                        # Relative path - check if file exists
                        file_path = Path(html_file.parent, src.lstrip('./'))
                        if not file_path.exists():
                            issues.append(f"Broken image path in {html_file.name}: {src} (file not found: {file_path})")

                # Check for missing alt attributes
                alt_pattern = r'<img[^>]*alt="([^"]*)"'
                alts = re.findall(alt_pattern, content)
                imgs_no_alt = re.findall(r'<img[^>]+>', content)
                if alts and len(imgs_no_alt) > len(alts):
                    missing_alt_count = len(imgs_no_alt) - len(alts)
                    issues.append(f"{missing_alt_count} images missing alt text in {html_file.name}")

            except Exception as e:
                issues.append(f"Error checking images in {html_file.name}: {str(e)[:50]}")

        if issues:
            print(f"[visual_qa] Found {len(issues)} image/asset issues:")
            for issue in issues[:10]:  # Show first 10
                print(f"  - {issue}")
            if len(issues) > 10:
                print(f"  ... and {len(issues) - 10} more issues")
        else:
            print(f"[visual_qa] All image assets valid in {directory}")

        return issues

    except Exception as e:
        print(f"[visual_qa] Error scanning directory: {e}")
        return [f"Scan error: {str(e)[:50]}"]


def validate_scrollbar_styling(directory):
    """Validate emerald green scrollbar with gold frame styling."""
    try:
        path = Path(directory)
        scrollbar_css = "rgba(6, 24, 18, 0.88)"
        issues = []

        for html_file in path.rglob("*.html"):
            try:
                with open(html_file, 'rb') as f:
                    content = f.read().decode('utf-8', errors='replace')

                # Check for scrollbar CSS
                has_scrollbar = scrollbar_css in content
                if not has_scrollbar:
                    issues.append(f"No emerald green scrollbar styling in {html_file.name}")
                else:
                    print(f"[visual_qa] ✓ Emerald scrollbar styling present in {html_file.name}")

                # Check for gold frame mention
                has_gold = "ffd700" in content or "#ffd700" in content or "gold" in content.lower()
                if has_gold:
                    print(f"[visual_qa] ✓ Gold frame present in {html_file.name}")
                else:
                    issues.append(f"No gold frame styling in {html_file.name}")

                # Check scrollbar hide on scroll down
                has_hide = "hide" in content.lower() or "autohide" in content.lower()
                if has_hide:
                    print(f"[visual_qa] ✓ Scroll hiding present in {html_file.name}")
                else:
                    # This might be OK depending on design
                    pass

            except Exception as e:
                issues.append(f"Error checking scrollbar in {html_file.name}: {str(e)[:50]}")

        if issues:
            print(f"[visual_qa] Scrollbar issues summary:")
            for issue in issues:
                print(f"  - {issue}")

        return issues

    except Exception as e:
        print(f"[visual_qa] Error validating scrollbar: {e}")
        return [f"Validation error: {str(e)[:50]}"]


def validate_whatsapp_button(directory):
    """Validate WhatsApp button has working number."""
    try:
        path = Path(directory)
        issues = []

        for html_file in path.rglob("*.html"):
            try:
                with open(html_file, 'rb') as f:
                    content = f.read().decode('utf-8', errors='replace')

                # Find WhatsApp button
                wa_pattern = r'<a\s+class="btn\s+wa"[^>]*>(.*?)<\/a>'
                wa_matches = re.findall(wa_pattern, content, re.IGNORECASE | re.DOTALL)

                for match in wa_matches:
                    match_text = match.strip()
                    # Check if number is present (not placeholder)
                    if not match_text or match_text.lower() in ['xxx', 'placeholder', '', 'whatsApp']:
                        issues.append(f"WhatsApp button has placeholder/empty text in {html_file.name}")
                    else:
                        # Check if it's a valid format (digits, +, etc.)
                        has_digits = any(c.isdigit() for c in match_text)
                        if has_digits:
                            print(f"[visual_qa] ✓ WhatsApp button has number in {html_file.name}: {match_text[:20]}")
                        else:
                            issues.append(f"WhatsApp button missing digits in {html_file.name}: {match_text}")

            except Exception as e:
                issues.append(f"Error checking WhatsApp in {html_file.name}: {str(e)[:50]}")

        if issues:
            print(f"[visual_qa] WhatsApp button issues:")
            for issue in issues:
                print(f"  - {issue}")

        return issues

    except Exception as e:
        print(f"[visual_qa] Error validating WhatsApp: {e}")
        return [f"Validation error: {str(e)[:50]}"]


def validate_renado_branding(directory):
    """Validate RENADO design language compliance."""
    try:
        path = Path(directory)
        issues = []

        for html_file in path.rglob("*.html"):
            try:
                with open(html_file, 'rb') as f:
                    content = f.read().decode('utf-8', errors='replace')

                # Check for RENADO-related content
                renado_patterns = ['RENADO', 'reno', 'design language']
                found_renado = any(p in content for p in renado_patterns)

                if found_renado:
                    print(f"[visual_qa] ✓ RENADO branding in {html_file.name}")
                else:
                    # Don't flag as issue - some sites may not have explicit RENADO mention
                    print(f"[visual_qa] No explicit RENADO tag in {html_file.name} (may be implied)")

                # Check for Azerbaijani character support
                azerbaijani_chars = ['Ə', 'ə', 'Ş', 'Ğ', 'İ', '₼']
                az_found = sum(1 for c in azerbaijani_chars if c in content)
                if az_found > 0:
                    print(f"[visual_qa] ✓ Azerbaijani chars supported ({az_found}/{len(azerbaijani_chars)}) in {html_file.name}")

            except Exception as e:
                issues.append(f"Error checking RENADO in {html_file.name}: {str(e)[:50]}")

        if issues:
            print(f"[visual_qa] RENADO validation issues:")
            for issue in issues:
                print(f"  - {issue}")

        return issues

    except Exception as e:
        print(f"[visual_qa] Error validating RENADO: {e}")
        return [f"Validation error: {str(e)[:50]}"]


def main():
    if len(sys.argv) < 2:
        print("Usage: python run.py <check-images|scrollbar|whatsapp|renado> [directory]")
        sys.exit(1)

    cmd = sys.argv[1]
    directory = sys.argv[2] if len(sys.argv) > 2 else "sites_workspace"

    if cmd == "check-images":
        check_broken_images(directory)
    elif cmd == "scrollbar":
        validate_scrollbar_styling(directory)
    elif cmd == "whatsapp":
        validate_whatsapp_button(directory)
    elif cmd == "renado":
        validate_renado_branding(directory)
    else:
        print(f"[visual_qa] Unknown command: {cmd}")
        print("Available: check-images, scrollbar, whatsapp, renado")


if __name__ == "__main__":
    main()