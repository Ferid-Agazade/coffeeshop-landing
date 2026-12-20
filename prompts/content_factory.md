# Content Factory — Baku Marketing Assets Generator

## Purpose
Generate 20 hooks, Reels/YouTube scripts, and auto-build marketing content for Baku businesses.

## Input Schema
- `business_type`: "pilates" | "cafe" | "shop" | "service"
- `target_audience`: "local" | "tourists" | "expats"
- `language`: "ru" | "az" | "en"
- `goals`: array of strings (e.g. ["brand_awareness", "lead_generation", "bookings"])

## Output

### 1. 20 Marketing Hooks
Format: numbered list, each 1-2 sentences, no AI cliches. Mix of problem/solution, curiosity, social proof.

### 2. Reels/YouTube Scripts
- 3 scripts minimum, 30 seconds each
- Structure: Hook (5s) → Problem/Value (15s) → CTA (10s)
- Prices in AZN included naturally
- Locations mentioned (Port Baku, White City, Nizami)
- Avoid "In the world of..." or similar generic phrasing

### 3. Auto-Build Pipeline
- Step 1: Generate hooks via template
- Step 2: Select top 3 hooks for video
- Step 3: Build script from selected hooks
- Step 4: Add metadata (title, description, hashtags)
- Step 5: Output JSON ready for video builder

## Language-Specific Hook Templates

### Azerbaijani
1. "Baqıda kiçik loyiq işlətmək atal olur, ammareformerla hər gün dəyişiklik görürsən — gözlənirsin mi?"
2. "5 AZN təşkilət edərək premium sesion algılay bilərsin — həqiqat necə işər?"
3. "Port Bakudan İndi qiymətləngən ulduzlu reformer yox, daha yaxşı ölkə?"

### Russian
1. "В Баку малый грузчик занимается спортом, но с реформером каждый день меняется — хотите попробовать?"
2. "5 AZN сэкономив можете попробовать премиум-сессию — как это работает на самом деле?"
3. "Порт Баку — теперь люстры премиум-класса, а не просто оборудование?"

### English
1. "In Baku, people do small workouts, but with a reformer each day changes — would you try?"
2. "Save 5 AZN and try a premium session — here's how it actually works"
3. "Port Baku now has premium reformers, not just standard equipment"

## No-Go Phrases (Never use)
- Avoid constructions with "ne просто ... , а ..." format
- Avoid three consecutive adjectives in sequence
- Use commas instead of long dashes for pauses or clauses
- Avoid bold **Term:** text format in descriptions
- Avoid placeholder words lacking concrete meaning; use specific numbers, facts, and real locations instead
- Avoid standard conclusions like "In conclusion" etc.