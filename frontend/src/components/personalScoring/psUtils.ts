export const LETTER_CLS: Record<string, string> = {
  A: "bg-emerald-600 text-white", B: "bg-teal-600 text-white", C: "bg-amber-500 text-white",
  D: "bg-orange-600 text-white", E: "bg-red-600 text-white",
};
export const fmt = (v: number | string | null | undefined, d = 1) =>
  v === null || v === undefined ? "—" : typeof v === "string" ? v : new Intl.NumberFormat("uz-UZ", { maximumFractionDigits: d }).format(v).replace(/,/g, " ");

type ApiErr = { response?: { status?: number; data?: { detail?: string } } };
export const apiDetail = (e: unknown) => (e as ApiErr)?.response?.data?.detail;
export const apiStatus = (e: unknown) => (e as ApiErr)?.response?.status;
