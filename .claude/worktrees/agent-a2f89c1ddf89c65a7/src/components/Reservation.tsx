import { useMemo, useState, type FormEvent } from "react";
import { motion } from "framer-motion";

const ZONES = [
  { id: "roastery", label: "Roastery bar", detail: "Counter seats beside the espresso machine." },
  { id: "window", label: "Window tables", detail: "Street-facing two- and four-seat tables." },
  { id: "courtyard", label: "Quiet courtyard", detail: "Outdoor seating; weather permitting." },
];

const TIME_SLOTS = [
  "08:00", "08:30", "09:00", "09:30", "10:00", "10:30",
  "11:00", "11:30", "12:00", "12:30", "13:00", "13:30",
  "14:00", "14:30", "15:00", "15:30", "16:00", "16:30",
  "17:00", "17:30", "18:00", "18:30",
];

const WHATSAPP_NUMBER = "994504410818";

function localDateString(date: Date): string {
  const local = new Date(date.getTime() - date.getTimezoneOffset() * 60_000);
  return local.toISOString().slice(0, 10);
}

function validPhone(phone: string): boolean {
  return /^\+?[\d\s()-]{7,20}$/.test(phone.trim());
}

type PreparedRequest = {
  url: string;
  reference: string;
  date: string;
  time: string;
  zone: string;
  party: string;
};

