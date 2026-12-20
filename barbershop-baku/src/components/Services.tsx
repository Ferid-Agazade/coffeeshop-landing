import React from "react"

export function Services({ services, t }: { services: any; t: any }) {
  return (
    <section style={{ marginBottom: "3rem" }}>
      <h2 style={{ fontFamily: "Fraunces", fontSize: "2rem", fontWeight: 600, marginBottom: "2rem", textAlign: "center" }}>
        {t("servicesTitle")}
      </h2>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit", gap: "1.5rem" }}>
        {services.map((s: any) => (
          <div key={s.id} style={{
            background: "#16110e",
            border: "1px solid #3a2f2a",
            borderRadius: "8px",
            padding: "1.5rem",
            transition: "all 0.2s",
          }}>
            <h3 style={{ fontFamily: "Fraunces", fontSize: "1.2rem", fontWeight: 600, margin: "0 0 0.5rem", color: "#d4af36" }}>
              {s.name}
            </h3>
            <p style={{ fontSize: "0.9rem", color: "#888", margin: "0 0 0.5rem" }}>{s.time}</p>
            <p style={{ fontSize: "0.85rem", color: "#666", lineHeight: "1.4" }}>
              {s.features.map((f: string) => `<div>• ${f}</div>`).join("")}
            </p>
            <p style={{
              fontFamily: "Fraunces", fontSize: "1.5rem", fontWeight: 700,
              color: "#c4a618", margin: "0.5rem 0 0",
            }>{s.price} {t("azn")}</p>
          </div>
        ))}
      </div>
    </section>
  )
}