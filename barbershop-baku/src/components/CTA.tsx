import React from "react"

export function CTA({ t }: { t: any }) {
  return (
    <section style={{
      background: linear-gradient(135deg, #2d221a 0%, #1a140d 100%),
      borderTop: "4px solid #c4a618",
      borderBottom: "4px solid #c4a618",
      padding: "3rem 2rem",
      textAlign: "center",
      margin: "3rem 0",
    }}>
      <h2 style={{ fontFamily: "Fraunces", fontSize: "2rem", fontWeight: 600, margin: "0 0 1rem", color: "#f5f0e8" }}>
        Ready for a fresh look?
      </h2>
      <p style={{ fontSize: "1.1rem", opacity: 0.8, margin: "0 0 2rem", color: "#ddd" }}>
        Choose your service, master, and time slot. We'll send a confirmation to Telegram.
      </p>
      <button
        style={{
          background: "#c4a618",
          border: "none",
          padding: "1rem 2rem",
          borderRadius: "4px",
          fontFamily: "Plus Jakarta Sans",
          fontWeight: 600,
          fontSize: "1rem",
          cursor: "pointer",
        }}
      >
        {t("receiptSubmit")}
      </button>
    </section>
  )
}