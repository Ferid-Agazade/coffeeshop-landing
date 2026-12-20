# SEO & Geo Auditor — Baku Local Business 17 Checks

## Purpose
Run 17 checks on a website and generate Schema.org JSON-LD for local businesses in Baku.

## Input Schema
- `url`: string (the website to audit)
- `business_type`: "pilates" | "cafe" | "shop" | "service"
- `city`: "Baku" (default)
- `locations`: array of strings (e.g. ["Port Baku", "White City", "Nizami"])

## 17 SEO & Geo Checks

### Technical SEO Checks (1-8)
1. **Meta title length**: Should be 50-60 characters
2. **Meta description length**: Should be 150-160 characters
3. **Viewport meta tag**: Present and correct
4. **Theme color**: Set in meta tags
5. **Header H1**: Exactly one H1 per page
6. **H1 contains target keyword**: Yes/No
7. **Image alt tags**: All images have descriptive alt text
8. **Internal linking**: At least 3 internal links

### Local Business & Geo Checks (9-14)
9. **Schema.org LocalBusiness**: Present and valid
10. **Geo-coordinates**: Lat/long for Baku included in schema
11. **Address**: Baku city address in schema
12. **Phone format**: Local Azerbaijan format (+994 or 050/055/070)
13. **Language**: hreflang tags if multiple languages
14. **Location mentions**: City name appears in page content

### Performance & UX Checks (15-17)
15. **Page load speed**: Under 3 seconds (estimated)
16. **Mobile-friendly**: Viewport meta present
17. **Color scheme**: dark or light mode declared

## Schema.org JSON-LD Output

Generate a single JSON-LD script block:

```json
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "LocalBusiness",
  "name": "[Business Name]",
  "image": "[Logo URL or default]",
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "[Street]",
    "addressLocality": "Baku",
    "addressCountry": "AZE",
    "postalCode": "[AZ0100 or similar]"
  },
  "geo": {
    "@type": "GeoCoordinates",
    "latitude": "40.3921",
    "longitude": "49.8821"
  },
  "openingHours": "Tu-Sa 09:00-19:00",
  "telephone": "+994 50 123 45 67",
  "priceRange": "€€",
  "url": "[Website URL]",
  "description": "[Business description in Azerbaijani/Russian/English]"
}
</script>
```

## Language Templates for Description

### Azerbaijani
"[Business Name] — premium [business type] bazadaki [locations] ilinde xidmət təqdim edir. [Unique value proposition]."

### Russian
"[Business Name] — премиум [business type] в Баку, предоставляющий услуги в Locations. [Unique value proposition]."

### English
"[Business Name] — premium [business type] in Baku, providing services at [Locations]. [Unique value proposition]."

## No-Go Phrases
- Avoid constructions with "ne просто ... , а ..." format
- Avoid three consecutive adjectives in sequence
- Use commas instead of long dashes (—) for pauses or clauses
- Avoid bold **Term:** text format in descriptions
- Avoid placeholder words that lack specific meaning; use concrete details, numbers, and real locations instead
- Avoid generic "best in class" statements without specific details