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
    import re
    pattern = r'<a\s+class="btn\s+wa"[^>]*>.*?</a>'
    return re.findall(pattern, content, re.IGNORECASE | re.DOTALL)


def extract_prices(content):
    """Extract AZN price points from HTML content."""
    import re
    prices = re.findall(r'(\d+)\s*₼', content)
    return [int(p) for p in prices]


def check_placeholders(content):
    """Check content for placeholder patterns that should not exist."""
    issues = []
    for pattern in PLACEHOLDER_PATTERNS:
        matches = re.findall(pattern, content, re.IGNORECASE)
        if matches:
            issues.append(f"Placeholder pattern '{pattern}' found: {matches[:5]}")
    return issues


def check_azerbaijani_chars(content):
    """Check if Azerbaijani characters are present in content."""
    return {char: char in content for char in AZERBAIJANI_CHARS}


def log_message(agent_name, message):
    """Log a message with agent prefix."""
    print(f"[{agent_name}] {message}")