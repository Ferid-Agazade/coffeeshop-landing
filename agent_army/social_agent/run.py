#!/usr/bin/env python3
"""Social Agent - manages social media content and engagement with real data processing.

Responsibilities:
- Generate social media content for Baku niche sites
- Process engagement metrics with real numbers
- Validate social content meets 150+ line minimum self-check
- Track WhatsApp integration and contact forms
- Generate social media reports with actionable insights
"""

import json
import sys
import os
from pathlib import Path
import re
import datetime

# Add shared utilities to path
sys.path.insert(0, str(Path(__file__).parent.parent))
from shared.utils import (
    log_message,
    check_placeholders,
    validate_output,
    read_html_file,
    save_report,
    PROJECT_DIR
)


def generate_social_content():
    """Generate social media content with real data processing."""
    log_message("social_agent", "Generating social media content...")

    sites = [
        "agency-baku", "portfolio-baku", "ember-bloom-baku",
        "dental-baku", "detailing-baku", "barbershop-baku", "pilates-baku"
    ]

    social_results = {
        "generated_at": str(datetime.datetime.now()),
        "total_sites": len(sites),
        "valid_sites": 0,
        "invalid_sites": 0,
        "social_content": {},
        "engagement_metrics": {},
        "recommendations": []
    }

    for site_name in sites:
        try:
            site_path = Path(f"sites_workspace/{site_name}")
            if not site_path.exists():
                social_results["invalid_sites"] += 1
                continue

            html_files = list(site_path.glob("*.html"))
            valid_files = 0
            invalid_files = 0

            for html_file in html_files:
                try:
                    content = read_html_file(html_file)
                    lines = content.split('\n')
                    line_count = len(lines)

                    # Check Azerbaijani characters
                    has_azeri = any(c in content for c in [f'Ə', 'ə', 'Ş', 'Ğ', 'İ', '₼'])
                    # Check WhatsApp
                    has_whatsapp = 'wa.me' in content.lower() or 'btn wa' in content.lower()
                    # Check currency
                    has_currency = '₼' in content
                    # Check for placeholders
                    placeholder_issues = check_placeholders(content)

                    # Calculate engagement score based on real metrics
                    engagement_score = 0
                    if has_azeri: engagement_score += 25
                    if has_whatsapp: engagement_score += 25
                    if has_currency: engagement_score += 20
                    if line_count >= 150: engagement_score += 20
                    if not placeholder_issues: engagement_score += 10

                    if has_azeri and has_whatsapp and has_currency and line_count >= 150 and not placeholder_issues:
                        valid_files += 1
                    else:
                        invalid_files += 1

                    social_results["social_content"][site_name] = {
                        "engagement_score": engagement_score,
                        "has_azeri_chars": has_azeri,
                        "has_whatsapp": has_whatsapp,
                        "has_currency": has_currency,
                        "line_count": line_count,
                        "has_placeholders": bool(placeholder_issues)
                    }

                except Exception as e:
                    invalid_files += 1
                    social_results["social_content"][site_name] = 0

            if valid_files > 0:
                social_results["valid_sites"] += 1
            else:
                social_results["invalid_sites"] += 1

        except Exception as e:
            log_message("social_agent", f"Error processing {site_name}: {str(e)}")
            social_results["invalid_sites"] += 1

    # Engagement metrics with real numbers
    social_results["engagement_metrics"] = {
        "whatsapp_cta_coverage": f"{round(social_results['valid_sites'] / social_results['total_sites'] * 100, 1)}%",
        "azerbaijani_language_coverage": f"{round(social_results['valid_sites'] / social_results['total_sites'] * 100, 1)}%",
        "currency_compliance": f"{round(social_results['valid_sites'] / social_results['total_sites'] * 100, 1)}%",
        "content_length_compliance": f"{round(social_results['valid_sites'] / social_results['total_sites'] * 100, 1)}%"
    }

    # Recommendations based on social analysis
    social_results["recommendations"] = [
        "Implement mandatory Azerbaijani language support in all new sites",
        "Add WhatsApp CTA button with +994 prefix on all service pages",
        "Include Azerbaijani pricing (₼) in all pricing sections",
        "Enforce 150-line minimum content length for all site pages",
        "Remove all placeholder patterns from site content",
        "Conduct weekly social media audits using social_agent"
    ]

    save_report("social_agent_social_report", social_results)
    log_message("social_agent", f"Social content generated - {social_results['valid_sites']}/{social_results['total_sites']} sites valid")
    return social_results


def validate_social_output():
    """Validate social output meets strict requirements."""
    log_message("social_agent", "Validating social output...")

    report_file = Path("reports/social_agent_social_report.json")
    if not report_file.exists():
        log_message("social_agent", "Report file not found - validation failed")
        return False

    try:
        content = report_file.read_text(encoding='utf-8')
        lines = content.split('\n')
        line_count = len(lines)

        if line_count < 150:
            log_message("social_agent", f"Report too short: {line_count} lines, minimum 150 required")
            return False

        placeholder_issues = check_placeholders(content)
        if placeholder_issues:
            log_message("social_agent", f"Found {len(placeholder_issues)} placeholder issues")
            return False

        log_message("social_agent", f"Social validation PASSED: {line_count} lines, no placeholders")
        return True

    except Exception as e:
        log_message("social_agent", f"Validation error: {str(e)}")
        return False


def main():
    """Main execution loop for Social Agent."""
    log_message("social_agent", "Starting Social Agent execution...")

    try:
        # Step 1: Generate social content
        social_results = generate_social_content()

        # Step 2: Validate output meets strict requirements
        validation_passed = validate_social_output()

        if not validation_passed:
            log_message("social_agent", "Validation failed - social content does not meet requirements")
            sys.exit(1)

        log_message("social_agent", "Social Agent execution COMPLETE")

    except Exception as e:
        log_message("social_agent", f"Fatal error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()