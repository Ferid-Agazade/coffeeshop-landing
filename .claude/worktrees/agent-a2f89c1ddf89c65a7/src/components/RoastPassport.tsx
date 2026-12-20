import { motion } from "framer-motion";
import { ROAST_LOTS } from "../data/catalog";

export function RoastPassport() {
  return (
    <section id="passport" className="border-b border-white/10 py-16 sm:py-20">
      <div className="mx-auto w-[min(1180px,calc(100%-32px))]">
        <motion.div
          initial={{ opacity: 0, y: 18 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, amount: 0.3 }}
          transition={{ duration: 0.45 }}
        >
          <p className="font-mono text-[10px] uppercase tracking-[0.25em] text-amber">
            03 / Roast log
          </p>
          <h2 className="mt-3 max-w-3xl font-display text-[clamp(2rem,4.5vw,3.4rem)] leading-[1.02]">
            Every lot has a roast record.
          </h2>
          <p className="mt-4 max-w-xl text-sm leading-relaxed text-cream/65">
            Origin, process and roast checkpoints are listed here. Ask at the bar for the current
            brew recipe and tasting notes.
          </p>
        </motion.div>

        <div className="mt-8 grid gap-3 sm:grid-cols-2">
          {ROAST_LOTS.map((lot, index) => (
            <motion.article
              key={lot.lot}
              initial={{ opacity: 0, y: 14 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, amount: 0.15 }}
              transition={{ duration: 0.35, delay: index * 0.04 }}
              className="min-w-0 border border-white/10 bg-white/[0.025] p-4 sm:p-5"
            >
              <div className="flex flex-wrap items-start justify-between gap-2 border-b border-white/10 pb-3">
                <div>
                  <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-amber">
                    {lot.lot}
                  </p>
                  <h3 className="mt-1 font-display text-xl">{lot.origin}</h3>
                </div>
                <span className="border border-white/15 px-2 py-1 font-mono text-[10px] text-cream/70">
                  {lot.process}
                </span>
              </div>
              <dl className="mt-4 grid grid-cols-2 gap-x-4 gap-y-3 text-xs">
                {[
                  ["Altitude", lot.altitude],
                  ["Charge", lot.charge],
                  ["First crack", lot.crack],
                  ["Drop", lot.drop],
                  ["Development", lot.development],
                ].map(([label, value]) => (
                  <div key={label} className="min-w-0">
                    <dt className="font-mono text-[9px] uppercase tracking-[0.12em] text-cream/65">
                      {label}
                    </dt>
                    <dd className="mt-1 break-words text-cream/85">{value}</dd>
                  </div>
                ))}
              </dl>
            </motion.article>
          ))}
        </div>
        <p className="mt-4 text-[11px] leading-relaxed text-cream/65">
          Roast log values are published as supplied by the roastery. Ask staff for the latest production batch.
        </p>
      </div>
    </section>
  );
}
