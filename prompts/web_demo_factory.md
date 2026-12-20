# Web Demo Factory — Baku Landing Generator

## Purpose
Generate standalone HTML landing pages for businesses in Baku with RU/AZ/EN language support, AZN pricing, and Telegram booking integration.

## Input Schema
- `business_type`: "pilates" | "cafe" | "shop" | "service"
- `language`: "ru" | "az" | "en"
- `prices`: array of {label: string, amount: string, currency: "AZN"}
- `locations`: array of strings (e.g. ["Port Baku", "White City", "Nizami"])
- `special_offer`: string | null

## Output
Single `index.html` file with:
- `<html lang="az-latn">` or `<html lang="ru">` or `<html lang="en">`
- Meta charset, viewport, theme-color
- Google Fonts preconnect
- Description with business type and city
- Hero section with h1 and p in selected language
- Features section with 4 cards (equipment, instructors, locations, prices)
- Pricing section with 3 plans showing amounts in AZN
- Location section listing all provided locations
- CTA section with Telegram booking button
- Language switcher (AZ/RU/EN flags or text)

## Language Templates

### Azerbaijani (az)
- Hero: `<h1>Premium [business] in Baku</h1>` → `<h1>Premium πлитés в Баку>` (Azeri)
- Prices: amounts followed by " AZN"
- Locations: keep as-is or translate known ones
- CTA: "Book session" / "Send to Telegram"

### Russian (ru)
- Hero: `<h1>Премиальный [business] в Баку</h1>`
- Prices: `150 / 250 / 400 AZN`
- CTA: "Запишите первую сессию"

### English (en)
- Hero: `<h1>Premium [business] in Baku</h1>`
- Prices: `$150 / $250 / $400 AZN`
- CTA: "Book your first session"

## Example Output (az language)
```html
<!doctype html>
<html lang="az-latn">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="theme-color" content="#120D0A" />
  <title>Premium Pilates Studio — Baku</title>
  <meta name="description" content="Premium Pilates and Reformer studio in Baku. Book sessions at Port Baku, White City, or Nizami." />
  <link rel="icon" type="image/svg+xml" href="./favicon.svg" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link
    href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,500;0,9..144,650;0,9..144,720;1,9..144,500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap"
    rel="stylesheet"
  />
</head>
<body>
  <div id="root"></div>
  <script type="module" src="/src/main.tsx"></script>
</body>
</html>
```