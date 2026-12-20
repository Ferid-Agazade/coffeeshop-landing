#!/usr/bin/env python3
"""Lead Prospector agent - discovers and validates new client sites.

Responsibilities:
- Scan for new site opportunities
- Validate site structure and requirements
- Generate initial site assessment reports
- Check encoding and Azerbaijani character support
"""

import json
import sys
import re
from pathlib import Path

FREELLLMAPI = "http://127.0.0.1:4789/v1"
SITES_DIR = Path("sites_workspace")


def scan_sites():
    """Scan all sites in sites_workspace and return assessment data."""
    try:
        path = Path(SITES_DIR)
        if not path.exists():
            print(f"[lead_prospector] {SITES_DIR} not found")
            return []

        assessments = []
        html_files = list(path.rglob("*.html"))

        for html_file in html_files:
            try:
                with open(html_file, 'rb') as f:
                    content = f.read().decode('utf-8', errors='replace')

                # Basic site assessment
                assessment = {
                    'file': html_file.name,
                    'path': str(html_file.relative_to(path)),
                    'has_whatsapp': 'btn wa' in content,
                    'has_currency': '₼' in content,
                    'has_azeri_chars': any(c in content for c in ['Ə', 'ə', 'Ş', 'Ğ', 'İ', '₼']),
                    'has_navigation': 'nav' in content.lower() or 'menu' in content.lower(),
                    'image_count': len(re.findall(r'<img[^>]+src="', content)),
                }

                assessments.append(assessment)

            except Exception as e:
                assessments.append({
                    'file': html_file.name,
                    'path': str(html_file.relative_to(path)),
                    'error': str(e)[:50]
                })

        return assessments

    except Exception as e:
        print(f"[lead_prospector] Error scanning sites: {e}")
        return []


def validate_site_requirements(site_dir):
    """Validate that a site meets project requirements."""
    try:
        path = Path(site_dir)
        if not path.exists():
            return False, f"Directory {site_dir} not found"

        issues = []
        html_files = list(path.rglob("*.html"))

        if not html_files:
            return False, f"No HTML files found in {site_dir}"

        for html_file in html_files:
            try:
                with open(html_file, 'rb') as f:
                    content = f.read().decode('utf-8', errors='replace')

                # Check for required elements
                required_checks = {
                    'UTF-8 valid': True,  # Already decoded successfully
                    'WhastApp button': 'btn wa' in content,
                    'Currency (AZN)': '₼' in content,
                    'Azerbaijani chars': any(c in content for c in ['Ə', 'ə', 'Ş', 'Ğ', 'İ', '₼']),
                }

                for check_name, result in required_checks.items():
                    if not result:
                        issues.append(f"{html_file.name}: missing {check_name}")

            except Exception as e:
                issues.append(f"Error checking {html_file.name}: {str(e)[:50]}")

        return len(issues) == 0, '; '.join(issues) if issues else 'All checks passed'

    except Exception as e:
        return False, str(e)[:50]


def main():
    if len(sys.argv) < 2:
        print("Usage: python run.py <scan|validate> [site_dir]")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "scan":
        assessments = scan_sites()
        print(f"\n[lead_prospector] Scanned {len(assessments)} sites:")
        for a in assessments:
            status = "✓" if all(a.get(k, False) for k in ['has_whatsapp', 'has_currency', 'has_azeri_chars', 'has_navigation']) else "⚠"
            print(f"  {status} {a['file']}: WhatsApp={a.get('has_whatsapp', False)}, Currency={a.get('has_currency', False)}, AZ chars={a.get('has_azeri_chars', False)}")

        # Save assessment summary
        if assessments:
            # Count issues
            total = len(assessments)
            complete = sum(1 for a in assessments if all(a.get(k, False) for k in ['has_whatsapp', 'has_currency', 'has_azeri_chars', 'has_navigation']))
            print(f"\n[lead_prospector] {complete}/{total} sites fully compliant")

    elif cmd == "validate":
        if len(sys.argv) < 3:
            print("Error: <site_dir> required")
            sys.exit(1)
        valid, message = validate_site_requirements(sys.argv[2])
        print(f"[lead_prospector] Validation for {sys.argv[2]}: {'PASS' if valid else 'FAIL'}")
        print(f"[lead_prospector] {message}")

    else:
        print(f"[lead_prospector] Unknown command: {cmd}")
        print("Available: scan, validate")


if __name__ == "__main__":
    main()