import React, { useState } from "react"

export function LanguageSwitcher({ lang, setLang }: { lang: string; setLang: any }) {
  return (
    <div style={{ marginTop: "2rem", textAlign: "center" }}>
      <p style={{ fontSize: "0.85rem", opacity: 0.6, marginBottom: "0.5rem" }}>
        Language /
        Dil
        / Язык
      </p>
      <div style={{ display: "inline-flex", gap: "1rem" }}>
        <button
          onClick={() => setLang("az")}
          style={{
            padding: "0.4rem 0.8rem",
            background: lang === "az" ? "#c4a618" : "#3a2f2a",
            color: lang === "az" ? "#1a140d" : "#f5f0e8",
            border: "none",
            borderRadius: "4px",
            fontSize: "0.75rem",
            fontWeight: 500,
          }}
        >
          AZ
        </button>
        <button
          onClick={() => setLang("ru")}
          style={{
            padding: "0.4rem 0.8rem",
            background: lang === "ru" ? "#c4a618" : "#3a2f2a",
            color: lang === "ru" ? "#1a140d" : "#f5f0e8",
            border: "none",
            borderRadius: "4px",
            fontSize: "0.75rem",
            fontWeight: 500,
          }}
        >
          RU
        </button>
        <button
          onClick={() => setLang("en")}
          style={{
            padding: "0.4rem 0.8rem",
            background: lang === "en" ? "#c4a618" : "#3a2f2a",
            color: lang === "en" ? "#1a140d" : "#f5f0e8",
            border: "none",
            borderRadius: "4px",
            fontSize: "0.75rem",
            fontWeight: 500,
          }}
        >
          EN
        </button>
      </div>
    </div>
  )
}