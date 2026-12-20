import React, { useState } from "react"

export function ScheduleWidget({ t }: { t: any }) {
  const [date, setDate] = useState<Date>(new Date())
  const [time, setTime] = useState<string>("")
  const [selectedDate, setSelectedDate] = useState<string>("")

  const handleSchedule = () => {
    if (!selectedDate || !time) return
    const receipt = `
╔═════════════════════════════════════════════════════════╗
║         BAKU BARBER SHOP — APPOINTMENT RECEIPT        ║
╠═════════════════════════════════════════════════════════╣
║ Service: Select your service                            ║
║ Master: Select your master                              ║
║ Date: ${selectedDate}                                   ║
║ Time: ${time}                                           ║
║=======================================================║
║  Total: ${(25 + 15 + 25) / 3 | 0}–${(35 + 20 + 25) / 3 | 0} AZN   ║
╚════════════════════════════════════════════════════════╝

╔════════════════════════════════════════════════════════╗
║   Send this appointment to your Telegram?            ║
╚════════════════════════════════════════════════════════╝
`.trim()
    alert(receipt)
  }

  return (
    <section style={{ marginBottom: "3rem" }}>
      <h2 style={{ fontFamily: "Fraunces", fontSize: "2rem", fontWeight: 600, marginBottom: "2rem", textAlign: "center" }}>
        {t("scheduleTitle")}
      </h2>
      <div style={{ maxWidth: "600px", margin: "0 auto" }}>
        <div style={{ marginBottom: "1rem" }}>
          <label style={{ display: "block", fontSize: "0.9rem", marginBottom: "0.5rem", color: "#888" }}>
            Select date
          </label>
          <input
            type="date"
            onChange={(e) => setSelectedDate(e.target.value)}
            style={{
              width: "100%",
              padding: "0.5rem",
              background: "#16110e",
              border: "1px solid #3a2f2a",
              borderRadius: "4px",
              color: "#f5f0e8",
              fontFamily: "Plus Jakarta Sans",
            }}
          />
        </div>
        <div style={{ marginBottom: "1rem" }}>
          <label style={{ display: "block", fontSize: "0.9rem", marginBottom: "0.5rem", color: "#888" }}>
            Select time
          </label>
          <input
            type="time"
            onChange={(e) => setTime(e.target.value)}
            style={{
              width: "100%",
              padding: "0.5rem",
              background: "#16110e",
              border: "1px solid #3a2f2a",
              borderRadius: "4px",
              color: "#f5f0e8",
              fontFamily: "Plus Jakarta Sans",
            }}
          />
        </div>
        <button
          onClick={handleSchedule}
          style={{
            width: "100%",
            background: "#c4a618",
            border: "none",
            padding: "1rem",
            borderRadius: "4px",
            fontFamily: "Plus Jakarta Sans",
            fontWeight: 600,
            fontSize: "1rem",
            cursor: "pointer",
            marginTop: "1rem",
          }}
        >
          {t("bookTitle")}
        </button>
      </div>
    </section>
  )
}