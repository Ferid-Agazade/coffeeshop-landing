export type MenuCategory = "signature" | "espresso" | "pour" | "pastry";

export type FilterId = "all" | MenuCategory;

export type ShotId = "single" | "double" | "triple";
export type SizeId = "250" | "350" | "450";
export type TempId = "hot" | "ice";
export type MilkId = "whole" | "oat" | "almond" | "coconut" | "none";

export type MenuItem = {
  id: string;
  name: string;
  lot: string;
  category: MenuCategory;
  basePrice: number;
  dose: string;
  brewTemp: string;
  note: string;
  origin?: string;
};

export type CartLine = {
  lineId: string;
  item: MenuItem;
  qty: number;
  shot: ShotId;
  size: SizeId;
  temp: TempId;
  milk: MilkId;
  syrups: string[];
  toppings: string[];
  baristaNote: string;
  unitPrice: number;
};

export type ReadyIn = "10" | "15" | "25";
