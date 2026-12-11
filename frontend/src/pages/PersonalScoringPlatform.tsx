import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { AlertTriangle, Gauge as GaugeIcon, Search, Sparkles, Users } from "lucide-react";
import { fetchPsCard, fetchPsMethodology, fetchPsSample, fetchPsSummary } from "../api/personalScoring";
import useApi from "../hooks/useApi";
import { EmptyState, ErrorState, PageHeader, Skeleton, StatCard } from "../components/ui";
import { Blocks, CardDetails, Gauge, Letter, Members, Methodology } from "../components/personalScoring/PsParts";
import { LETTER_CLS, apiStatus, fmt } from "../components/personalScoring/psUtils";

const box = "rounded-xl border border-gray-200 bg-white p-4 dark:border-gray-700 dark:bg-gray-800";
const sel = "rounded-lg border border-gray-300 bg-white px-2 py-1 text-xs dark:border-gray-600 dark:bg-gray-900";

export default function PersonalScoringPlatform() {
  const [params, setParams] = useSearchParams();
  const set = (k: string, v: string | null) => { const n = new URLSearchParams(params); if (v) n.set(k, v); else n.delete(k); setParams(n, { replace: true }); };
  const type = params.get("type") ?? "", region = params.get("region") ?? "", sort = params.get("sort") ?? "score_desc";
  const [q, setQ] = useState(params.get("q") ?? ""); const [query, setQuery] = useState(q);
  useEffect(() => { const t = setTimeout(() => setQuery(q), 300); return () => clearTimeout(t); }, [q]);
  const summary = useApi(fetchPsSummary, []);
  const meth = useApi(fetchPsMethodology, []);
  const list = useApi(() => fetchPsSample({ q: query, type, region, sort }), [query, type, region, sort]);
  const rows = list.data?.results ?? [];
  const cur = params.get("id") ?? rows[0]?.id ?? null;
  const card = useApi(() => (cur ? fetchPsCard(cur) : Promise.resolve(null)), [cur]);
  const s = summary.data, d = card.data;
  const forbidden = apiStatus(summary.error) === 403;

  return (
    <div className="py-2">
      <PageHeader title="Shaxsiy scoring platformasi" description="Ichki tahlilchi va metodologlar uchun: shaxssizlantirilgan kartalar, taqsimotlar va model tarkibi." />
      <div className="mb-5 flex items-start gap-2 rounded-lg border border-violet-200 bg-violet-50 p-3 text-sm text-violet-900 dark:border-violet-800 dark:bg-violet-900/20 dark:text-violet-200">
        <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
        <span><b>Barcha shaxslar to'qima</b> (300 ta uy xo'jaligi, urug'lar 20261211 va 20261212). Taqsimot generator sozlamalarining natijasi, real aholi haqida hech narsa bildirmaydi. Real ma'lumotda bu sahifada ism, JShShIR, pasport va manzil ko'rsatilmaydi; har bir karta ochilishi jurnalga yoziladi.</span>
      </div>
      {forbidden ? <div className={box}>Bu sahifa faqat ichki foydalanuvchilar uchun va faqat demo muhitda ochiq.</div> : (<>
      {s && (
        <div className="mb-6 grid grid-cols-2 gap-3 lg:grid-cols-4">
          <StatCard label="Shaxslar" value={s.persons} icon={Users} hint={Object.entries(s.by_type).map(([k, v]) => `${k} ${v}`).join(" · ")} />
          <StatCard label="Ball hisoblangan" value={s.scored} icon={GaugeIcon} hint={`Kredit tarixi yo'q: ${s.no_credit_history} · ochiq ijro: ${s.open_cases} · cheklov: ${s.capped}`} />
          <StatCard label="O'rtacha ball" value={s.avg_score ?? "—"} icon={GaugeIcon} hint={`Ma'lumot sanasi ${s.asof}`} />
          <StatCard label="Reytinglar (A–E)" icon={Sparkles} value={<span className="flex flex-wrap gap-1 text-base">{["A", "B", "C", "D", "E"].map((l) => <span key={l} className={`rounded px-1.5 ${LETTER_CLS[l]}`}>{l} {s.letters[l] ?? 0}</span>)}</span>} />
        </div>
      )}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-5">
        <section className={`lg:col-span-2 ${box}`}>
          <label className="relative mb-3 block"><Search className="absolute left-3 top-2.5 h-4 w-4 text-gray-400" />
            <input value={q} onChange={(e) => { setQ(e.target.value); set("q", e.target.value || null); }} placeholder="Kod: SH-0001" aria-label="Qidiruv"
              className="w-full rounded-lg border border-gray-300 bg-white py-2 pl-9 pr-3 text-sm dark:border-gray-600 dark:bg-gray-900" /></label>
          <div className="mb-3 flex flex-wrap items-center gap-2">
            {["", "Shahar", "Qishloq"].map((t) => (
              <button key={t} type="button" aria-pressed={type === t} onClick={() => set("type", t || null)}
                className={`rounded-full px-3 py-1 text-xs ${type === t ? "bg-mg-primary text-white" : "bg-gray-100 text-gray-700 dark:bg-gray-700 dark:text-gray-200"}`}>{t || "Hammasi"}</button>))}
            <select aria-label="Hudud" value={region} onChange={(e) => set("region", e.target.value || null)} className={`max-w-[11rem] ${sel}`}>
              <option value="">Barcha hududlar</option>{s?.regions.map((r) => <option key={r} value={r}>{r}</option>)}</select>
            <select aria-label="Saralash" value={sort} onChange={(e) => set("sort", e.target.value === "score_desc" ? null : e.target.value)} className={`ml-auto ${sel}`}>
              <option value="score_desc">Ball: yuqoridan</option><option value="score_asc">Ball: pastdan</option><option value="code">Kod</option><option value="per_capita">Jon boshiga daromad</option></select>
          </div>
          {list.loading && !list.data ? <Skeleton variant="card" /> : list.error ? <ErrorState onRetry={list.reload} /> : rows.length === 0 ? <EmptyState icon={Users} title="Topilmadi" description="Filtrni o'zgartiring." /> : (
            <ul className="max-h-[640px] divide-y divide-gray-100 overflow-y-auto dark:divide-gray-700">
              {rows.map((r) => (
                <li key={r.id}><button type="button" onClick={() => set("id", r.id)} className={`flex w-full items-center gap-3 px-2 py-2 text-left hover:bg-gray-50 dark:hover:bg-gray-700/40 ${r.id === cur ? "bg-blue-50 dark:bg-gray-700/60" : ""}`}>
                  <Letter letter={r.letter} />
                  <span className="min-w-0 flex-1"><span className="block font-mono text-sm">{r.id}</span><span className="block truncate text-xs text-gray-500">{r.type} · {r.region} · {fmt(r.per_capita, 0)} ming so'm/kishi{r.has_credit ? "" : " · kredit tarixi yo'q"}{r.capped ? " · cheklov" : ""}</span></span>
                  <span className="tabular-nums text-sm font-semibold">{r.score === null ? "—" : Math.round(r.score)}</span>
                </button></li>))}
            </ul>)}
        </section>
        <section className={`lg:col-span-3 ${box}`}>
          {card.loading && !d ? <Skeleton variant="card" /> : !d ? <p className="text-gray-500">Shaxsni tanlang.</p> : (
            <div className="space-y-5">
              <div><h2 className="font-mono text-xl font-semibold">{d.id}</h2><p className="text-sm text-gray-500">{d.type} · {d.region} (filtr, ballga kirmaydi) · asosiy daromad topuvchi: {d.main_role.toLowerCase()}, {d.main_age} yosh</p></div>
              <div className="grid items-center gap-4 sm:grid-cols-[auto_1fr]">
                <Gauge score={d.card.score} letter={d.card.letter} />
                <ul className="space-y-1 text-sm">
                  <li className="flex items-center gap-2"><Letter letter={d.card.letter} lg /> <b>{d.card.letter ? `Reyting ${d.card.letter}` : "Ball yo'q"}</b></li>
                  {d.rank && <li>{d.type} turida: <b>{d.rank}-o'rin</b> / {d.rank_of}</li>}
                  <li>Vazn qamrovi: <b>{Math.round(d.card.coverage * 100)}%</b></li>
                  <li>Jon boshiga daromad: <b>{fmt(d.per_capita, 0)} ming so'm</b> ({fmt(d.income_ratio, 2)} × minimal iste'mol)</li>
                  <li>Ishlash tartibi: <b>{d.work_pattern}</b></li>
                </ul>
              </div>
              <div><h3 className="mb-2 font-semibold">Uy xo'jaligi</h3><Members members={d.members} /></div>
              <div><h3 className="mb-2 font-semibold">Manba bloklari</h3><Blocks blocks={d.blocks} /></div>
              <CardDetails card={d.card} />
            </div>)}
        </section>
      </div>
      {meth.data && <div className="mt-6"><Methodology m={meth.data} /></div>}
      </>)}
    </div>
  );
}
