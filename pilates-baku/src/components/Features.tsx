import React, { useState } from "react"

export function Features() {
  const [lang, setLang] = useState<"ru" | "az" | "en">("az")

  const translations = {
    az: {
      title: "Nəzə bindən nə cavab verəcəksiniz?",
      features: [
        { icon: "🏆", title: "Reformator equipment", desc: "Premium Cadillac və Reformer matraşlar" },
        { icon: "👨‍🏫", title: "Certified instructors", desc: "5 il irməkda təcrübəli specialistlər" },
        { icon: "📍", title: "Three locations", desc: "Port Baku, White City, Nizami küçəsi" },
        { icon: "💰", title: "Clear prices", desc: "150 / 250 / 400 AZN" },
      ],
    },
    ru: {
      title: "Почему выбирают нас?",
      features: [
        { icon: "🏆", title: "Реформерное оборудование", desc: "Премиум-класс Cadillac и Reformer" },
        { icon: "👨‍🏫", title: "Сертифицированные инструкторы", desc: "Опыт от 5 лет в пилатес и реформере" },
        { icon: "📍", title: "Три локации", desc: "Port Baku, White City, ул. Низами" },
        { icon: "💰", title: "Четкие цены", desc: "150 / 250 / 400 AZN" },
      ],
    },
    en: {
      title: "Why choose us?",
      features: [
        { icon: "🏆", title: "Reformer equipment", desc: "Premium Cadillac and Reformer machines" },
        { icon: "👨‍🏫", title: "Certified instructors", desc: "5+ years experience in pilates and reformer" },
        { icon: "📍", title: "Three locations", desc: "Port Baku, White City, Nizami Street" },
        { icon: "💰", title: "Clear prices", desc: "150 / 250 / 400 AZN" },
      ],
    },
  }

  const t = (lang: "ru" | "az" | "en") => translations[lang]

  return (
    <section className="features">
      <h2>{t(lang).title}</h2>
      <div className="features-grid">
        {t(lang).features.map((f, i) => (
          <div key={i} className="feature-card">
            <span className="icon">{f.icon}</span>
            <h3>{f.title}</h3>
            <p>{f.desc}</p>
          </div>
        ))}
      </div>
      <div className="language-switcher">
        <button onClick={() => setLang("az")} className={lang === "az" ? "active" : ""}>AZ</button>
        <button onClick={() => setLang("ru")} className={lang === "ru" ? "active" : ""}>RU</button>
        <button onClick={() => setLang("en")} className={lang === "en" ? "active" : ""}>EN</button>
      </div>
    </section>
  )
}