import { createContext, useContext, useState, type ReactNode } from "react";
import { money } from "../data/catalog";
import { describeLine, linePrice, roundMoney } from "../lib/pricing";
import type { CartLine, MenuItem, MilkId, ReadyIn, ShotId, SizeId, TempId } from "../types";

export type Draft = {
  item: MenuItem;
  shot: ShotId;
  size: SizeId;
  temp: TempId;
  milk: MilkId;
  syrups: string[];
  toppings: string[];
  baristaNote: string;
};

type CartContextValue = {
  lines: CartLine[];
  draft: Draft | null;
  cartOpen: boolean;
  readyIn: ReadyIn;
  promo: string;
  promoApplied: boolean;
  promoError: string;
  receipt: string | null;
  orderLink: string | null;
  customerName: string;
  customerPhone: string;
  checkoutError: string;
  openCustomize: (item: MenuItem) => void;
  closeCustomize: () => void;
  setDraft: (patch: Partial<Draft>) => void;
  addDraft: () => void;
  setQty: (lineId: string, qty: number) => void;
  setCartOpen: (open: boolean) => void;
  setReadyIn: (value: ReadyIn) => void;
  setPromoInput: (code: string) => void;
  applyPromo: () => void;
  setCustomerName: (name: string) => void;
  setCustomerPhone: (phone: string) => void;
  subtotal: number;
  discount: number;
  total: number;
  count: number;
  confirm: () => void;
  resetOrder: () => void;
};

const CartContext = createContext<CartContextValue | null>(null);
const WHATSAPP_NUMBER = "994504410818";
const MAX_QUANTITY = 99;

function defaultDraft(item: MenuItem): Draft {
  return {
    item,
    shot: "single",
    size: "250",
    temp: item.brewTemp.toLowerCase() === "ice" ? "ice" : "hot",
    milk: item.category === "pour" ? "none" : "whole",
    syrups: [],
    toppings: [],
    baristaNote: "",
  };
}

function sameSelection(a: string[], b: string[]): boolean {
  return [...a].sort().join("|") === [...b].sort().join("|");
}

function sameConfiguration(line: CartLine, draft: Draft): boolean {
  return (
    line.item.id === draft.item.id &&
    line.shot === draft.shot &&
    line.size === draft.size &&
    line.temp === draft.temp &&
    line.milk === draft.milk &&
    sameSelection(line.syrups, draft.syrups) &&
    sameSelection(line.toppings, draft.toppings) &&
    line.baristaNote === draft.baristaNote.trim()
  );
}