export function Reservation() {
  const today = useMemo(() => localDateString(new Date()), []);
  const [zone, setZone] = useState(ZONES[0].id);
  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [party, setParty] = useState("2");
  const [date, setDate] = useState("");
  const [time, setTime] = useState("");
  const [error, setError] = useState("");
  const [prepared, setPrepared] = useState<PreparedRequest | null>(null);
  const currentTime = new Date().toTimeString().slice(0, 5);
  const availableTimes = date === today
    ? TIME_SLOTS.filter((slot) => slot > currentTime)
    : TIME_SLOTS;

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const cleanName = name.trim();

    if (cleanName.length < 2) {
      setError("Enter your name (at least 2 characters).");
      return;
    }
    if (!validPhone(phone)) {
      setError("Enter a valid phone number with country code.");
      return;
    }
    if (!date || date < today) {
      setError("Choose today or a future date.");
      return;
    }
    if (!availableTimes.includes(time)) {
      setError("Choose a future time from the available time options.");
      return;
    }

    const selectedZone = ZONES.find((entry) => entry.id === zone);
    if (!selectedZone) {
      setError("Choose a seating area.");
      return;
    }

    const reference = `EB-R-${Date.now().toString(36).toUpperCase()}`;
    const message = [
      "Hello Ember Bloom Coffee. Please check this table reservation request:",
      `Reference: ${reference}`,
      `Name: ${cleanName}`,
      `Phone: ${phone.trim()}`,
      `Guests: ${party}`,
      `Date: ${date}`,
      `Time: ${time}`,
      `Area: ${selectedZone.label}`,
      "",
      "Please confirm whether this table is available.",
    ].join("\n");

    setPrepared({
      url: `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(message)}`,
      reference,
      date,
      time,
      zone: selectedZone.label,
      party,
    });
    setError("");
  }

  return (
    <section id="reserve" className="border-t border-white/10 py-16 sm:py-20">
      <div className="mx-auto grid w-[min(1180px,calc(100%-32px))] gap-8 lg:grid-cols-[0.85fr_1.15fr] lg:gap-14">
        <motion.div
          initial={{ opacity: 0, y: 18 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, amount: 0.3 }}
          transition={{ duration: 0.45 }}
        >
          <p className="font-mono text-[10px] uppercase tracking-[0.25em] text-amber">
            04 / Reservations
          </p>
          <h2 className="mt-3 max-w-xl font-display text-[clamp(2rem,5vw,3.5rem)] leading-[1.02]">
            Save a seat at the bar.
          </h2>
          <p className="mt-5 max-w-md text-sm leading-relaxed text-cream/70">
            Tell us when you are coming and which area you prefer. The team will check the
            reservation book and reply to confirm the table.
          </p>
          <div className="mt-8 space-y-1 font-mono text-xs leading-relaxed text-cream/65">
            <p>Daily · 08:00–19:00</p>
            <p>Kiçik Qala 9, Baku</p>
            <p>+994 50 441 08 18</p>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 18 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, amount: 0.25 }}
          transition={{ duration: 0.45, delay: 0.05 }}
          className="min-w-0 border border-white/10 bg-cream p-5 text-espresso paper-grain sm:p-7"
        >
          {prepared ? (
            <div className="flex min-h-[420px] flex-col justify-center">
              <p className="font-mono text-[10px] font-semibold uppercase tracking-[0.22em] text-emerald-800">
                Request prepared
              </p>
              <h3 className="mt-3 break-words font-display text-3xl">One more step.</h3>
              <p className="mt-3 text-sm leading-relaxed text-espresso/75">
                Your request is not a confirmed booking yet. Open WhatsApp and send it to the
                café; the team will reply after checking the table.
              </p>
              <dl className="mt-6 grid grid-cols-2 gap-3 border-y border-espresso/10 py-4 text-sm">
                <div><dt className="text-espresso/55">Reference</dt><dd className="mt-1 break-all font-mono">{prepared.reference}</dd></div>
                <div><dt className="text-espresso/55">Guests</dt><dd className="mt-1">{prepared.party}</dd></div>
                <div><dt className="text-espresso/55">Date & time</dt><dd className="mt-1">{prepared.date} · {prepared.time}</dd></div>
                <div><dt className="text-espresso/55">Area</dt><dd className="mt-1">{prepared.zone}</dd></div>
              </dl>
              <a
                href={prepared.url}
                target="_blank"
                rel="noreferrer"
                className="mt-6 inline-flex min-h-12 items-center justify-center rounded-full bg-espresso px-6 py-3 text-sm font-semibold text-cream hover:bg-espresso/85 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-amber"
              >
                Send request in WhatsApp
              </a>
              <button
                type="button"
                onClick={() => setPrepared(null)}
                className="mt-4 min-h-10 text-sm text-espresso/65 underline underline-offset-4 hover:text-espresso"
              >
                Edit request
              </button>
            </div>
          ) : (
            <form onSubmit={submit} noValidate>
              <fieldset>
                <legend className="mb-3 font-mono text-[10px] uppercase tracking-[0.2em] text-espresso/60">
                  Preferred seating area
                </legend>
                <div className="grid gap-2 sm:grid-cols-3">
                  {ZONES.map((option) => (
                    <button
                      key={option.id}
                      type="button"
                      aria-pressed={zone === option.id}
                      onClick={() => setZone(option.id)}
                      className={`min-w-0 border p-3 text-left transition-colors focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-amber ${
                        zone === option.id
                          ? "border-espresso bg-espresso text-cream"
                          : "border-espresso/20 text-espresso hover:border-espresso/60"
                      }`}
                    >
                      <span className="block text-sm font-semibold">{option.label}</span>
                      <span className={`mt-1 block text-xs leading-relaxed ${
                        zone === option.id ? "text-cream/75" : "text-espresso/70"
                      }`}>{option.detail}</span>
                    </button>
                  ))}
                </div>
              </fieldset>

              <div className="mt-5 grid gap-4 sm:grid-cols-2">
                <label className="block min-w-0 text-sm">
                  Your name
                  <input
                    required
                    minLength={2}
                    maxLength={80}
                    autoComplete="name"
                    value={name}
                    onChange={(event) => setName(event.target.value)}
                    className="mt-1 min-h-11 w-full min-w-0 border border-espresso/20 bg-transparent px-3 outline-none focus:border-amber"
                  />
                </label>
                <label className="block min-w-0 text-sm">
                  Phone number
                  <input
                    required
                    type="tel"
                    inputMode="tel"
                    autoComplete="tel"
                    maxLength={20}
                    placeholder="+994 50 000 00 00"
                    value={phone}
                    onChange={(event) => setPhone(event.target.value)}
                    className="mt-1 min-h-11 w-full min-w-0 border border-espresso/20 bg-transparent px-3 outline-none focus:border-amber"
                  />
                </label>
                <label className="block min-w-0 text-sm">
                  Date
                  <input
                    required
                    type="date"
                    min={today}
                    value={date}
                    onChange={(event) => {
                      setDate(event.target.value);
                      setTime("");
                    }}
                    className="mt-1 min-h-11 w-full min-w-0 border border-espresso/20 bg-transparent px-3 outline-none focus:border-amber"
                  />
                </label>
                <label className="block min-w-0 text-sm">
                  Time
                  <select
                    required
                    value={time}
                    onChange={(event) => setTime(event.target.value)}
                    className="mt-1 min-h-11 w-full min-w-0 border border-espresso/20 bg-cream px-3 outline-none focus:border-amber"
                  >
                    <option value="">Choose a time</option>
                    {availableTimes.map((slot) => <option key={slot} value={slot}>{slot}</option>)}
                  </select>
                  {date === today && availableTimes.length === 0 && (
                    <span className="mt-1 block text-xs text-espresso/65">
                      There are no later time slots today. Choose another date.
                    </span>
                  )}
                </label>
                <label className="block min-w-0 text-sm sm:col-span-2">
                  Number of guests
                  <select
                    value={party}
                    onChange={(event) => setParty(event.target.value)}
                    className="mt-1 min-h-11 w-full border border-espresso/20 bg-cream px-3 outline-none focus:border-amber"
                  >
                    {Array.from({ length: 8 }, (_, index) => String(index + 1)).map((number) => (
                      <option key={number} value={number}>
                        {number} {number === "1" ? "guest" : "guests"}
                      </option>
                    ))}
                  </select>
                </label>
              </div>

              {error && <p role="alert" className="mt-4 text-sm text-red-800">{error}</p>}
              <button
                type="submit"
                className="mt-6 min-h-12 w-full rounded-full bg-espresso px-5 py-3 text-sm font-semibold text-cream hover:bg-espresso/85 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-amber"
              >
                Prepare reservation request
              </button>
              <p className="mt-3 text-center text-xs leading-relaxed text-espresso/65">
                This form prepares a WhatsApp request. A table is booked only after the café replies.
              </p>
            </form>
          )}
        </motion.div>
      </div>
    </section>
  );
}
