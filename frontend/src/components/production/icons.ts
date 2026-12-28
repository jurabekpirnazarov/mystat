import type { LucideIcon } from "lucide-react";
import { Box, BrickWall, Cookie, Cylinder, Layers, Package, Shirt, Wine } from "lucide-react";

/** Backend `icon` kaliti -> ikonka (XH-03). Noma'lum kalit — `Package`. */
const ICONS: Record<string, LucideIcon> = {
  layers: Layers, package: Package, brick: BrickWall, box: Box, pipe: Cylinder, cookie: Cookie, shirt: Shirt, wine: Wine,
};

export const productIcon = (key: string | null | undefined): LucideIcon => ICONS[key ?? ""] ?? Package;
