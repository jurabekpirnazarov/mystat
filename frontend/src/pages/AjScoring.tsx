import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { AlertTriangle, Building2, ExternalLink, FlaskConical, Gauge, Info, RefreshCw, Search, ShieldCheck, Sparkles } from "lucide-react";
import {
  fetchAjCompanies, fetchAjCompany, simulateAj,
  type AjCard, type AjMode, type AjRow, type AjType,
} from "../api/ajScoring";
import useApi from "../hooks/useApi";
import { EmptyState, ErrorState, PageHeader, Skeleton, StatCard } from "../components/ui";

const LETTER_CLS: Record<string, string> = {
  A: "bg-emerald-600 text-white", B: "bg-teal-600 text-white", C: "bg-amber-500 text-white",
  D: "bg-orange-600 text-white", E: "bg-red-600 text-white",
};
const LETTER_STROKE: Record<string, string> = { A: "#059669", B: "#0d9488", C: "#f59e0b", D: "#ea580c", E: "#dc2626" };
const TYPES: { key: AjType | ""; label: string }[] = [
  { key: "", label: "Hammasi" }, { key: "bank", label: "Bank" }, { key: "insurer", label: "Sug'urta" }, { key: "nonfin", label: "Nomoliyaviy" },
];
const fmt = (v: number | string | null, d = 2) =>
  v === null || v === undefined ? "—" : typeof v === "string" ? v : new Intl.NumberFormat("uz-UZ", { maximumFractionDigits: d }).format(v).replace(/,/g, " ");
const pct = (x: number) => `${Math.round(x * 100)}%`;

function LetterBadge({ letter, indicative, size = "sm" }: { letter: string | null; indicative?: boolean; size?: "sm" | "lg" }) {
  const cls = size === "lg" ? "h-10 min-w-10 text-lg px-2" : "h-6 min-w-6 text-xs px-1.5";
  if (letter) return <span className={`inline-flex items-center justify-center rounded-md font-bold ${cls} ${LETTER_CLS[letter]}`}>{letter}</span>;
  if (indicative) return <span className={`inline-flex items-center justify-center rounded-md border border-dashed border-gray-400 text-gray-500 ${cls}`} title="Qamrov 60% dan kam: reyting harfi berilmaydi">ind.</span>;
  return <span className={`inline-flex items-center justify-center rounded-md bg-gray-100 dark:bg-gray-700 text-gray-400 ${cls}`}>—</span>;
}

/** Yarim doira shkala: 0–100 */
function ScoreGauge({ score, letter, synthetic }: { score: number | null; letter: string | null; synthetic?: boolean }) {
  const r = 70, c = Math.PI * r, v = Math.max(0, Math.min(100, score ?? 0));
  const color = synthetic ? "#7c3aed" : letter ? LETTER_STROKE[letter] : "#9ca3af";
  return (
    <svg viewBox="0 0 180 104" className="w-48" role="img" aria-label={score === null ? "Ball yo'q" : `Ball ${score} / 100`}>
      <path d={`M 20 92 A ${r} ${r} 0 0 1 160 92`} fill="none" stroke="currentColor" className="text-gray-200 dark:text-gray-700" strokeWidth="14" strokeLinecap="round" />
      <path d={`M 20 92 A ${r} ${r} 0 0 1 160 92`} fill="none" stroke={color} strokeWidth="14" strokeLinecap="round"
        strokeDasharray={`${(c * v) / 100} ${c}`} />
      <text x="90" y="80" textAnchor="middle" className="fill-gray-900 dark:fill-white" fontSize="30" fontWeight="700">{score === null ? "—" : Math.round(score)}</text>
      <text x="90" y="98" textAnchor="middle" className="fill-gray-500" fontSize="11">/ 100</text>
    </svg>
  );
}

function SourceTag({ source }: { source: string | null }) {
  if (!source) return <span className="text-gray-400">—</span>;
  const cls = source === "Sintetik" ? "bg-violet-100 text-violet-800 dark:bg-violet-900/40 dark:text-violet-300"
    : source === "Hisoblangan" ? "bg-sky-100 text-sky-800 dark:bg-sky-900/40 dark:text-sky-300"
    : "bg-emerald-100 text-emerald-800 dark:bg-emerald-900/40 dark:text-emerald-300";
  return <span className={`rounded px-1.5 py-0.5 text-[11px] font-medium ${cls}`}>{source}</span>;
}

