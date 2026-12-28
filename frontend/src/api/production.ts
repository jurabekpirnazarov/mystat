import axiosT from "./baseUrl";

/** MAHSULOT_SAHIFA_DIZAYN.md XH-02: "Ishlab chiqarish: xomashyo va hamkorlar" API (`/api/production/`). */

export interface ProductSummary {
  slug: string;
  name: string;
  icon: string;
  unit: string | null;
  ready: boolean;
}

export interface ProductList {
  updated_at: string | null;
  catalog_total: number | null;
  ready_count: number;
  results: ProductSummary[];
}

export interface SourceRef {
  label: string;
  url: string | null;
}

export interface RegionCount {
  name: string;
  count: number;
}

export interface CountryShare {
  name: string;
  share: number;
}

export interface ProductInput {
  slug: string;
  name: string;
  qty: number | null;
  unit: string;
  share: number | null;
  import_usd?: number | null;
  import_year?: number | null;
  main_country?: string | null;
  main_share?: number | null;
  inner_price?: { value: number; unit: string } | null;
  combined_with?: string | null;
}

export interface InputDetail {
  price?: { value: number; unit: string; product?: string; source?: SourceRef; date?: string; note?: string } | null;
  activity?: { name: string; count: number; date: string; regions: RegionCount[] } | null;
  suppliers?: {
    local?: { found: number } | null;
    importers?: {
      value_usd: number; year: number; growth_pct?: number | null; weight_t?: number | null; note?: string;
      by_year?: { year: number; value_usd: number }[]; by_country?: CountryShare[];
    } | null;
    wholesale?: { count: number; top_region?: RegionCount | null } | null;
    logistics?: { count: number; top_region?: RegionCount | null } | null;
  } | null;
}

export type UnlockReason = "login" | "unavailable" | "no_contacts" | "insufficient" | null;

export interface UnlockState {
  price: number | null;
  hours: number;
  contacts_count: number;
  unlocked: boolean;
  expires_at: string | null;
  balance: number | null;
  reason: UnlockReason;
  free?: "staff" | "active";
}

export interface ProductDetail {
  slug: string;
  name: string;
  icon: string;
  unit: string | null;
  ready: boolean;
  description?: string;
  mxik?: string;
  is_sample?: boolean;
  updated_at?: string | null;
  standard?: { code: string; url: string | null } | null;
  mxik_source?: SourceRef | null;
  price?: {
    value: number; currency: string; unit: string; listings?: number; min?: number; max?: number; date?: string;
    source?: SourceRef;
  } | null;
  kpi?: {
    producers?: { count: number; date: string; by_region: RegionCount[]; note?: string } | null;
    market_size?: { value: number; unit: string; year: number } | null;
    imports?: { value_usd: number; year: number; countries_total?: number; top: CountryShare[] } | null;
    cost?: { value: number; unit: string } | null;
  };
  inputs: ProductInput[];
  qty_source?: string;
  input_details?: Record<string, InputDetail>;
  codes?: { oked?: string[]; hs?: string[]; mxik?: string[] };
  contacts_count: number;
  unlock: UnlockState;
}

export interface ContactRow {
  name: string;
  stir?: string;
  region?: string;
  phone?: string;
  address?: string;
  site?: string;
}

export type ContactGroups = Partial<Record<"local" | "importers" | "wholesale" | "logistics", ContactRow[]>>;

export interface UnlockResult {
  slug: string;
  unlocked: boolean;
  charged: number;
  balance: number | null;
  expires_at: string | null;
  free?: "staff" | "active";
}

export const fetchProducts = async () => (await axiosT.get<ProductList>("/production/products/")).data;

export const fetchProduct = async (slug: string) =>
  (await axiosT.get<ProductDetail>(`/production/products/${encodeURIComponent(slug)}/`)).data;

export const unlockProduct = async (slug: string) =>
  (await axiosT.post<UnlockResult>(`/production/products/${encodeURIComponent(slug)}/unlock/`)).data;

export const fetchProductContacts = async (slug: string) =>
  (await axiosT.get<{ slug: string; contacts: Record<string, ContactGroups> }>(
    `/production/products/${encodeURIComponent(slug)}/contacts/`,
  )).data;

export const downloadEstimate = async (slug: string) => {
  const res = await axiosT.get<Blob>(`/production/products/${encodeURIComponent(slug)}/estimate.xlsx`, { responseType: "blob" });
  const url = URL.createObjectURL(res.data);
  const a = document.createElement("a");
  a.href = url;
  a.download = `smeta-${slug}.xlsx`;
  a.click();
  URL.revokeObjectURL(url);
};

/** "109 ming $", "23 mln $", "51 000 $" */
export function formatUsd(n: number | null | undefined): string {
  if (n == null) return "—";
  if (n >= 1_000_000) return `${trim(n / 1_000_000)} mln $`;
  if (n >= 1_000) return `${trim(n / 1_000)} ming $`;
  return `${n} $`;
}

const trim = (v: number) => (Math.round(v * 10) / 10).toString().replace(".", ",");

/** "320 000" */
export const groupNum = (n: number) => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, " ");

/** "27.12.2026" */
export function formatDate(iso: string | null | undefined): string {
  if (!iso) return "";
  const [y, m, d] = iso.slice(0, 10).split("-");
  return d && m && y ? `${d}.${m}.${y}` : iso;
}
