import { AnimatePresence, motion } from "framer-motion";
import type { ReactNode } from "react";
import { MILKS, SHOTS, SIZES, SYRUPS, TEMPS, TOPPINGS, money } from "../data/catalog";
import { useCart } from "../context/CartContext";
import { linePrice } from "../lib/pricing";

function Chip({
  active,
  onClick,
  children,
  dark = false,
}: {
  active: boolean;
  onClick: () => void;
  children: ReactNode;
  dark?: boolean;
}) {
  return (
    <button
      type="button"
      aria-pressed={active}
      onClick={onClick}
      className={`min-w-0 rounded-full border px-3 py-2 text-left text-sm transition-colors focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-amber ${
        active
          ? dark
            ? "border-espresso bg-espresso text-cream"
            : "border-amber bg-amber text-espresso"
          : dark
            ? "border-espresso/20 text-espresso/85 hover:border-espresso/50"
            : "border-white/15 text-cream/80 hover:border-white/40"
      }`}
    >
      {children}
    </button>
  );
}

export function CustomizePanel() {
  const { draft, setDraft, closeCustomize, addDraft } = useCart();
  const pastry = draft?.item.category === "pastry";
  const liveTotal = draft ? linePrice(draft) : 0;

  function toggle(list: string[], id: string): string[] {
    return list.includes(id) ? list.filter((value) => value !== id) : [...list, id];
  }

  return (
    <AnimatePresence>
      {draft && (
        <>
          <motion.button
            type="button"
            aria-label="Close drink customizer"
            className="fixed inset-0 z-40 cursor-default bg-black/65"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={closeCustomize}
          />
          <motion.aside
            role="dialog"
            aria-modal="true"
            aria-labelledby="customize-title"
            className="fixed inset-y-0 right-0 z-50 flex h-dvh w-full max-w-lg flex-col border-l border-white/10 bg-espresso text-cream shadow-2xl"
            initial={{ x: "100%" }}
            animate={{ x: 0 }}
            exit={{ x: "100%" }}
            transition={{ type: "spring", damping: 30, stiffness: 280 }}
          >
            <header className="flex shrink-0 items-start justify-between gap-4 border-b border-white/10 px-5 py-4 sm:px-7">
              <div className="min-w-0">
                <p className="font-mono text-[10px] uppercase tracking-[0.2em] text-amber">
                  Build your drink
                </p>
                <h2 id="customize-title" className="mt-1 break-words font-display text-2xl">
                  {draft.item.name}
                </h2>
                <p className="mt-1 font-mono text-[11px] text-cream/65">
                  {draft.item.lot} · base {money(draft.item.basePrice)} AZN
                </p>
              </div>
              <button
                type="button"
                onClick={closeCustomize}
                className="min-h-10 shrink-0 rounded-full border border-white/20 px-4 text-sm text-cream/80 hover:border-amber hover:text-cream focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-amber"
              >
                Close
              </button>
            </header>

            <div className="min-h-0 flex-1 space-y-7 overflow-y-auto overscroll-contain px-5 py-5 sm:px-7">
              {!pastry && (
                <>
                  <fieldset>
                    <legend className="mb-3 font-mono text-[10px] uppercase tracking-[0.2em] text-cream/65">
                      Espresso dose
                    </legend>
                    <div className="grid grid-cols-1 gap-2">
                      {SHOTS.map((option) => (
                        <Chip
                          key={option.id}
                          active={draft.shot === option.id}
                          onClick={() => setDraft({ shot: option.id })}
                        >
                          <span className="flex items-center justify-between gap-3">
                            <span>{option.label}</span>
                            <span className="shrink-0 font-mono text-[11px]">
                              {option.extra ? `+${money(option.extra)}` : "Included"}
                            </span>
                          </span>
                        </Chip>
                      ))}
                    </div>
                  </fieldset>

                  <fieldset>
                    <legend className="mb-3 font-mono text-[10px] uppercase tracking-[0.2em] text-cream/65">
                      Cup size
                    </legend>
                    <div className="grid grid-cols-3 gap-2">
                      {SIZES.map((option) => (
                        <Chip
                          key={option.id}
                          active={draft.size === option.id}
                          onClick={() => setDraft({ size: option.id })}
                        >
                          <span className="block font-mono">{option.label}</span>
                          <span className="mt-1 block font-mono text-[10px] opacity-75">
                            {option.extra ? `+${money(option.extra)}` : "Base"}
                          </span>
                        </Chip>
                      ))}
                    </div>
                  </fieldset>

                  <fieldset>
                    <legend className="mb-3 font-mono text-[10px] uppercase tracking-[0.2em] text-cream/65">
                      Serve
                    </legend>
                    <div className="grid grid-cols-2 gap-2">
                      {TEMPS.map((option) => (
                        <Chip
                          key={option.id}
                          active={draft.temp === option.id}
                          onClick={() => setDraft({ temp: option.id })}
                        >
                          {option.label}
                        </Chip>
                      ))}
                    </div>
                  </fieldset>

                  <fieldset>
                    <legend className="mb-3 font-mono text-[10px] uppercase tracking-[0.2em] text-cream/65">
                      Milk
                    </legend>
                    <div className="grid grid-cols-2 gap-2">
                      {MILKS.map((option) => (
                        <Chip
                          key={option.id}
                          active={draft.milk === option.id}
                          onClick={() => setDraft({ milk: option.id })}
                        >
                          <span>{option.label}</span>
                          {option.extra > 0 && (
                            <span className="ml-1 whitespace-nowrap font-mono text-[10px]">
                              +{money(option.extra)}
                            </span>
                          )}
                        </Chip>
                      ))}
                    </div>
                  </fieldset>

                  <fieldset>
                    <legend className="mb-3 font-mono text-[10px] uppercase tracking-[0.2em] text-cream/65">
                      Syrups · choose any
                    </legend>
                    <div className="grid gap-2">
                      {SYRUPS.map((option) => (
                        <Chip
                          key={option.id}
                          active={draft.syrups.includes(option.id)}
                          onClick={() => setDraft({ syrups: toggle(draft.syrups, option.id) })}
                        >
                          <span className="flex items-center justify-between gap-3">
                            <span>{option.label}</span>
                            <span className="shrink-0 font-mono text-[11px]">+{money(option.extra)}</span>
                          </span>
                        </Chip>
                      ))}
                    </div>
                  </fieldset>

                  <fieldset>
                    <legend className="mb-3 font-mono text-[10px] uppercase tracking-[0.2em] text-cream/65">
                      Toppings · choose any
                    </legend>
                    <div className="grid gap-2">
                      {TOPPINGS.map((option) => (
                        <Chip
                          key={option.id}
                          active={draft.toppings.includes(option.id)}
                          onClick={() => setDraft({ toppings: toggle(draft.toppings, option.id) })}
                        >
                          <span className="flex items-center justify-between gap-3">
                            <span>{option.label}</span>
                            <span className="shrink-0 font-mono text-[11px]">+{money(option.extra)}</span>
                          </span>
                        </Chip>
                      ))}
                    </div>
                  </fieldset>
                </>
              )}

              {pastry && (
                <p className="border border-white/15 p-4 text-sm leading-relaxed text-cream/75">
                  Bakery item. Add a note if you would like it warmed or served with your coffee.
                </p>
              )}

              <label className="block">
                <span className="mb-2 block font-mono text-[10px] uppercase tracking-[0.2em] text-cream/65">
                  Note for the barista
                </span>
                <textarea
                  value={draft.baristaNote}
                  onChange={(event) => setDraft({ baristaNote: event.target.value.slice(0, 160) })}
                  rows={3}
                  maxLength={160}
                  placeholder="Less ice, extra dry foam…"
                  className="w-full resize-none border border-white/15 bg-white/[0.03] px-3 py-3 text-sm text-cream outline-none placeholder:text-cream/35 focus:border-amber"
                />
                <span className="mt-1 block text-right font-mono text-[10px] text-cream/65">
                  {draft.baristaNote.length}/160
                </span>
              </label>
            </div>

            <footer className="shrink-0 border-t border-white/10 bg-espresso px-5 pb-[max(1.25rem,env(safe-area-inset-bottom))] pt-4 sm:px-7">
              <div className="mb-3 flex items-baseline justify-between gap-4">
                <span className="font-mono text-[10px] uppercase tracking-[0.2em] text-cream/65">
                  Current price
                </span>
                <span className="font-mono text-2xl text-amber">{money(liveTotal)}</span>
              </div>
              <button
                type="button"
                onClick={addDraft}
                className="min-h-12 w-full rounded-full bg-amber px-5 py-3 text-sm font-semibold text-espresso hover:bg-amber/90 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-cream"
              >
                Add to order
              </button>
              <p className="mt-2 text-center text-[10px] text-cream/65">
                Same recipe adds to the existing quantity in your tray.
              </p>
            </footer>
          </motion.aside>
        </>
      )}
    </AnimatePresence>
  );
}
