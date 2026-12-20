# Unified Master Prompts Library

This file consolidates the three master prompts into a single unified library without duplicates.

---

## Master Prompt #1: Web & Demo Factory

**Purpose:** Rapid generation of multilingual landing pages (RU / AZ / EN, prices in AZN, application via Telegram) using React + Tailwind + Framer Motion.

**Key Elements:**
- Language selector with RU/AZ/EN support
- Price display in AZN (manat)
- Three tiered pricing plans ($150 / $250 / $400 or equivalent in AZN)
- "Book Appointment" / "Submit Application" button that opens Telegram
- Hero section with value proposition
- Features section with icons
- Testimonials or social proof
- Contact/booking form
- Mobile-responsive design
- Framer Motion animations for hero and CTA elements
- Tailwind CSS for styling
- React component structure

**Usage:** Provide business name, location, prices, and key features → generate complete React + Tailwind + Framer Motion code.

---

## Master Prompt #2: YouTube / Reels Content Factory

**Purpose:** Generate 20 viral hooks, scripts, and auto-video build.

**Key Elements:**
- 20 viral hook ideas with proven patterns
- Script template for each hook (30-60 seconds)
- Video structure: visual + audio + text overlay
- Hashtag suggestions per topic
- Call-to-action for each video
- Platform-specific optimizations (YouTube Shorts, Instagram Reels, TikTok)
- Auto-caption generation points
- Background music suggestions
- Quick editing workflow

**Usage:** Provide topic/niche → receive 20 ready-to-shoot video concepts with scripts.

---

## Master Prompt #3: SEO & GEO Auditor

**Purpose:** 17 site checks + Schema.org JSON-LD for local business Baku.

**Key Elements (17 Checks):**
1. Meta title length (optimal 50-60 characters)
2. Meta description length (optimal 150-160 characters)
3. Heading structure (H1, H2, H3 hierarchy)
4. Image alt text completeness
5. Internal linking coverage
6. Page load speed indicators
7. Mobile responsiveness
8. SSL certificate status
9. Sitemap.xml existence and validity
10. Robots.txt correctness
11. Schema.org Organization JSON-LD presence
12. Schema.org LocalBusiness JSON-LD (with Az coordinates)
13. Contact page completeness (phone, address, working hours)
14. Social media profile links
15. Fast-loading critical CSS inline
16. Breadcrumb navigation presence
17. 404 page existence

**Schema.org JSON-LD for Local Baku Business:**
```json
{
  "@context": "https://schema.org",
  "@type": "LocalBusiness",
  "name": "[Business Name]",
  "image": "[Logo URL]",
  "address": {
    "@type": "PostalAddress",
    "addressLocality": "Baku",
    "addressCountry": "Azerbaijan"
  },
  "geo": {
    "@type": "GeoCoordinates",
    "latitude": "[latitude]",
    "longitude": "[longitude]"
  },
  "telephone": "[phone]",
  "openingHours": "[Mo-Su 09:00-18:00]",
  "priceRange": "[$ or AZN]",
  "url": "[website URL]"
}
```

**Usage:** Provide website URL and business type → receive 17-point audit report + Schema.org JSON-LD ready for implementation.

---

## Usage Integration

All three prompts share consistent output format:
- Markdown format with clear sections
- Language-aware (RU/AZ/EN)
- Prices in AZN where applicable
- Telegram application integration points
- Ready-to-copy code or configuration

**No duplicates:** Each prompt covers distinct domain (Web generation, Video content, SEO audit) with no overlapping functionality.