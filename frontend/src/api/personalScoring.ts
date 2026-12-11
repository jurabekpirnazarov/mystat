import axiosT from "./baseUrl";

const BASE = "/personal-scoring/";

export interface PsFactor { key: string; label: string; weight: number; source: string; basis: string; score: number | null; contribution: number | null }
export interface PsIndicator { key: string; label: string; factor: string; unit: string; value: number | string | null; score: number | null; basis: string; source: string; origin: string; manageable: boolean }
export interface PsCard {
  model_version: string; score: number | null; letter: string | null; base_score: number | null; penalty: number;
  cap: { max: number; reason: string } | null; coverage: number; factors: PsFactor[]; indicators: PsIndicator[];
  flags: string[]; advice: { key: string; label: string; score: number; text: string }[];
}
export interface PsMember { role: string; age: number; status: string; sector: string | null; industry: string | null; income: number }
export interface PsBlock { t: string; src: string; rows: [string, string | number | null][] }
export interface PsPerson {
  id: string; type: string; region: string; age?: number; birth_date?: string; work_pattern: string;
  household: [string, string | number][]; members: PsMember[]; blocks: PsBlock[]; per_capita: number; income_ratio: number;
}
export interface PsMe { authenticated: boolean; demo?: boolean; asof?: string; person?: PsPerson; card?: PsCard; rank_hint?: { better_than: number; sample: number } | null }
export interface PsRow { id: string; type: string; region: string; score: number | null; letter: string | null; coverage: number; per_capita: number; income_ratio: number; has_credit: boolean; open_cases: number; capped: boolean; rank: number | null; rank_of: number | null }
export interface PsSummary { asof: string; persons: number; scored: number; avg_score: number | null; letters: Record<string, number>; no_credit_history: number; open_cases: number; capped: number; by_type: Record<string, number>; regions: string[] }
export interface PsDetail extends PsPerson, Omit<PsRow, "id" | "type" | "region" | "per_capita" | "income_ratio"> { card: PsCard; main_role: string; main_age: number }
export interface PsMethodology {
  version: string; min_consumption: number; factors: PsFactor[]; caps: { rule: string; max: number }[];
  indicators: { key: string; label: string; factor: string; unit: string; thresholds: [number, number][] | null; categories: Record<string, number> | null; basis: string; source: string }[];
  flags: string[]; excluded: string[]; note: string; demo: boolean;
}

export const fetchPsMe = async () => (await axiosT.get<PsMe>(`${BASE}me/score/`)).data;
export const psLogin = async (passport: string, birth_date: string) =>
  (await axiosT.post<PsMe>(`${BASE}me/login/`, { passport, birth_date })).data;
export const psLogout = async () => (await axiosT.post(`${BASE}me/logout/`)).data;
export const psDispute = async (block: string, comment: string) =>
  (await axiosT.post<{ id: number; status: string; source_system: string }>(`${BASE}me/dispute/`, { block, comment })).data;
export const fetchPsMethodology = async () => (await axiosT.get<PsMethodology>(`${BASE}methodology/`)).data;
export const fetchPsSummary = async () => (await axiosT.get<PsSummary>(`${BASE}analytics/summary/`)).data;
export const fetchPsSample = async (params: { q?: string; type?: string; region?: string; sort?: string }) =>
  (await axiosT.get<{ count: number; results: PsRow[] }>(`${BASE}analytics/sample/`, { params })).data;
export const fetchPsCard = async (code: string) =>
  (await axiosT.get<PsDetail>(`${BASE}analytics/sample/${encodeURIComponent(code)}/`)).data;
