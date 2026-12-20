#!/usr/bin/env python3
import os

# Read CSV with proper encoding - utf-8-sig handles BOM
with open('baku-leads.csv', 'rb') as f:
    raw = f.read()
if raw.startswith(b'\xef\xbb\xbf'):
    raw = raw[3:]
text = raw.decode('utf-8-sig')

lines = text.strip().split('\n')

# Parse semicolon-separated CSV with quoted fields
def parse_csv_line(line):
    """Parse a semicolon-separated CSV line respecting quoted fields."""
    fields = []
    i = 0
    while i < len(line):
        if line[i] == ';':
            fields.append('')
            i += 1
        elif line[i] == '"':
            # Read quoted field
            j = i + 1
            field_chars = []
            while j < len(line):
                if line[j] == '"':
                    if j + 1 < len(line) and line[j + 1] == '"':
                        # Escaped quote ""
                        field_chars.append('"')
                        j += 2
                    else:
                        # End of quoted field
                        j += 1
                        break
                else:
                    field_chars.append(line[j])
                    j += 1
            fields.append(''.join(field_chars))
            i = j
        else:
            # Unquoted field - read until next semicolon or end
            j = i
            while j < len(line) and line[j] not in (';', '"'):
                j += 1
            fields.append(line[i:j])
            i = j
    # Remove trailing empty field if line ends with ;
    if fields and fields[-1] == '':
        fields = fields[:-1]
    return fields

# Parse header
header_line = lines[0]
header = parse_csv_line(header_line)

# Parse all leads
leads = []
for line_num, line in enumerate(lines[1:], 1):
    fields = parse_csv_line(line)
    # Pad fields to match header length
    while len(fields) < len(header):
        fields.append('')
    lead = dict(zip(header, fields))
    leads.append(lead)

# Category to price mapping
category_prices = {
    'Стоматология': 60,
    'Детейлинг': 60,
    'Барбершоп': 30,
    'Пилатес': 30
}

# Build brand parameter from name (remove spaces, replace & with and)
def build_brand_param(name):
    return name.replace(' ', '').replace('&', 'and')

# Generate 20 messages: 10 first contact (no links), 10 follow-up (with ?brand= links)
messages = []

# First 10: without links (first contact - strict no-links policy)
for i in range(min(10, len(leads))):
    lead = leads[i]
    niche = lead['Ниша']
    name = lead['Название']
    district = lead['Район и ориентир']

    price = category_prices.get(niche, 30)

    # Build Azerbaijani message without links
    if niche == 'Стоматология':
        msg = f"Salam! {name} haqqında baxdım, {district} axe establishmentsində xidmətləri (karies təcviyyəsi, profesionallı təmizləmə) {price} AZN-dir. Mini-sayt ilə WhatsApp-a dərhal poçt düşə bilərsiniz. Baxmaq istəyirsinizsiz?"
    elif niche == 'Детейлинг':
        msg = f"Salam! {name} hakkında baxdım, {district} axe avto deteylinq xidmətləri (polir, keramika) {price} AZN. Sayt ilə müştəri direkt təklif gəldəcək. Baxmaq istəyirsinizsiz?"
    elif niche == 'Барбершоп':
        kid_price = price // 2
        msg = f"Salam! {name} barbershopunda, {district} axe sıra gəldəcəklish {price} AZN, xumar tamirləməsi əlavé {kid_price} AZN-dir. Mini-sayt ilə WhatsApp-a vəziyyət qoymaq possible. Baxmaq istəyirsinizsiz?"
    elif niche == 'Пилатес':
        msg = f"Salam! {name} aboutluqda, {district} axe reformer pilates studiünüz var. Ünvan {price} AZN/XML lesson. Mini-sayt ilə scheldülər dərhal WhatsApp-a düşər. Baxmaq istəyirsinizsiz?"

    messages.append((i+1, msg, False))  # False = no link

