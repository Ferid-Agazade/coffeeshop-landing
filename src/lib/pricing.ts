import { MILKS, SHOTS, SIZES, SYRUPS, TOPPINGS } from "../data/catalog";
import type { MenuItem, MilkId, ShotId, SizeId, TempId } from "../types";

export function roundMoney(value: number): number {
  return Math.round((value + Number.EPSILON) * 100) / 100;
}

export function linePrice(opts: {
  item: MenuItem;
  shot: ShotId;
  size: SizeId;
  temp: TempId;
  milk: MilkId;
  syrups: string[];
  toppings: string[];
}): number {
  if (opts.item.category === "pastry") return roundMoney(opts.item.basePrice);

  const shot = SHOTS.find((option) => option.id === opts.shot)?.extra ?? 0;
  const size = SIZES.find((option) => option.id === opts.size)?.extra ?? 0;
  const milk = MILKS.find((option) => option.id === opts.milk)?.extra ?? 0;
  const syrup = opts.syrups.reduce(
    (sum, id) => sum + (SYRUPS.find((option) => option.id === id)?.extra ?? 0),
    0,
  );
  const topping = opts.toppings.reduce(
    (sum, id) => sum + (TOPPINGS.find((option) => option.id === id)?.extra ?? 0),
    0,
  );

  return roundMoney(opts.item.basePrice + shot + size + milk + syrup + topping);
}

export function describeLine(opts: {
  shot: ShotId;
  size: SizeId;
  temp: TempId;
  milk: MilkId;
  syrups: string[];
  toppings: string[];
  baristaNote: string;
  pastry: boolean;
}): string[] {
  if (opts.pastry) {
    return opts.baristaNote ? [`Note: ${opts.baristaNote}`] : ["Served as plated"];
  }

  const shot = SHOTS.find((option) => option.id === opts.shot)?.label ?? opts.shot;
  const size = SIZES.find((option) => option.id === opts.size)?.label ?? opts.size;
  const temperature = opts.temp === "hot" ? "Hot" : "Over ice";
  const milk = MILKS.find((option) => option.id === opts.milk)?.label ?? opts.milk;

  const syrups: string[] = [];
  for (const id of opts.syrups) {
    const label = SYRUPS.find((option) => option.id === id)?.label;
    if (label) syrups.push(label);
  }

  const toppings: string[] = [];
  for (const id of opts.toppings) {
    const label = TOPPINGS.find((option) => option.id === id)?.label;
    if (label) toppings.push(label);
  }

  const parts = [shot, size, temperature, `Milk: ${milk}`];
  if (syrups.length) parts.push(`Syrup: ${syrups.join(", ")}`);
  if (toppings.length) parts.push(`Topping: ${toppings.join(", ")}`);
  if (opts.baristaNote.trim()) parts.push(`Barista note: ${opts.baristaNote.trim()}`);
  return parts;
}
