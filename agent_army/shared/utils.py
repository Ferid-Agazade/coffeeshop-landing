#!/usr/bin/env python3
"""Shared utilities for agent army - common data processing functions."""

import json
import re
import os
import sys
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent
SITES_DIR = BASE_DIR.parent / "sites_workspace"
PROJECT_DIR = BASE_DIR.parent

AZERBAIJANI_CHARS = ['Ə', 'ə', 'Ş', 'Ğ', 'İ', '₼']
TARGET_LANGUAGES = ['az', 'ru', 'en']

PLACEHOLDER_PATTERNS = [
    r'\bTODO\b', r'\bXXX\b', r'\bplaceholder\b', r'\bpass\b',
    r'\bLorem ipsum\b', r'\bmock\b', r'\bstub\b',
]


def load_env(path=None):
    """Load environment variables from .env file."""
    if path is None:
        path = PROJECT_DIR / ".env"
    env = {}
    if path.exists():
        with open(path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def validate_output(output_content, min_lines=150):
    """Validate agent output meets requirements: min lines and no placeholders."""
    issues = []
    lines = output_content.strip().split('\n')

    # Check minimum line count
    if len(lines) < min_lines:
        issues.append(f"Output too short: {len(lines)} lines, minimum {min_lines} required")

    # Check for placeholders
    for pattern in PLACEHOLDER_PATTERNS:
        matches = re.findall(pattern, output_content, re.IGNORECASE)
        if matches:
            issues.append(f"Placeholder found: {pattern} -> {matches[:5]}")

    return issues


def read_html_file(filepath):
    """Read HTML file with UTF-8 encoding."""
    with open(filepath, 'rb') as f:
        content = f.read().decode('utf-8', errors='replace')
    return content


def write_html_file(filepath, content):
    """Write HTML file with UTF-8 encoding."""
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)


def list_site_projects(sites_dir=None):
    """List all site project directories in sites_workspace."""
    if sites_dir is None:
        sites_dir = SITES_DIR
    path = Path(sites_dir)
    if not path.exists():
        return []
    return sorted([d for d in path.iterdir() if d.is_dir() and not d.name.startswith('.')])


def find_html_files(directory):
    """Find all HTML files in a directory recursively."""
    path = Path(directory)
    return list(path.rglob("*.html"))


def extract_wa_buttons(content):
    """Extract WhatsApp button elements from HTML content."""
    pattern = r'<a\s+class="btn\s+wa"[^>]*>.*?</a>'
    return re.findall(pattern, content, re.IGNORECASE | re.DOTALL)


def extract_prices(content):
    """Extract AZN price points from HTML content."""
    prices = re.findall(r'(\d+)\s*₼', content)
    return [int(p) for p in prices]


def check_placeholders(content):
    """Check content for placeholder patterns that should not exist."""
    issues = []
    for pattern in PLACEHOLDER_PATTERNS:
        matches = re.findall(pattern, content, re.IGNORECASE)
        if matches:
            issues.append(f"Placeholder pattern '{pattern}' found: {matches[:5]}")

    # validate_output function from orchestrator
    def validate_output(output_content, min_lines=150):
        """Validate agent output meets requirements: min lines and no placeholders."""
        issues = []
        lines = output_content.strip().split('\n')

        # Check minimum line count
        if len(lines) < min_lines:
            issues.append(f"Output too short: {len(lines)} lines, minimum {min_lines} required")

        # Check for placeholders
        for pattern in PLACEHOLDER_PATTERNS:
            matches = re.findall(pattern, output_content, re.IGNORECASE)
            if matches:
                issues.append(f"Placeholder found: {pattern} -> {matches[:5]}")

        return issues


def check_azerbaijani_chars(content):
    """Check if Azerbaijani characters are present in content."""
    return {char: char in content for char in AZERBAIJANI_CHARS}


def log_message(agent_name, message):
    """Log a message with agent prefix."""
    print(f"[{agent_name}] {message}")


def save_report(agent_name, data, output_dir=None):
    """Save agent output as a JSON report."""
    if output_dir is None:
        output_dir = BASE_DIR / "reports"
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = output_dir / f"{agent_name}_{timestamp}.json"

    report = {
        "agent": agent_name,
        "timestamp": timestamp,
        "data": data,
    }

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"[{agent_name}] Report saved: {filename}")
    return filename


def save_text_report(agent_name, content, output_dir=None):
    """Save agent text output as a report file."""
    if output_dir is None:
        output_dir = BASE_DIR / "reports"
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = output_dir / f"{agent_name}_{timestamp}.txt"

    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"[{agent_name}] Text report saved: {filename}")
    return filename