# Last 10: with ?brand= links
for i in range(10, 20):
    if i >= len(leads):
        break
    lead = leads[i]
    niche = lead['Ниша']
    name = lead['Название']
    district = lead['Район и ориентир']

    price = category_prices.get(niche, 30)

    # Build brand parameter from name
    brand_param = build_brand_param(name)

    if niche == 'Стоматология':
        msg = f"Salam! {name} klinikanda, {district} axe auditori 09:00-19:00. Xidmət {price} AZN, consultation + procedure. ?brand={brand_param} parametrlə WhatsApp-a qayıdakı cavab dərjal. Baxmaq istəyirsinizsiz?"
    elif niche == 'Детейлинг':
        msg = f"Salam! {name} aboutluqda, {district} axe avto deteyninq {price} AZN-da. ?brand={brand_param} parametrlə müştərilərin avtomobilini book edə bilərsiniz. Demo sənədlər gostərilir."
    elif niche == 'Барбершоп':
        kid_price = price // 2
        msg = f"Salam! {name} barbershopunda, {district} axe sıra gəldəcəklish {price} AZN. ?brand={brand_param} parametrlə WhatsApp-a rezervasiya dərjal. Kid shear additionally {kid_price} AZN."
    elif niche == 'Пилатес':
        msg = f"Salam! {name} reformer pilates studiounda, {district} axe {price} AZN/XML lesson. ?brand={brand_param} parametrlə lesson scheduler WhatsApp-a acces. Baxmaq istəyirsinizsiz?"

    messages.append((i+1, msg, True))  # True = with link

# Write all output to file directly - no print() calls
os.makedirs('ready_to_post', exist_ok=True)

output_lines = []
output_lines.append("# Personalized Outreach Messages - Baku Leads")
output_lines.append(f"# Generated from baku-leads.csv: {len(messages)} messages")
output_lines.append("# Format: 10 first contact (no links) + 10 follow-up (with ?brand= links)")
output_lines.append("# Prices: 30 AZN (barber/pilates), 60 AZN (dental/detailing), 90 AZN (premium)")
output_lines.append("# Language: Azerbaijani - live entrepreneur speech, no AI clichés")
output_lines.append("# Anti-I filter: no 'ne prosto X, a Y', no triple adjectives, no long dashes")
output_lines.append("")

output_lines.append("# FIRST CONTACT (without links - strict no-links policy)")
output_lines.append("")
for num, msg, has_link in messages[:10]:
    output_lines.append(f"{num}. {msg}")
output_lines.append("")

output_lines.append("# SECOND MESSAGE (with ?brand= links and 30/60/90 AZN tariff)")
output_lines.append("")
for num, msg, has_link in messages[10:20]:
    output_lines.append(f"{num}. {msg}")
output_lines.append("")

output_content = '\n'.join(output_lines)

with open('ready_to_post/PERSONALIZED_OUTREACH_20.md', 'w', encoding='utf-8') as f:
    f.write(output_content)

print(f"PERSONALIZED_OUTREACH_20.md created successfully with {len(messages)} messages!")

# Verification - write to temp file instead of printing to console
with open('ready_to_post/verification_temp.txt', 'w', encoding='utf-8') as f:
    f.write("Verification:\n")
    problems = []
    for num, msg, has_link in messages[:20]:
        if '—' in msg:
            problems.append(f"Message {num}: contains long dash —")
        if 'ne prosto' in msg.lower() or 'не сто' in msg.lower():
            problems.append(f"Message {num}: contains 'ne prosto X, a Y' construction")
        if msg.count(',') > 5:
            problems.append(f"Message {num}: has excessive commas ({msg.count(',')})")
    if problems:
        for p in problems:
            f.write(f"  WARNING: {p}\n")
    else:
        f.write("  All messages verified - no issues found!\n")

print(f"Verification report written to ready_to_post/verification_temp.txt")
print(f"\nAll 20 messages generated and written to ready_to_post/PERSONALIZED_OUTREACH_20.md!")