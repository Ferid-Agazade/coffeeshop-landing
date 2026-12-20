export function Footer() {
  return (
    <footer className="border-t border-white/10 py-10">
      <div className="mx-auto flex w-[min(1180px,calc(100%-32px))] flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="font-display text-xl">Ember Bloom Coffee</p>
          <p className="mt-1 font-mono text-[11px] uppercase tracking-[0.2em] text-cream/65">
            Roast room · specialty bar · Baku
          </p>
        </div>
        <p className="max-w-sm text-sm text-cream/65">
          Promo <span className="font-mono text-amber">BLOOM10</span> is 10% off a tray. Lot numbers
          on the board beat anything printed on a takeaway sleeve.
        </p>
      </div>
    </footer>
  );
}
