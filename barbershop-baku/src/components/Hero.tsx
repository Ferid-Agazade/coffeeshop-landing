import React from "react"

export function Hero({ copperGold }: { copperGold: string }) {
  return (
    <header style={{
      background: linear-gradient(135deg, #1a140d 0%, #2d221a 100%),
      borderBottom: `4px solid ${copperGold}`,
      padding: "4rem 2rem",
      textAlign: "center",
      color: "#f5f0e8",
      marginBottom: "3rem",
    }}>
      <h1 style={{ fontFamily: "Fraunces", fontSize: "3rem", fontWeight: 700, margin: "0 0 1rem", letterSpacing: "0.05em" }}>
        {copperGold} Baku Barber Shop
      </h1>
      <p style={{ fontSize: "1.2rem", opacity: 0.8, maxWidth: "600px", "margin": "0 auto" }}>
        Premium men's grooming with copper & gold aesthetics. Hot towels, straight razor shaves, and master craftsmen.
      </p>
    </header>
  )
}