function Bar({ value, synthetic }: { value: number | null; synthetic?: boolean }) {
  if (value === null) return <span className="text-xs text-gray-400">—</span>;
  return (
    <div className="flex items-center gap-2">
      <div className="h-1.5 w-20 overflow-hidden rounded bg-gray-100 dark:bg-gray-700">
        <div className={`h-full ${synthetic ? "bg-violet-500" : "bg-mg-primary"}`} style={{ width: `${value}%` }} />
      </div>
      <span className="w-8 text-right tabular-nums text-xs">{Math.round(value)}</span>
    </div>
  );
}

function ScoreCard({ card, row, peers, synthetic, onNextVariant }: {
  card: AjCard; row: AjRow; peers: { id: string; name: string; score: number }[]; synthetic?: boolean;
  onNextVariant?: () => void;
}) {
  const byFactor = useMemo(() => {
    const m = new Map<string, AjCard["indicators"]>();
    card.indicators.forEach((i) => m.set(i.factor, [...(m.get(i.factor) ?? []), i]));
    return m;
  }, [card]);
  return (
    <div className={`space-y-5 ${synthetic ? "rounded-xl ring-2 ring-violet-400 p-3" : ""}`}>
      {synthetic && (
        <div className="flex items-start gap-2 rounded-lg bg-violet-50 dark:bg-violet-900/30 p-3 text-sm text-violet-900 dark:text-violet-200">
          <FlaskConical className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
          <span className="flex-1"><b>100% sintetik, haqiqiy baho emas.</b> Ko'rsatkichlar tasodifiy yaratildi ({card.variant ?? 1}-variant): bu faqat model qanday ishlashini ko'rsatadi. Natija saqlanmaydi va ro'yxat hamda statistikaga kirmaydi.</span>
          {onNextVariant && (
            <button type="button" onClick={onNextVariant} className="inline-flex shrink-0 items-center gap-1 rounded-md border border-violet-300 px-2 py-1 text-xs hover:bg-violet-100 dark:border-violet-700 dark:hover:bg-violet-900/40">
              <RefreshCw className="h-3.5 w-3.5" aria-hidden="true" />Boshqa variant
            </button>
          )}
        </div>
      )}
      <div className="flex flex-wrap items-center gap-5">
        <ScoreGauge score={card.score} letter={card.letter} synthetic={synthetic} />
        <div className="space-y-1.5 text-sm">
          <div className="flex items-center gap-2">
            <LetterBadge letter={card.letter} indicative={card.indicative} size="lg" />
            <span className="font-medium">{card.letter ? "Reyting" : card.indicative ? "Indikativ ball" : "Ball yo'q"}</span>
          </div>
          <p className="text-gray-600 dark:text-gray-300">Vazn qamrovi: <b>{pct(card.coverage)}</b>{card.coverage < 0.3 ? " (30% dan kam: ball chiqmaydi)" : card.coverage < 0.6 ? " (60% dan kam: harf berilmaydi)" : ""}</p>
          {card.real_share !== null && card.real_share !== undefined && (
            <p className="text-gray-600 dark:text-gray-300">Ballning real ma'lumotga tayangan qismi: <b className={card.real_share < 1 ? "text-violet-700 dark:text-violet-300" : ""}>{pct(card.real_share)}</b></p>
          )}
          {card.penalty > 0 && <p className="text-gray-600 dark:text-gray-300">Red flaglar uchun ayirma: <b>−{card.penalty}</b> (asosiy ball {card.base_score})</p>}
          {!synthetic && row.rank_in_type && (
            <p className="text-gray-600 dark:text-gray-300">{row.type_label} turida: <b>{row.rank_in_type}-o'rin</b> / {row.rated_in_type}</p>
          )}
          <p className="text-xs text-gray-500">Model {card.model_version} · {card.mode === "demo" ? "demo rejim" : "faqat real ma'lumot"}</p>
        </div>
      </div>

      <section>
        <h3 className="mb-2 font-semibold">Ball tarkibi</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead><tr className="border-b border-gray-200 dark:border-gray-700 text-left text-gray-500">
              <th className="py-1.5 pr-2 font-medium">Omil</th><th className="py-1.5 pr-2 font-medium text-right">Vazn</th>
              <th className="py-1.5 pr-2 font-medium">Bal</th><th className="py-1.5 font-medium text-right">Hissa</th>
            </tr></thead>
            <tbody>
              {card.factors.map((f) => (
                <tr key={f.key} className="border-b border-gray-100 dark:border-gray-700/60">
                  <td className="py-1.5 pr-2"><span title={f.basis}>{f.label}</span></td>
                  <td className="py-1.5 pr-2 text-right tabular-nums">{f.weight}%</td>
                  <td className="py-1.5 pr-2"><Bar value={f.score} synthetic={synthetic} /></td>
                  <td className="py-1.5 text-right tabular-nums">{f.contribution ?? "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section>
        <h3 className="mb-2 font-semibold">Ko'rsatkichlar</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead><tr className="border-b border-gray-200 dark:border-gray-700 text-left text-gray-500">
              <th className="py-1.5 pr-2 font-medium">Ko'rsatkich</th><th className="py-1.5 pr-2 font-medium text-right">Qiymat</th>
              <th className="py-1.5 pr-2 font-medium">0–100</th><th className="py-1.5 pr-2 font-medium">Ma'lumot manbasi</th><th className="py-1.5 font-medium">Mezon</th>
            </tr></thead>
            <tbody>
              {card.factors.flatMap((f) => (byFactor.get(f.key) ?? []).map((i) => (
                <tr key={i.key} className={`border-b border-gray-100 dark:border-gray-700/60 ${i.used ? "" : "text-gray-400"}`}>
                  <td className="py-1.5 pr-2">{i.label}{!i.used && i.value !== null && <span className="ml-1 text-[11px]">(hisobga kirmadi)</span>}</td>
                  <td className="py-1.5 pr-2 text-right tabular-nums whitespace-nowrap">{fmt(i.value)}{i.value !== null && i.unit ? <span className="ml-0.5 text-xs text-gray-500">{i.unit === "%" ? "%" : ` ${i.unit}`}</span> : null}</td>
                  <td className="py-1.5 pr-2"><Bar value={i.score} synthetic={synthetic} /></td>
                  <td className="py-1.5 pr-2">
                    <span className="flex flex-wrap items-center gap-1">
                      <SourceTag source={i.source} />
                      {i.source_url && (
                        <a href={i.source_url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-0.5 text-xs text-mg-primary hover:underline" title={i.source_url}>
                          {(() => { try { return new URL(i.source_url).hostname.replace(/^www\./, ""); } catch { return "havola"; } })()}
                          <ExternalLink className="h-3 w-3" aria-hidden="true" />
                        </a>
                      )}
                    </span>
                    {(i.period || i.fetched_at) && (
                      <span className="block text-[11px] text-gray-500">{i.period ? `davr ${i.period}` : ""}{i.period && i.fetched_at ? " · " : ""}{i.fetched_at ? `olingan ${i.fetched_at}` : ""}</span>
                    )}
                  </td>
                  <td className="py-1.5 text-xs text-gray-500">{i.standard}{i.expert && <span className="ml-1 rounded bg-amber-100 px-1 text-amber-800 dark:bg-amber-900/40 dark:text-amber-300" title="Standartga tayanmagan: mutaxassis tasdiqlashi kerak">ekspert</span>}</td>
                </tr>
              )))}
            </tbody>
          </table>
        </div>
      </section>

      <section>
        <h3 className="mb-2 font-semibold">Red flaglar</h3>
        {card.flags.length === 0 ? <p className="text-sm text-gray-500">Aniqlanmadi.</p> : (
          <ul className="space-y-1.5">
            {card.flags.map((f) => (
              <li key={f.text} className="flex items-center gap-2 text-sm">
                <AlertTriangle className="h-4 w-4 text-red-600" aria-hidden="true" />{f.text}
                {f.source === "S" && <SourceTag source="Sintetik" />}
              </li>
            ))}
          </ul>
        )}
      </section>

      {!synthetic && peers.length > 1 && card.score !== null && (
        <section>
          <h3 className="mb-2 font-semibold">{row.type_label} turidagi boshqa kompaniyalar orasida</h3>
          <div className="relative h-10">
            <div className="absolute inset-x-0 top-4 h-1.5 rounded bg-gradient-to-r from-red-200 via-amber-200 to-emerald-200 dark:from-red-900/50 dark:via-amber-900/50 dark:to-emerald-900/50" />
            {peers.map((p) => (
              <span key={p.id} title={`${p.name}: ${p.score}`}
                className={`absolute top-2.5 -ml-1.5 h-4 w-3 rounded-sm ${p.id === row.id ? "z-10 bg-mg-primary ring-2 ring-white" : "bg-gray-400/70"}`}
                style={{ left: `${p.score}%` }} />
            ))}
          </div>
          <div className="flex justify-between text-xs text-gray-500"><span>0</span><span>50</span><span>100</span></div>
        </section>
      )}
    </div>
  );
}

/** Korxona (AJ) scoring: ochiq aksiyadorlik jamiyatlarini ochiq manbalar asosida 0–100 ball va A–E reyting. */
export default function AjScoring() {
  const [params, setParams] = useSearchParams();
  const set = (k: string, v: string | null) => {
    const n = new URLSearchParams(params);
    if (v) n.set(k, v); else n.delete(k);
    setParams(n, { replace: true });
  };
  const mode = (params.get("mode") === "demo" ? "demo" : "real") as AjMode;
  const type = (params.get("type") ?? "") as AjType | "";
  const region = params.get("region") ?? "";
  const ordering = params.get("sort") ?? "-score";
  const selectedId = params.get("id");
  const [q, setQ] = useState(params.get("q") ?? "");
  const [query, setQuery] = useState(q);
  useEffect(() => { const t = setTimeout(() => setQuery(q), 300); return () => clearTimeout(t); }, [q]);

  const list = useApi(() => fetchAjCompanies({ q: query, type, region, ordering, mode }), [query, type, region, ordering, mode]);
  const rows = list.data?.results ?? [];
  const currentId = selectedId ?? rows.find((r) => r.score !== null)?.id ?? rows[0]?.id ?? null;
  const detail = useApi(() => (currentId ? fetchAjCompany(currentId, mode) : Promise.resolve(null)), [currentId, mode]);
  const [sim, setSim] = useState<{ id: string; card: AjCard } | null>(null);
  const [simErr, setSimErr] = useState<string | null>(null);
  useEffect(() => { setSim(null); setSimErr(null); }, [currentId, mode]);

  const s = list.data?.summary;
  const demoAllowed = list.data?.demo_allowed ?? false;
  const d = detail.data;
  const noData = d && (!d.card || d.card.score === null);

  const runSim = async (variant = 1) => {
    if (!currentId) return;
    setSimErr(null);
    try { setSim({ id: currentId, card: (await simulateAj(currentId, variant)).card }); }
    catch { setSimErr("Simulyatsiya faqat ichki foydalanuvchilar uchun ochiq."); }
  };

  return (
    <div className="py-2">
      <PageHeader
        title="Korxona scoring"
        description="Ochiq aksiyadorlik jamiyatlarini ochiq manbalardagi ma'lumot asosida 0–100 ball va A–E reyting bilan baholash."
        actions={demoAllowed ? (
          <div role="group" aria-label="Rejim" className="inline-flex rounded-mg border border-mg-border p-0.5 text-sm">
            {(["real", "demo"] as const).map((m) => (
              <button key={m} type="button" aria-pressed={mode === m} onClick={() => set("mode", m === "real" ? null : m)}
                className={`rounded-md px-3 py-1.5 ${mode === m ? (m === "demo" ? "bg-violet-600 text-white" : "bg-mg-primary text-white") : "text-mg-text"}`}>
                {m === "real" ? "Faqat real ma'lumot" : "Demo: sintetik bilan"}
              </button>
            ))}
          </div>
        ) : undefined}
      />

      <div className="mb-5 flex items-start gap-2 rounded-lg border border-amber-200 bg-amber-50 p-3 text-sm text-amber-900 dark:border-amber-800 dark:bg-amber-900/20 dark:text-amber-200">
        <Info className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
        <span>Ballar rasmiy kredit reytingi yoki investitsiya tavsiyasi emas: bu ochiq ma'lumotga asoslangan tahliliy ko'rsatkich. Vaznlar va chegaralar dastlabki, mutaxassis tasdiqlashi kerak.
          {mode === "demo" && <b> Demo rejim: real manbada topilmagan ustunlar o'rniga sintetik qiymatlar qo'yilgan (binafsha belgi), SYN_ kompaniyalar to'qima. Bu ballar eksport qilinmaydi va tashqariga berilmaydi.</b>}</span>
      </div>

      {s && (
        <div className="mb-6 grid grid-cols-2 gap-3 lg:grid-cols-4">
          <StatCard label="Ro'yxatda" value={s.companies} icon={Building2}
            hint={Object.values(s.by_type).map((t) => `${t.label} ${t.count}`).join(" · ")} />
          <StatCard label="Ball bor" value={s.scored} icon={Gauge} hint={`Reyting harfi bilan: ${s.rated} · indikativ: ${s.indicative ?? 0}`} />
          <StatCard label="O'rtacha ball" value={s.avg_score ?? "—"} icon={ShieldCheck} hint="Reyting berilganlar bo'yicha" />
          <StatCard label="Reytinglar (A–E)" icon={Sparkles} value={
            <span className="flex flex-wrap gap-1 text-base">
              {["A", "B", "C", "D", "E"].map((l) => (
                <span key={l} className={`rounded px-1.5 ${LETTER_CLS[l]}`}>{l} {s.letters[l] ?? 0}</span>
              ))}
            </span>
          } />
        </div>
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-5">
        <section className="lg:col-span-2 rounded-xl border border-gray-200 bg-white p-4 dark:border-gray-700 dark:bg-gray-800">
          <label className="relative mb-3 block">
            <Search className="absolute left-3 top-2.5 h-4 w-4 text-gray-400" aria-hidden="true" />
            <input value={q} onChange={(e) => { setQ(e.target.value); set("q", e.target.value || null); }} placeholder="Nom, ticker yoki STIR"
              aria-label="Qidiruv" className="w-full rounded-lg border border-gray-300 bg-white py-2 pl-9 pr-3 text-sm dark:border-gray-600 dark:bg-gray-900" />
          </label>
          <div className="mb-3 flex flex-wrap items-center gap-2">
            {TYPES.map((t) => (
              <button key={t.key} type="button" aria-pressed={type === t.key} onClick={() => set("type", t.key || null)}
                className={`rounded-full px-3 py-1 text-xs ${type === t.key ? "bg-mg-primary text-white" : "bg-gray-100 text-gray-700 dark:bg-gray-700 dark:text-gray-200"}`}>{t.label}</button>
            ))}
            {(list.data?.regions?.length ?? 0) > 0 && (
              <select aria-label="Hudud" value={region} onChange={(e) => set("region", e.target.value || null)}
                className="max-w-[11rem] rounded-lg border border-gray-300 bg-white px-2 py-1 text-xs dark:border-gray-600 dark:bg-gray-900">
                <option value="">Barcha hududlar</option>
                {list.data!.regions.map((r) => <option key={r} value={r}>{r}</option>)}
              </select>
            )}
            <select aria-label="Saralash" value={ordering} onChange={(e) => set("sort", e.target.value === "-score" ? null : e.target.value)}
              className="ml-auto rounded-lg border border-gray-300 bg-white px-2 py-1 text-xs dark:border-gray-600 dark:bg-gray-900">
              <option value="-score">Ball: yuqoridan</option><option value="score">Ball: pastdan</option><option value="name">Nom bo'yicha</option>
            </select>
          </div>
          {list.loading && !list.data ? <Skeleton variant="card" /> : list.error ? <ErrorState onRetry={list.reload} /> : rows.length === 0 ? (
            <EmptyState icon={Building2} title="Kompaniya topilmadi"
              description={mode === "real" ? "Real ma'lumot hali yuklanmagan yoki filtrga mos kompaniya yo'q." : "Filtrni o'zgartirib ko'ring."} />
          ) : (
            <ul className="max-h-[640px] divide-y divide-gray-100 overflow-y-auto dark:divide-gray-700">
              {rows.map((r) => (
                <li key={r.id}>
                  <button type="button" onClick={() => set("id", r.id)} aria-current={r.id === currentId}
                    className={`flex w-full items-center gap-3 px-2 py-2 text-left text-sm hover:bg-gray-50 dark:hover:bg-gray-700/40 ${r.id === currentId ? "bg-blue-50 dark:bg-blue-900/20" : ""}`}>
                    <LetterBadge letter={r.letter} indicative={r.indicative} />
                    <span className="min-w-0 flex-1">
                      <span className="block truncate font-medium">{r.name}</span>
                      <span className="block truncate text-xs text-gray-500">{r.type_label}{r.sector ? ` · ${r.sector}` : ""}{r.ticker ? ` · ${r.ticker}` : ""}</span>
                    </span>
                    <span className="tabular-nums text-sm font-semibold">{r.score === null ? "—" : Math.round(r.score)}</span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="lg:col-span-3 rounded-xl border border-gray-200 bg-white p-4 sm:p-5 dark:border-gray-700 dark:bg-gray-800">
          {!currentId ? <EmptyState icon={Gauge} title="Kompaniyani tanlang" description="Chapdagi ro'yxatdan kompaniyani tanlang." />
            : detail.loading && !d ? <Skeleton variant="chart" />
            : detail.error ? <ErrorState onRetry={detail.reload} />
            : d && (
              <div className="space-y-4">
                <div>
                  <h2 className="text-lg font-semibold">{d.company.name}</h2>
                  <p className="text-sm text-gray-500">
                    {d.company.type_label}{d.company.sector ? ` · ${d.company.sector}` : ""}{d.company.ticker ? ` · ${d.company.ticker}` : ""}
                    {d.stir ? ` · STIR ${d.stir}` : ""}{d.isin ? ` · ${d.isin}` : ""}{d.company.data_date ? ` · ma'lumot sanasi ${d.company.data_date}` : ""}
                  </p>
                  {d.report?.url && (
                    <a href={d.report.url} target="_blank" rel="noreferrer" className="mt-1 inline-flex items-center gap-1 text-xs text-mg-primary hover:underline">
                      Openinfo'dagi hisobot<ExternalLink className="h-3 w-3" aria-hidden="true" />
                    </a>
                  )}
                </div>
                {d.checks?.length > 0 && (
                  <div role="status" className="flex items-start gap-2 rounded-lg border border-amber-200 bg-amber-50 p-3 text-sm text-amber-900 dark:border-amber-800 dark:bg-amber-900/20 dark:text-amber-200">
                    <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
                    <span><b>Tekshirish kerak:</b> {d.checks.join("; ")}</span>
                  </div>
                )}
                {sim && sim.id === currentId ? (
                  <ScoreCard card={sim.card} row={d.company} peers={[]} synthetic onNextVariant={() => runSim((sim.card.variant ?? 1) + 1)} />
                ) : d.card && !noData ? (
                  <ScoreCard card={d.card} row={d.company} peers={d.peers} />
                ) : (
                  <div className="space-y-3">
                    <EmptyState icon={Gauge} title="Ball hisoblanmagan"
                      description={mode === "real" ? "Bu kompaniya bo'yicha real ko'rsatkichlar yetarli emas (masalan, moliyaviy hisobot hali yig'ilmagan)." : "Ko'rsatkichlar yo'q."} />
                    {demoAllowed && (
                      <div className="text-center">
                        <button type="button" onClick={() => runSim(1)} className="inline-flex items-center gap-2 rounded-lg bg-violet-600 px-4 py-2 text-sm font-medium text-white hover:bg-violet-700">
                          <FlaskConical className="h-4 w-4" aria-hidden="true" />Sintetik ma'lumot bilan hisoblab ko'rish
                        </button>
                        {simErr && <p role="alert" className="mt-2 text-sm text-red-600">{simErr}</p>}
                      </div>
                    )}
                  </div>
                )}
              </div>
            )}
        </section>
      </div>
    </div>
  );
}
