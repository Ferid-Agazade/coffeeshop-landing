import React, { useState } from "react"

export function BarberSelector({ t }: { t: any }) {
  const [barber, setBarber] = useState<"barber" | "top-barber">("barber")

  return (
    <section style={{ marginBottom: "3rem" }}>
      <h2 style={{ fontFamily: "Fraunces", fontSize: "2rem", fontWeight: 600, marginBottom: "2rem", textAlign: "center" }}>
        {t("barberTitle")}
      </h2>
      <div style={{ display: "flex", justifyContent: "center", gap: "2rem" }}>
        <button
          onClick={() => setBarber("barber")}
          style={{
            background: barber === "barber" ? "#c4a618" : "#3a2f2a",
            color: barber === "barber" ? "#1a140d" : "#f5f0e8",
            border: "none",
            padding: "0.8rem 1.5rem",
            borderRadius: "4px",
            fontFamily: "Plus Jakarta Sans",
            fontWeight: 500,
            cursor: "pointer",
            transition: "all 0.2s",
          }}
        >
          Regular Barber
        </button>
        <button
          onClick={() => setBarber("top-barber")}
          style={{
            background: barber === "top-barber" ? "#c4a618" : "#3a2f2a",
            color: barber === "top-barber" ? "#1a140d" : "#f5f0e8",
            border: "none",
            padding: "0.8rem 1.5rem",
            borderRadius: "4px",
            fontFamily: "Plus Jakarta Sans",
            fontWeight: 500,
            cursor: "pointer",
            transition: "all 0.2s",
          }}
        >
          Top Barber
        </button>
      </div>
    </section>
  )
}