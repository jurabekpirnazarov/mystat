import axiosT from "./baseUrl";

export type AjType = "bank" | "insurer" | "nonfin";
export type AjMode = "real" | "demo";

export interface AjRow {
  id: string;
  name: string;
  type: AjType;
  type_label: string;
  sector: string;
  region: string;
  listed: boolean;
  ticker: string;
  data_date: string | null;
  status: string;
  synthetic_company: boolean;
  score: number | null;
  letter: string | null;
  coverage: number;
  indicative: boolean;
  real_share: number | null;
  rank_in_type: number | null;
  rated_in_type: number | null;
}

export interface AjSummary {
  companies: number;
  scored: number;
  rated: number;
  avg_score: number | null;
  letters: Record<string, number>;
  indicative: number;
  by_type: Record<AjType, { label: string; count: number; scored: number }>;
}

export interface AjListResponse {
  mode: AjMode;
  demo_allowed: boolean;
  model_version: string;
  summary: AjSummary;
  regions: string[];
  results: AjRow[];
}

export interface AjFactor {
  key: string;
  label: string;
  weight: number;
  basis: string;
  score: number | null;
  contribution: number | null;
}

export interface AjIndicator {
  key: string;
  label: string;
  factor: string;
  value: number | string | null;
  score: number | null;
  source: "Real" | "Hisoblangan" | "Sintetik" | null;
  source_url: string | null;
  period: string | null;
  unit: string | null;
  fetched_at: string | null;
  standard: string;
  expert: boolean;
  used: boolean;
}

export interface AjCard {
  model_version: string;
  mode: AjMode;
  score: number | null;
  base_score: number | null;
  penalty: number;
  coverage: number;
  real_share: number | null;
  letter: string | null;
  indicative: boolean;
  factors: AjFactor[];
  indicators: AjIndicator[];
  flags: { text: string; source: "R" | "S" }[];
  synthetic?: boolean;
  variant?: number;
}

export interface AjDetail {
  mode: AjMode;
  demo_allowed: boolean;
  company: AjRow;
  stir: string;
  isin: string;
  card: AjCard | null;
  checks: string[];
  report: { url: string; excel_url: string; published: string | null } | null;
  peers: { id: string; name: string; score: number; letter: string | null }[];
}

const BASE = "/aj-scoring/";

export const fetchAjCompanies = async (p: {
  q?: string; type?: AjType | ""; region?: string; ordering?: string; mode: AjMode;
}) => {
  const params: Record<string, string> = { mode: p.mode, ordering: p.ordering || "-score" };
  if (p.q) params.q = p.q;
  if (p.type) params.type = p.type;
  if (p.region) params.region = p.region;
  return (await axiosT.get<AjListResponse>(`${BASE}companies/`, { params })).data;
};

export const fetchAjCompany = async (id: string, mode: AjMode) =>
  (await axiosT.get<AjDetail>(`${BASE}companies/${encodeURIComponent(id)}/`, { params: { mode } })).data;

export const simulateAj = async (id: string, variant = 1) =>
  (await axiosT.post<{ company: string; card: AjCard }>(
    `${BASE}companies/${encodeURIComponent(id)}/simulate/`, { variant })).data;
