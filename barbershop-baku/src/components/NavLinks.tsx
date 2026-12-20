import React from "react"

export function NavLinks({ azLink, coffeeLink, pilatesLabel, coffeeLabel }: { azLink: string; coffeeLink: string; pilatesLabel: string; coffeeLabel: string }) {
  return (
    <div style={{ marginTop: "2rem", textAlign: "center" }}>
      <a
        href={azLink}
        style={{
          background: "#1a140d",
          border: "1px solid #3a2f2a",
          borderRadius: "4px",
          padding: "0.8rem 1.5rem",
          fontFamily: "Plus Jakarta Sans",
          fontWeight: 500,
          color: "#f5f0e8",
          fontSize: "0.9rem",
          textDecoration: "none",
          marginRight: "1rem",
          transition: "all 0.2s",
        }}
      >
        {pilatesLabel}
      </a>
      <a
        href={coffeeLink}
        style={{
          background: "#1a140d",
          border: "1px solid #3a2f2a",
          borderRadius: "4px",
          padding: "0.8rem 1.5rem",
          fontFamily: "Plus Jakarta Sans",
          fontWeight: 500,
          color: "#f5f0e8",
          fontSize: "0.9rem",
          textDecoration: "none",
          transition: "all 0.2s",
        }}
      >
        {coffeeLabel}
      </a>
    </div>
  )
}