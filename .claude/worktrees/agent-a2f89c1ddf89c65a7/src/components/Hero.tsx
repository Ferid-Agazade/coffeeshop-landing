import { motion } from "framer-motion";
import { MENU, WEEK_BEAN } from "../data/catalog";
import { useCart } from "../context/CartContext";

const HEADLINE = [
  "Roasted with intent.",
  "Served with clarity.",
];

export function Hero() {
  const { openCustomize } = useCart();
  const weekItem = MENU.find((item) => item.id === WEEK_BEAN.itemId);

  return (
    <section id="top" className="relative isolate overflow-hidden border-b border-white/10">
      <div className="pointer-events-none absolute inset-0 ledger-rule opacity-70" />
      <div className="relative mx-auto grid w-[min(1180px,calc(100%-32px))] gap-10 py-14 sm:py-18 lg:grid-cols-[1.05fr_0.95fr] lg:gap-12 lg:py-24">
        <div className="min-w-0 self-center">
          <p className="font-mono text-[10px] uppercase tracking-[0.24em] text-amber sm:text-[11px]">
            Specialty coffee · Baku
          </p>
          <h1 className="mt-5 max-w-3xl font-display text-[clamp(2.7rem,8vw,5.6rem)] leading-[0.94] tracking-[-0.045em] text-cream">
            {HEADLINE.map((line, index) => (
              <span key={line} className={`block ${index === 1 ? "italic text-amber" : ""}`}>
                {line}
              </span>
            ))}
          </h1>
          <p className="mt-7 max-w-xl text-sm leading-7 text-cream/75 sm:text-base">
            Single-origin filter, carefully dialled espresso and a short list of house drinks.
            Choose the coffee, adjust the recipe, and see every extra before it reaches the tray.
          </p>
          <div className="mt-7 flex flex-wrap gap-3">
            <a
              href="#menu"
              className="inline-flex min-h-12 items-center justify-center rounded-full bg-amber px-5 py-3 text-sm font-semibold text-espresso hover:bg-amber/90 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-cream"
            >
              Browse the menu
            </a>
            <a
              href="#passport"
              className="inline-flex min-h-12 items-center justify-center rounded-full border border-white/20 px-5 py-3 text-sm text-cream/85 hover:border-amber hover:text-amber focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-amber"
            >
              View roast log
            </a>
          </div>
        </div>

        <motion.aside
          className="relative min-w-0 self-end"
          initial={{ opacity: 0, y: 12 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, amount: 0.2 }}
          transition={{ duration: 0.45 }}
        >
          <div className="absolute -left-4 -top-5 hidden font-mono text-[9px] uppercase tracking-[0.25em] text-cream/65 lg:block">
            Current lot · field notes
          </div>
          <div className="overflow-hidden border border-espresso/10 bg-cream text-espresso paper-grain shadow-[0_24px_70px_rgba(0,0,0,0.36)]">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-espresso/15 px-4 py-3 font-mono text-[9px] uppercase tracking-[0.18em] sm:px-5">
              <span>Featured filter coffee</span>
              <span>{WEEK_BEAN.lot}</span>
            </div>
            <div className="grid gap-4 px-4 py-5 sm:grid-cols-[1fr_auto] sm:px-5 sm:py-6">
              <div className="min-w-0">
                <p className="font-display text-3xl leading-tight sm:text-4xl">{WEEK_BEAN.farm}</p>
                <p className="mt-2 text-sm leading-relaxed text-espresso/70">
                  Washed Sidama, brewed as a V60 while this lot is on the bar.
                </p>
              </div>
              <div className="grid h-20 w-20 place-items-center justify-self-start rounded-full border border-dashed border-espresso/35 text-center font-mono text-[9px] uppercase leading-relaxed tracking-widest sm:justify-self-end">
                Roast
                <br />
                record
              </div>
            </div>
            <dl className="grid grid-cols-2 border-t border-espresso/15 font-mono text-[10px] sm:grid-cols-4">
              {[
                ["Altitude", WEEK_BEAN.altitude],
                ["Process", WEEK_BEAN.process],
                ["Density", WEEK_BEAN.density],
                ["Drop temp", WEEK_BEAN.dropTemp],
              ].map(([label, value]) => (
                <div key={label} className="min-w-0 border-b border-r border-espresso/10 px-3 py-3 last:border-r-0 sm:border-b-0 sm:px-4">
                  <dt className="text-[9px] uppercase tracking-[0.12em] text-espresso/55">{label}</dt>
                  <dd className="mt-1 break-words leading-relaxed text-espresso">{value}</dd>
                </div>
              ))}
            </dl>
            <div className="flex flex-wrap gap-2 border-t border-espresso/15 px-4 py-3 sm:px-5">
              {WEEK_BEAN.descriptors.map((descriptor) => (
                <span key={descriptor} className="border border-espresso/20 px-2 py-1 font-mono text-[9px] uppercase tracking-wider">
                  {descriptor}
                </span>
              ))}
            </div>
            <button
              type="button"
              disabled={!weekItem}
              className="min-h-14 w-full bg-espresso px-4 py-4 text-left text-sm font-semibold text-cream hover:bg-espresso/90 disabled:opacity-50 sm:px-5"
              onClick={() => weekItem && openCustomize(weekItem)}
            >
              Build this coffee into a cup
              <span className="mt-1 block font-mono text-[9px] font-normal uppercase tracking-[0.16em] text-cream/60">
                Opens the drink customizer · {WEEK_BEAN.lot}
              </span>
            </button>
          </div>
        </motion.aside>
      </div>
    </section>
  );
}
