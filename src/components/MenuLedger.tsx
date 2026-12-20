import { useMemo, useState } from "react";
import { motion } from "framer-motion";
import { FILTERS, MENU, money } from "../data/catalog";
import { useCart } from "../context/CartContext";
import type { FilterId } from "../types";

export function MenuLedger() {
  const { openCustomize } = useCart();
  const [filter, setFilter] = useState<FilterId>("all");

  const items = useMemo(
    () => (filter === "all" ? MENU : MENU.filter((item) => item.category === filter)),
    [filter],
  );

  const espresso = items.filter((item) => item.category === "espresso");
  const otherItems = items.filter((item) => item.category !== "espresso");

  return (
    <section id="menu" className="border-b border-white/10 py-16 sm:py-20">
      <div className="mx-auto w-[min(1180px,calc(100%-32px))]">
        <div className="flex flex-col gap-5 lg:flex-row lg:items-end lg:justify-between">
          <div className="min-w-0">
            <p className="font-mono text-[10px] uppercase tracking-[0.25em] text-amber">
              02 / Menu
            </p>
            <h2 className="mt-3 max-w-2xl font-display text-[clamp(2rem,5vw,3.5rem)] leading-[1.02]">
              Coffee, with the details left in.
            </h2>
          </div>
          <p className="max-w-sm text-sm leading-relaxed text-cream/70">
            Start with the listed price. Choose the dose, size, milk and additions in the cup
            builder; the total updates before you add it to your order.
          </p>
        </div>

        <div className="mt-7 flex flex-wrap gap-2" role="group" aria-label="Filter menu">
          {FILTERS.map((option) => (
            <button
              key={option.id}
              type="button"
              aria-pressed={filter === option.id}
              onClick={() => setFilter(option.id)}
              className={`min-h-10 rounded-full border px-4 py-2 text-xs transition-colors focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-amber ${
                filter === option.id
                  ? "border-amber bg-amber text-espresso"
                  : "border-white/15 text-cream/75 hover:border-white/40"
              }`}
            >
              {option.label}
            </button>
          ))}
        </div>
        <p className="mt-3 font-mono text-[10px] uppercase tracking-[0.16em] text-cream/65">
          Prices in USD · extras reprice live in Customize Your Cup
        </p>

        {espresso.length > 0 && (
          <div className="mt-8 overflow-hidden border border-white/10">
            <div className="grid grid-cols-[minmax(0,1fr)_auto] gap-3 bg-white/[0.045] px-4 py-3 font-mono text-[9px] uppercase tracking-[0.18em] text-cream/65 sm:grid-cols-[88px_minmax(0,1fr)_auto]">
              <span className="hidden sm:block">Lot</span>
              <span>Espresso bar</span>
              <span className="text-right">From</span>
            </div>
            {espresso.map((item) => (
              <article
                key={item.id}
                className="grid min-w-0 grid-cols-[minmax(0,1fr)_auto] items-center gap-3 border-t border-white/10 px-4 py-4 sm:grid-cols-[88px_minmax(0,1fr)_auto]"
              >
                <span className="hidden font-mono text-[11px] text-amber sm:block">{item.lot}</span>
                <div className="min-w-0">
                  <p className="font-medium">{item.name}</p>
                  <p className="mt-1 text-xs leading-relaxed text-cream/60">{item.note}</p>
                  <p className="mt-2 font-mono text-[9px] text-cream/65 sm:hidden">
                    {item.lot} · {item.dose} · {item.brewTemp}
                  </p>
                  <p className="mt-2 hidden font-mono text-[10px] text-cream/65 sm:block">
                    {item.dose} · {item.brewTemp}
                  </p>
                </div>
                <div className="shrink-0 text-right">
                  <p className="font-mono text-sm">{money(item.basePrice)}</p>
                  <button
                    type="button"
                    onClick={() => openCustomize(item)}
                    className="mt-2 min-h-9 text-xs text-amber underline-offset-4 hover:underline focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-amber"
                  >
                    Customize & Add
                  </button>
                </div>
              </article>
            ))}
          </div>
        )}

        {otherItems.length > 0 && (
          <div className="mt-5 grid min-w-0 gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {otherItems.map((item, index) => {
              const bakery = item.category === "pastry";
              return (
                <motion.article
                  key={item.id}
                  layout
                  initial={{ opacity: 0, y: 12 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.25, delay: Math.min(index * 0.025, 0.12) }}
                  className={`flex min-w-0 flex-col border p-4 sm:p-5 ${
                    bakery
                      ? "border-espresso/10 bg-cream text-espresso paper-grain"
                      : "border-white/10 bg-white/[0.025] text-cream"
                  }`}
                >
                  <div className="flex items-start justify-between gap-3">
                    <p className={`min-w-0 break-words font-mono text-[9px] uppercase tracking-[0.16em] ${
                      bakery ? "text-espresso/55" : "text-amber"
                    }`}>
                      {item.lot}{item.origin ? ` · ${item.origin}` : ""}
                    </p>
                    <span className="shrink-0 font-mono text-sm">{money(item.basePrice)}</span>
                  </div>
                  <h3 className="mt-3 break-words font-display text-2xl leading-tight">{item.name}</h3>
                  <p className={`mt-2 flex-1 text-sm leading-relaxed ${
                    bakery ? "text-espresso/75" : "text-cream/65"
                  }`}>
                    {item.note}
                  </p>
                  <div className={`mt-5 flex flex-wrap items-center justify-between gap-3 border-t pt-3 ${
                    bakery ? "border-espresso/15" : "border-white/10"
                  }`}>
                    <span className={`font-mono text-[10px] ${
                      bakery ? "text-espresso/55" : "text-cream/65"
                    }`}>
                      {item.dose} · {item.brewTemp}
                    </span>
                    <button
                      type="button"
                      onClick={() => openCustomize(item)}
                      className={`min-h-9 text-xs font-semibold underline-offset-4 hover:underline focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-amber ${
                        bakery ? "text-espresso" : "text-amber"
                      }`}
                    >
                      Customize & Add
                    </button>
                  </div>
                </motion.article>
              );
            })}
          </div>
        )}
      </div>
    </section>
  );
}
