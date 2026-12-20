import React from "react"

export function Container({ children }: { children: React.ReactNode }) {
  return <div style={{ maxWidth: "800px", margin: "0 auto", padding: "2rem" }}>{children}</div>
}