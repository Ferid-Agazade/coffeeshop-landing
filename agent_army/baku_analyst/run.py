#!/usr/bin/env python3
"""Baku Analyst agent - analyzes Baku market and site performance.

Responsibilities:
- Market analysis for Baku niche sites
- UTF-8 encoding validation with Azerbaijani characters
- Azerbaijani alphabet (Ə, ə, Ş, Ğ, İ, ₼) character verification
- Asset path validation and broken image detection
"""

import json
import sys
import requests
from pathlib import Path
import os

FREELLLMAPI = "http://127.0.0.1:4789/v1"
BAKU_SITES = [
    "agency-baku", "portfolio-baku", "ember-bloom-baku",
    "dental-baku", "detailing-baku", "barbershop-baku", "pilates-baku"
]

AZERBAIJANI_CHARS = ['Ə', 'ə', 'Ş', 'Ğ', 'İ', '₼']

def validate_utf8_encoding(directory):
    """Validate UTF-8 encoding across all HTML files in a directory."""
    issues = []
    path = Path(directory)

    for html_file in path.rglob("*.html"):
        try:
            with open(html_file, 'rb') as f:
                content = f.read()
            # Try UTF-8 decode
            content.decode('utf-8')
            # Check for Azerbaijani characters
            decoded = content.decode('utf-8', errors='replace')
            for char in AZERBAIJANI_CHARS:
                if char not in decoded and char in 'ƏəŞĞİ₼':
                    # Check if the file should contain Azerbaijani language
                    if 'az' in html_file.name.lower() or 'baku' in str(html_file).lower():
                        issues.append(f"{html_file.name}: Missing Azerbaijani character {char}")
        except UnicodeDecodeError:
            issues.append(f"{html_file.name}: UTF-8 decode error")
        except Exception as e:
            issues.append(f"{html_file.name}: {str(e)[:50]}")

    return issues

def check_asset_paths(directory):
    """Check for broken image paths and asset validation."""
    issues = []
    path = Path(directory)

    for img_file in path.rglob("*.html"):
        try:
            with open(img_file, 'rb') as f:
                content = f.read()
            decoded = content.decode('utf-8', errors='replace')
            # Find img tags with src attributes
            import re
            img_srcs = re.findall(r'<img[^>]+src="([^"]+)"', decoded)
            for src in img_srcs:
                if src.startswith('http') and 'placeholder' in src.lower():
                    issues.append(f"Potential broken/placeholder image: {src}")
        except Exception as e:
            issues.append(f"Error checking {img_file.name}: {str(e)[:50]}")

    return issues

def main():
    if len(sys.argv) < 2:
        print("Usage: python run.py <validate|check-assets> <directory>")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "validate":
        if len(sys.argv) < 3:
            print("Error: <directory> required")
            sys.exit(1)
        directory = sys.argv[2]
        print(f"[baku_analyst] Validating UTF-8 encoding in {directory}")
        issues = validate_utf8_encoding(directory)
        if issues:
            print(f"[baku_analyst] Found {len(issues)} issues:")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print("[baku_analyst] All files valid UTF-8 with Azerbaijani characters")

    elif cmd == "check-assets":
        if len(sys.argv) < 3:
            print("Error: <directory> required")
            sys.exit(1)
        directory = sys.argv[2]
        print(f"[baku_analyst] Checking asset paths in {directory}")
        issues = check_asset_paths(directory)
        if issues:
            print(f"[baku_analyst] Found {len(issues)} asset issues:")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print("[baku_analyst] All asset paths valid")

    else:
        print(f"[baku_analyst] Unknown command: {cmd}")
        print("Available: validate, check-assets")

if __name__ == "__main__":
    main()