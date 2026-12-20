import { useState } from "react";
import { money } from "../data/catalog";
import { useCart } from "../context/CartContext";

const LINKS = [
  { href: "#menu", label: "Menu" },
  { href: "#passport", label: "Roast log" },
  { href: "#reserve", label: "Reservations" },
];

export function Header() {
  const { count, total, setCartOpen } = useCart();
  const [menuOpen, setMenuOpen] = useState(false);

  function closeMenu() {
    setMenuOpen(false);
  }

  return (
    <header className="sticky top-0 z-30 border-b border-white/10 bg-espresso/95 backdrop-blur-md">
      <div className="mx-auto flex w-[min(1180px,calc(100%-32px))] flex-wrap items-center justify-between gap-x-4 gap-y-3 py-3 sm:py-4">
        <a href="#top" onClick={closeMenu} className="flex min-w-0 items-baseline gap-2 no-underline">
          <span className="whitespace-nowrap font-display text-xl tracking-tight text-cream sm:text-2xl">
            Ember Bloom
          </span>
          <span className="hidden font-mono text-[9px] uppercase tracking-[0.16em] text-cream/65 lg:inline">
            Coffee · Baku
          </span>
        </a>

        <div className="ml-auto flex shrink-0 items-center gap-2">
          <button
            type="button"
            aria-label={menuOpen ? "Close navigation" : "Open navigation"}
            aria-expanded={menuOpen}
            aria-controls="primary-navigation"
            onClick={() => setMenuOpen((open) => !open)}
            className="grid h-10 w-10 place-items-center rounded-full border border-white/15 text-cream md:hidden"
          >
            <span aria-hidden="true" className="text-lg leading-none">{menuOpen ? "×" : "☰"}</span>
          </button>
          <button
            type="button"
            onClick={() => {
              closeMenu();
              setCartOpen(true);
            }}
            className="inline-flex min-h-10 items-center gap-2 rounded-full border border-white/15 bg-cream/5 px-3 py-2 text-cream hover:border-amber focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-amber"
          >
            <span className="grid h-6 min-w-6 place-items-center rounded-full bg-amber px-1.5 font-mono text-[11px] font-semibold text-espresso">
              {count}
            </span>
            <span className="font-mono text-xs">{count ? money(total) : "Order"}</span>
          </button>
        </div>

        <nav
          id="primary-navigation"
          aria-label="Main navigation"
          className={`w-full gap-1 border-t border-white/10 pt-3 text-sm md:ml-auto md:flex md:w-auto md:items-center md:gap-7 md:border-0 md:pt-0 ${
            menuOpen ? "grid grid-cols-1" : "hidden md:flex"
          }`}
        >
          {LINKS.map((link) => (
            <a
              key={link.href}
              href={link.href}
              onClick={closeMenu}
              className="rounded-md px-2 py-2 text-cream/75 transition-colors hover:text-amber focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-amber"
            >
              {link.label}
            </a>
          ))}
          <a
            href="#reserve"
            onClick={closeMenu}
            className="mt-1 inline-flex min-h-10 items-center justify-center rounded-full bg-amber px-4 text-xs font-semibold text-espresso md:hidden"
          >
            Find a table
          </a>
        </nav>
      </div>
    </header>
  );
}
