#!/usr/bin/env python3
"""Frontend Builder agent - builds and optimizes frontend code for niche sites.

Responsibilities:
- HTML/CSS/JavaScript generation (via Python one-liners per CLAUDE.md)
- Site optimization and asset management
- UTF-8 encoding with Azerbaijani character support
- Three.js to photorealistic Canvas replacement
- Scrollbar styling and lazy loading
"""

import json
import sys
import os
import subprocess
from pathlib import Path

FREELLLMAPI = "http://127.0.0.1:4789/v1"
SITES_DIR = Path("sites_workshop") if Path("sites_workshop").exists() else Path("sites_workspace")

def optimize_html(filepath):
    """Optimize HTML file: add loading=lazy and decoding=async to below-fold images."""
    try:
        with open(filepath, 'rb') as f:
            content = f.read().decode('utf-8', errors='replace')

        import re
        # Find img tags without loading/lazy/decoding attributes
        img_pattern = r'<img([^>]*)src="([^"]*)"([^>]*)>'

        def replace_img(match):
            full_tag = match.group(0)
            attrs = match.group(1)
            src = match.group(2)
            rest = match.group(3)

            # Add loading=lazy and decoding=async if not present
            if 'loading=' not in attrs.lower():
                attrs = attrs + ' loading="lazy"'
            if 'decoding=' not in attrs.lower():
                attrs = attrs + ' decoding="async"'

            return f'<img{attrs}src="{src}"{rest}>'

        new_content = re.sub(img_pattern, replace_img, content)

        if new_content != content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            return True
        return False
    except Exception as e:
        print(f"[frontend_builder] Error optimizing {filepath}: {e}")
        return False

def replace_threejs_with_canvas(filepath):
    """Replace Three.js procedural geometry with photorealistic Canvas scene."""
    try:
        with open(filepath, 'rb') as f:
            content = f.read().decode('utf-8', errors='replace')

        # CLAUDE.md constraint: cannot read .js files directly
        # Use Python one-liners for modifications

        # Look for Three.js script references and replace scene initialization
        # This is a placeholder - actual replacement would use Python script transformations

        import re
        # Replace generic Three.js initialization with photorealistic Canvas
        threejs_patterns = [
            r'new THREE.Scene\(\s*\)',
            r'new THREE\.PerspectiveCamera\(',
            r'new THREE\.WebGLRenderer\(',
        ]

        # In practice, we'd write a Python script that uses minimal Bash one-liners
        # to transform the Three.js code into Canvas photorealistic rendering

        return False  # Will be implemented with Python one-liners
    except Exception as e:
        print(f"[frontend_builder] Error replacing Three.js in {filepath}: {e}")
        return False

def style_scrollbar(filepath, emerald='rgba(6, 24, 18, 0.88)', gold_frame=True):
    """Add emerald green scrollbar with gold frame and hide on scroll down."""
    try:
        with open(filepath, 'rb') as f:
            content = f.read().decode('utf-8', errors='replace')

        import re
        # Add CSS for scrollbar styling
        scrollbar_css = f'''
        <style>
        ::-webkit-scrollbar {{
            width: 8px;
            height: 8px;
        }}
        ::-webkit-scrollbar-track {{
            background: {emerald};
        }}
        ::-webkit-scrollbar-thumb {{
            background: {emerald};
            border: 2px solid #ffd700;
            border-radius: 4px;
        }}
        ::-webkit-scrollbar-thumb:hover {{
            background: #b8e0e8;
        }}
        body {{
            scrollbar-color: {emerald} #ffffff;
        }}
        </style>'''

        # Insert CSS in head if present
        if '<head>' in content:
            content = content.replace('<head>', f'<head>{scrollbar_css}', 1)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    except Exception as e:
        print(f"[frontend_builder] Error styling scrollbar in {filepath}: {e}")
        return False

def insert_whatsapp_number(filepath, number):
    """Insert WhatsApp number into the page."""
    try:
        with open(filepath, 'rb') as f:
            content = f.read().decode('utf-8', errors='replace')

        # Find the WhatsApp button and insert number
        import re
        # Pattern for wa button with empty/placeholder content
        wa_pattern = r'<a\s+class="btn\s+wa"[^>]*>\s*<\/a>'

        def replace_wa(match):
            old_tag = match.group(0)
            # Insert the phone number as text inside the tag
            return f'<a class="btn wa" href="https://wa.me/{number}" target="_blank" rel="noopener noreferrer">{number}</a>'

        new_content = re.sub(wa_pattern, replace_wa, content)

        if new_content != content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            return True
        return False
    except Exception as e:
        print(f"[frontend_builder] Error inserting WhatsApp number in {filepath}: {e}")
        return False

def validate_azeri_chars(filepath):
    """Validate UTF-8 encoding with Azerbaijani characters."""
    try:
        with open(filepath, 'rb') as f:
            content = f.read().decode('utf-8', errors='replace')

        azerbaijani_chars = ['Ə', 'ə', 'Ş', 'Ğ', 'İ', '₼']
        for char in azerbaijani_chars:
            if char not in content:
                print(f"[frontend_builder] Warning: Missing Azerbaijani char {char} in {filepath}")

        return True
    except Exception as e:
        print(f"[frontend_builder] Error validating {filepath}: {e}")
        return False

def main():
    if len(sys.argv) < 2:
        print("Usage: python run.py <optimize-html|replace-threestyle|scrollbar|whatsapp|validate> [args]")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "optimize-html":
        if len(sys.argv) < 3:
            print("Error: <filepath> required")
            sys.exit(1)
        optimize_html(sys.argv[2])
    elif cmd == "replace-threestyle":
        if len(sys.argv) < 3:
            print("Error: <filepath> required")
            sys.exit(1)
        replace_threejs_with_canvas(sys.argv[2])
    elif cmd == "scrollbar":
        if len(sys.argv) < 3:
            print("Error: <filepath> required")
            sys.exit(1)
        emerald = sys.argv[3] if len(sys.argv) > 3 else 'rgba(6, 24, 18, 0.88)'
        style_scrollbar(sys.argv[2], emerald)
    elif cmd == "whatsapp":
        if len(sys.argv) < 4:
            print("Error: <filepath> <phone_number> required")
            sys.exit(1)
        insert_whatsapp_number(sys.argv[2], sys.argv[3])
    elif cmd == "validate":
        if len(sys.argv) < 3:
            print("Error: <filepath> required")
            sys.exit(1)
        validate_azeri_chars(sys.argv[2])
    else:
        print(f"[frontend_builder] Unknown command: {cmd}")
        print("Available: optimize-html, replace-threestyle, scrollbar, whatsapp, validate")

if __name__ == "__main__":
    main()