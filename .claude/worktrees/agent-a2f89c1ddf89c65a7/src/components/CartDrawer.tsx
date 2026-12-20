import { AnimatePresence, motion } from "framer-motion";
import { money } from "../data/catalog";
import { useCart } from "../context/CartContext";
import { describeLine } from "../lib/pricing";
import type { ReadyIn } from "../types";

const READY: { id: ReadyIn; label: string }[] = [
  { id: "10", label: "10 min" },
  { id: "15", label: "15 min" },
  { id: "25", label: "25 min" },
];

export function CartDrawer() {
  const cart = useCart();

  return (
    <AnimatePresence>
      {cart.cartOpen && (
        <>
          <motion.button
            type="button"
            aria-label="Close order tray"
            className="fixed inset-0 z-40 cursor-default bg-black/65"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => cart.setCartOpen(false)}
          />
          <motion.aside
            role="dialog"
            aria-modal="true"
            aria-labelledby="cart-title"
            className="fixed inset-y-0 right-0 z-50 flex h-dvh w-full max-w-lg flex-col bg-cream text-espresso paper-grain shadow-2xl"
            initial={{ x: "100%" }}
            animate={{ x: 0 }}
            exit={{ x: "100%" }}
            transition={{ type: "spring", damping: 30, stiffness: 280 }}
          >
            <header className="flex shrink-0 items-center justify-between border-b border-espresso/10 px-5 py-4 sm:px-7">
              <div>
                <p className="font-mono text-[10px] uppercase tracking-[0.2em] text-espresso/55">
                  Ember Bloom · pickup
                </p>
                <h2 id="cart-title" className="font-display text-2xl">Your order</h2>
              </div>
              <button
                type="button"
                onClick={() => cart.setCartOpen(false)}
                className="min-h-10 rounded-full border border-espresso/20 px-4 text-sm hover:bg-espresso hover:text-cream focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-amber"
              >
                Close
              </button>
            </header>

            {cart.receipt && cart.orderLink ? (
              <div className="flex flex-1 flex-col justify-center overflow-y-auto px-6 py-8 text-center sm:px-10">
                <p className="font-mono text-[10px] font-semibold uppercase tracking-[0.25em] text-espresso/75">
                  Order message prepared
                </p>
                <p className="mt-4 break-words font-display text-4xl">{cart.receipt}</p>
                <p className="mt-4 text-sm leading-relaxed text-espresso/75">
                  This is a draft reference, not a confirmed order. Open WhatsApp and send the
                  prepared message; the barista will confirm availability and pickup time.
                </p>
                <p className="mt-5 font-mono text-2xl">{money(cart.total)}</p>
                <a
                  href={cart.orderLink}
                  target="_blank"
                  rel="noreferrer"
                  className="mt-7 inline-flex min-h-12 items-center justify-center rounded-full bg-espresso px-6 py-3 text-sm font-semibold text-cream hover:bg-espresso/85 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-amber"
                >
                  Open WhatsApp to send order
                </a>
                <button
                  type="button"
                  onClick={cart.resetOrder}
                  className="mt-4 min-h-11 text-sm text-espresso/70 underline underline-offset-4 hover:text-espresso"
                >
                  Start a new order
                </button>
              </div>
            ) : (
              <>
                <div className="min-h-0 flex-1 space-y-4 overflow-y-auto px-5 py-5 sm:px-7">
                  {cart.lines.length === 0 ? (
                    <p className="border border-dashed border-espresso/25 p-6 text-sm leading-relaxed text-espresso/70">
                      Your tray is empty. Choose a coffee or something from the bakery menu.
                    </p>
                  ) : (
                    cart.lines.map((line) => (
                      <article key={line.lineId} className="border border-espresso/15 bg-white/35 p-4">
                        <div className="flex items-start justify-between gap-3">
                          <div className="min-w-0">
                            <h3 className="break-words font-semibold">{line.item.name}</h3>
                            <p className="mt-1 font-mono text-[10px] uppercase tracking-widest text-espresso/55">
                              {line.item.lot}
                            </p>
                          </div>
                          <p className="shrink-0 font-mono text-sm">
                            {money(line.unitPrice * line.qty)}
                          </p>
                        </div>
                        <ul className="mt-3 space-y-1 text-xs leading-relaxed text-espresso/75">
                          {describeLine({
                            ...line,
                            pastry: line.item.category === "pastry",
                          }).map((detail) => <li key={detail}>{detail}</li>)}
                        </ul>
                        <div className="mt-4 flex items-center gap-3">
                          <button
                            type="button"
                            aria-label={`Remove one ${line.item.name}`}
                            className="grid h-9 w-9 place-items-center rounded-full border border-espresso/20 text-lg hover:bg-espresso hover:text-cream"
                            onClick={() => cart.setQty(line.lineId, line.qty - 1)}
                          >
                            −
                          </button>
                          <span className="min-w-6 text-center font-mono text-sm" aria-live="polite">
                            {line.qty}
                          </span>
                          <button
                            type="button"
                            aria-label={`Add one ${line.item.name}`}
                            disabled={line.qty >= 99}
                            className="grid h-9 w-9 place-items-center rounded-full border border-espresso/20 text-lg hover:bg-espresso hover:text-cream disabled:cursor-not-allowed disabled:opacity-40"
                            onClick={() => cart.setQty(line.lineId, line.qty + 1)}
                          >
                            +
                          </button>
                          <span className="ml-auto text-xs text-espresso/60">Max 99 per item</span>
                        </div>
                      </article>
                    ))
                  )}
                </div>

                <div className="shrink-0 space-y-4 border-t border-espresso/15 bg-cream px-5 pb-[max(1.25rem,env(safe-area-inset-bottom))] pt-5 sm:px-7">
                  <fieldset>
                    <legend className="mb-2 font-mono text-[10px] uppercase tracking-[0.2em] text-espresso/60">
                      Requested pickup
                    </legend>
                    <div className="grid grid-cols-3 gap-2">
                      {READY.map((option) => (
                        <button
                          key={option.id}
                          type="button"
                          aria-pressed={cart.readyIn === option.id}
                          onClick={() => cart.setReadyIn(option.id)}
                          className={`min-h-10 rounded-full border px-2 text-xs transition-colors ${
                            cart.readyIn === option.id
                              ? "border-espresso bg-espresso text-cream"
                              : "border-espresso/20 text-espresso hover:border-espresso/60"
                          }`}
                        >
                          {option.label}
                        </button>
                      ))}
                    </div>
                  </fieldset>

                  <div className="grid grid-cols-[minmax(0,1fr)_auto] gap-2">
                    <label className="block min-w-0">
                      <span className="mb-1 block font-mono text-[10px] uppercase tracking-[0.2em] text-espresso/60">
                        Promo code
                      </span>
                      <input
                        value={cart.promo}
                        onChange={(event) => cart.setPromoInput(event.target.value)}
                        onKeyDown={(event) => {
                          if (event.key === "Enter") {
                            event.preventDefault();
                            cart.applyPromo();
                          }
                        }}
                        placeholder="BLOOM10"
                        autoComplete="off"
                        className="min-h-11 w-full min-w-0 border border-espresso/20 bg-transparent px-3 font-mono text-sm outline-none focus:border-amber focus-visible:ring-2 focus-visible:ring-amber/40"
                      />
                    </label>
                    <button
                      type="button"
                      onClick={cart.applyPromo}
                      className="mt-5 min-h-11 rounded-full border border-espresso/25 px-4 text-xs font-semibold hover:bg-espresso hover:text-cream"
                    >
                      Apply
                    </button>
                  </div>
                  {cart.promoApplied && (
                    <p className="text-xs font-medium text-emerald-800" role="status">
                      BLOOM10 applied: 10% off this order.
                    </p>
                  )}
                  {cart.promoError && <p className="text-xs text-red-800" role="alert">{cart.promoError}</p>}

                  <div className="grid gap-3 sm:grid-cols-2">
                    <label className="block text-sm">
                      Name
                      <input
                        required
                        minLength={2}
                        maxLength={80}
                        value={cart.customerName}
                        onChange={(event) => cart.setCustomerName(event.target.value)}
                        autoComplete="name"
                        className="mt-1 min-h-10 w-full border border-espresso/20 bg-transparent px-3 text-sm outline-none focus:border-amber"
                      />
                    </label>
                    <label className="block text-sm">
                      Phone
                      <input
                        required
                        type="tel"
                        inputMode="tel"
                        maxLength={20}
                        pattern="[+]?[0-9 ()-]{7,20}"
                        placeholder="+994 50 000 00 00"
                        value={cart.customerPhone}
                        onChange={(event) => cart.setCustomerPhone(event.target.value)}
                        autoComplete="tel"
                        className="mt-1 min-h-10 w-full border border-espresso/20 bg-transparent px-3 text-sm outline-none focus:border-amber"
                      />
                    </label>
                  </div>
                  {cart.checkoutError && <p className="text-xs text-red-800" role="alert">{cart.checkoutError}</p>}

                  <dl className="space-y-1 border-t border-espresso/10 pt-3 font-mono text-sm">
                    <div className="flex justify-between"><dt>Subtotal</dt><dd>{money(cart.subtotal)}</dd></div>
                    {cart.discount > 0 && (
                      <div className="flex justify-between text-emerald-800">
                        <dt>BLOOM10 · 10%</dt><dd>−{money(cart.discount)}</dd>
                      </div>
                    )}
                    <div className="flex justify-between text-base font-semibold"><dt>Total</dt><dd>{money(cart.total)}</dd></div>
                  </dl>
                  <button
                    type="button"
                    disabled={!cart.lines.length}
                    onClick={cart.confirm}
                    className="min-h-12 w-full rounded-full bg-espresso px-5 py-3 text-sm font-semibold text-cream hover:bg-espresso/85 disabled:cursor-not-allowed disabled:opacity-40 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-amber"
                  >
                    Prepare order in WhatsApp
                  </button>
                  <p className="text-center text-[11px] leading-relaxed text-espresso/65">
                    No payment is taken on this website. The order is submitted only after you
                    send the WhatsApp message and the barista confirms it.
                  </p>
                </div>
              </>
            )}
          </motion.aside>
        </>
      )}
    </AnimatePresence>
  );
}
