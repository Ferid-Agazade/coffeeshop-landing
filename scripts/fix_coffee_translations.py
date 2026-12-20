import os, re

COFFEE_DIR = r"C:\Users\Fuad\Desktop\Coffeeshop landing\sites_workspace\ember-bloom-original"

FIXES = {
    "Ади": "Обычное",
    "ади": "обычное",
    "Без лакто": "Без лактозы",
    "Холодный лед": "Со льдом",
    "Горячий пар": "Горячий",
}

for fn in os.listdir(COFFEE_DIR):
    if fn.endswith((".html", ".js")):
        p = os.path.join(COFFEE_DIR, fn)
        with open(p, "r", encoding="utf-8") as f:
            txt = f.read()
        orig = txt
        for bad, good in FIXES.items():
            txt = txt.replace(bad, good)
        if txt != orig:
            with open(p, "w", encoding="utf-8") as f:
                f.write(txt)
            print(f"[OK] Исправлены переводы в {fn}")

        # Выводим все кириллические строки из файла, чтобы увидеть, не осталось ли других кривых слов
        ru_words = re.findall(r'["\']([^"\']*[А-Яа-яЁё][^"\']*)["\']', txt)
        if ru_words:
            print(f"--- Русские фразы в {fn} ---")
            print(" | ".join(sorted(set(ru_words))[:60]))
