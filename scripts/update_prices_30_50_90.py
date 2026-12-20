import os, re

files = [
    r"business_system\crm_tracker.html",
    r"business_system\offer_baku.html",
    r"business_system\quick_overlay.html"
]

price_map = {
    "150": "30",
    "250": "50",
    "300": "50",
    "400": "90"
}

for path in files:
    if not os.path.exists(path):
        continue
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    # 1. Заменяем старые тарифы с символом маната или AZN на 30 / 50 / 90
    for old, new in price_map.items():
        text = re.sub(rf"\b{old}\s*(₼|AZN|манат)", rf"{new} \1", text)
        text = re.sub(rf'value="{old}"', f'value="{new}"', text)
        text = re.sub(rf">{old}<", f">{new}<", text)

    # 2. Убираем тестовые демо-заглушки из массива данных, если они зашиты в HTML
    fake_markers = [
        "Cafe 1900", "Pilates Studio Premium", "Barber Shop Copper",
        "Green Coffee Roasters", "Reformer Club Baku", "1234567"
    ]
    for marker in fake_markers:
        if marker in text:
            text = re.sub(r"\{[^{}]*" + re.escape(marker) + r"[^{}]*\},?", "", text)

    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print("Обновлён:", path)