function createLineId(): string {
  if (typeof globalThis.crypto?.randomUUID === "function") {
    return globalThis.crypto.randomUUID();
  }
  return `line-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;
}

export function CartProvider({ children }: { children: ReactNode }) {
  const [lines, setLines] = useState<CartLine[]>([]);
  const [draft, setDraftState] = useState<Draft | null>(null);
  const [cartOpen, setCartOpen] = useState(false);
  const [readyIn, setReadyIn] = useState<ReadyIn>("15");
  const [promo, setPromo] = useState("");
  const [promoApplied, setPromoApplied] = useState(false);
  const [promoError, setPromoError] = useState("");
  const [receipt, setReceipt] = useState<string | null>(null);
  const [orderLink, setOrderLink] = useState<string | null>(null);
  const [customerName, setCustomerName] = useState("");
  const [customerPhone, setCustomerPhone] = useState("");
  const [checkoutError, setCheckoutError] = useState("");

  const subtotal = roundMoney(
    lines.reduce((sum, line) => sum + line.unitPrice * line.qty, 0),
  );
  const discount = promoApplied ? roundMoney(subtotal * 0.1) : 0;
  const total = roundMoney(Math.max(0, subtotal - discount));
  const count = lines.reduce((sum, line) => sum + line.qty, 0);

  function updatePromoInput(code: string) {
    setPromo(code);
    setPromoError("");
    setPromoApplied(false);
  }

  function applyPromoCode() {
    const normalized = promo.trim().toUpperCase();
    setPromo(normalized);
    if (normalized === "BLOOM10") {
      setPromoApplied(true);
      setPromoError("");
      return;
    }
    setPromoApplied(false);
    setPromoError(normalized ? "That code is not valid. Check the spelling and try again." : "Enter a promo code first.");
  }

  function addDraft() {
    if (!draft) return;

    const normalizedDraft: Draft = {
      ...draft,
      syrups: [...draft.syrups],
      toppings: [...draft.toppings],
      baristaNote: draft.baristaNote.trim().slice(0, 160),
    };
    const unitPrice = linePrice(normalizedDraft);
    const matchingLine = lines.find((line) => sameConfiguration(line, normalizedDraft));

    if (matchingLine) {
      if (matchingLine.qty >= MAX_QUANTITY) return;
      setLines((current) =>
        current.map((line) =>
          line.lineId === matchingLine.lineId
            ? { ...line, qty: Math.min(MAX_QUANTITY, line.qty + 1) }
            : line,
        ),
      );
    } else {
      setLines((current) => [
        ...current,
        {
          lineId: createLineId(),
          item: normalizedDraft.item,
          qty: 1,
          shot: normalizedDraft.shot,
          size: normalizedDraft.size,
          temp: normalizedDraft.temp,
          milk: normalizedDraft.milk,
          syrups: normalizedDraft.syrups,
          toppings: normalizedDraft.toppings,
          baristaNote: normalizedDraft.baristaNote,
          unitPrice,
        },
      ]);
    }

    setReceipt(null);
    setOrderLink(null);
    setCheckoutError("");
    setDraftState(null);
    setCartOpen(true);
  }

  function confirmOrder() {
    if (!lines.length || receipt) return;

    const cleanName = customerName.trim();
    const cleanPhone = customerPhone.trim();
    if (cleanName.length < 2) {
      setCheckoutError("Enter a name with at least 2 characters.");
      return;
    }
    if (!/^\+?[\d\s()-]{7,20}$/.test(cleanPhone)) {
      setCheckoutError("Enter a valid phone number, including the country code.");
      return;
    }

    const stamp = new Date();
    const reference = `EB-${String(stamp.getDate()).padStart(2, "0")}${String(
      stamp.getHours() * 60 + stamp.getMinutes(),
    ).padStart(4, "0")}-${String(stamp.getSeconds()).padStart(2, "0")}`;

    const orderLines = lines.map((line) => {
      const details = describeLine({
        ...line,
        pastry: line.item.category === "pastry",
      });
      return [
        `${line.qty} × ${line.item.name} — ${money(line.unitPrice * line.qty)}`,
        ...details.map((detail) => `  • ${detail}`),
      ].join("\n");
    });

    const message = [
      "Hello Ember Bloom Coffee. I would like to place this pickup order:",
      `Reference: ${reference}`,
      `Name: ${cleanName}`,
      `Phone: ${cleanPhone}`,
      `Pickup estimate requested: ${readyIn} minutes`,
      "",
      ...orderLines,
      "",
      `Subtotal: ${money(subtotal)}`,
      promoApplied ? `BLOOM10 discount: -${money(discount)}` : "Promo: none",
      `Total: ${money(total)}`,
      "",
      "Please confirm the order and pickup time.",
    ].join("\n");

    setReceipt(reference);
    setOrderLink(`https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(message)}`);
    setCheckoutError("");
  }

  function resetOrder() {
    setLines([]);
    setReceipt(null);
    setOrderLink(null);
    setPromo("");
    setPromoApplied(false);
    setPromoError("");
    setReadyIn("15");
    setCustomerName("");
    setCustomerPhone("");
    setCheckoutError("");
    setCartOpen(false);
  }

  const value: CartContextValue = {
    lines,
    draft,
    cartOpen,
    readyIn,
    promo,
    promoApplied,
    promoError,
    receipt,
    orderLink,
    customerName,
    customerPhone,
    checkoutError,
    openCustomize: (item) => setDraftState(defaultDraft(item)),
    closeCustomize: () => setDraftState(null),
    setDraft: (patch) => setDraftState((previous) => (previous ? { ...previous, ...patch } : previous)),
    addDraft,
    setQty: (lineId, quantity) => {
      const safeQuantity = Math.max(0, Math.min(MAX_QUANTITY, Math.floor(quantity)));
      setLines((current) =>
        current
          .map((line) => (line.lineId === lineId ? { ...line, qty: safeQuantity } : line))
          .filter((line) => line.qty > 0),
      );
    },
    setCartOpen,
    setReadyIn,
    setPromoInput: updatePromoInput,
    applyPromo: applyPromoCode,
    setCustomerName: (name) => {
      setCustomerName(name);
      setCheckoutError("");
    },
    setCustomerPhone: (phone) => {
      setCustomerPhone(phone);
      setCheckoutError("");
    },
    subtotal,
    discount,
    total,
    count,
    confirm: confirmOrder,
    resetOrder,
  };

  return <CartContext.Provider value={value}>{children}</CartContext.Provider>;
}

export function useCart(): CartContextValue {
  const context = useContext(CartContext);
  if (!context) throw new Error("useCart must be used inside CartProvider");
  return context;
}
