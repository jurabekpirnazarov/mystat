import { AlertTriangle, Lightbulb } from "lucide-react";
import { LETTER_CLS, fmt } from "./psUtils";
import type { PsBlock, PsCard, PsMember, PsMethodology } from "../../api/personalScoring";

const STROKE: Record<string, string> = { A: "#059669", B: "#0d9488", C: "#f59e0b", D: "#ea580c", E: "#dc2626" };
const box = "rounded-xl border border-gray-200 bg-white p-4 dark:border-gray-700 dark:bg-gray-800";

export function Letter({ letter, lg }: { letter: string | null; lg?: boolean }) {
  const cls = lg ? "h-10 min-w-10 text-lg px-2" : "h-6 min-w-6 text-xs px-1.5";
  return <span className={`inline-flex items-center justify-center rounded-md font-bold ${cls} ${letter ? LETTER_CLS[letter] : "bg-gray-100 text-gray-400 dark:bg-gray-700"}`}>{letter ?? "—"}</span>;
}

export function Gauge({ score, letter }: { score: number | null; letter: string | null }) {
  const r = 70, c = Math.PI * r, v = Math.max(0, Math.min(100, score ?? 0));
  return (
    <svg viewBox="0 0 180 104" className="w-48" role="img" aria-label={`Ball ${score ?? "yo'q"} / 100`}>
      <path d={`M 20 92 A ${r} ${r} 0 0 1 160 92`} fill="none" stroke="currentColor" className="text-gray-200 dark:text-gray-700" strokeWidth="14" strokeLinecap="round" />
      <path d={`M 20 92 A ${r} ${r} 0 0 1 160 92`} fill="none" stroke={letter ? STROKE[letter] : "#9ca3af"} strokeWidth="14" strokeLinecap="round" strokeDasharray={`${(c * v) / 100} ${c}`} />
      <text x="90" y="80" textAnchor="middle" className="fill-gray-900 dark:fill-white" fontSize="30" fontWeight="700">{score === null ? "—" : Math.round(score)}</text>
      <text x="90" y="98" textAnchor="middle" className="fill-gray-500" fontSize="11">/ 100</text>
    </svg>
  );
}

function Bar({ value }: { value: number | null }) {
  if (value === null) return <span className="text-xs text-gray-400">ma'lumot yo'q</span>;
  return (
    <div className="flex items-center gap-2">
      <div className="h-1.5 w-20 overflow-hidden rounded bg-gray-100 dark:bg-gray-700"><div className="h-full bg-mg-primary" style={{ width: `${value}%` }} /></div>
      <span className="w-8 text-right tabular-nums text-xs">{Math.round(value)}</span>
    </div>
  );
}

export const SynthTag = () => <span className="rounded bg-violet-100 px-1.5 py-0.5 text-[11px] font-medium text-violet-800 dark:bg-violet-900/40 dark:text-violet-300">Sintetik</span>;

export function Blocks({ blocks, onDispute }: { blocks: PsBlock[]; onDispute?: (block: string) => void }) {
  return (
    <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
      {blocks.map((b) => (
        <div key={b.t} className={box}>
          <div className="flex items-start justify-between gap-2">
            <div><h4 className="font-semibold">{b.t}</h4><p className="text-xs text-gray-500">Manba: {b.src}</p></div>
            {onDispute && <button type="button" onClick={() => onDispute(b.t)} className="shrink-0 text-xs text-mg-primary underline">Ma'lumot noto'g'ri</button>}
          </div>
          <dl className="mt-2 divide-y divide-gray-100 text-sm dark:divide-gray-700">
            {b.rows.map(([k, v]) => (
              <div key={k} className="flex justify-between gap-3 py-1"><dt className="text-gray-600 dark:text-gray-300">{k}</dt><dd className="text-right tabular-nums font-medium">{fmt(v)}</dd></div>
            ))}
          </dl>
          <p className="mt-1 text-[11px] text-violet-700 dark:text-violet-300">Demo, to'qima qiymatlar</p>
        </div>
      ))}
    </div>
  );
}

export function Members({ members }: { members: PsMember[] }) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead><tr className="border-b border-gray-200 text-left text-xs text-gray-500 dark:border-gray-700"><th className="py-1.5 pr-2">A'zo</th><th className="pr-2">Yoshi</th><th className="pr-2">Holati</th><th className="pr-2">Sektor, soha</th><th className="text-right">Daromad, ming so'm</th></tr></thead>
        <tbody>{members.map((m, i) => (
          <tr key={i} className="border-b border-gray-100 dark:border-gray-700">
            <td className="py-1.5 pr-2">{m.role}</td><td className="pr-2 tabular-nums">{m.age}</td><td className="pr-2">{m.status}</td>
            <td className="pr-2">{m.sector ? `${m.sector} · ${m.industry}` : "—"}</td><td className="text-right tabular-nums">{m.income ? fmt(m.income, 0) : "—"}</td>
          </tr>
        ))}</tbody>
      </table>
    </div>
  );
}

export function CardDetails({ card }: { card: PsCard }) {
  return (
    <div className="space-y-5">
      {card.cap && <div className="flex gap-2 rounded-lg border border-orange-200 bg-orange-50 p-3 text-sm text-orange-900 dark:border-orange-800 dark:bg-orange-900/20 dark:text-orange-200"><AlertTriangle className="h-4 w-4 shrink-0" /> Cheklov: {card.cap.reason}</div>}
      <section>
        <h3 className="mb-2 font-semibold">Ball tarkibi</h3>
        <div className="overflow-x-auto"><table className="w-full text-sm">
          <thead><tr className="border-b border-gray-200 text-left text-xs text-gray-500 dark:border-gray-700"><th className="py-1.5">Omil</th><th>Vazn</th><th>Omil bali</th><th className="text-right">Hissa</th></tr></thead>
          <tbody>
            {card.factors.map((f) => (
              <tr key={f.key} className="border-b border-gray-100 dark:border-gray-700">
                <td className="py-1.5 pr-2">{f.label}<div className="text-[11px] text-gray-500">{f.source}</div></td><td className="tabular-nums">{f.weight}%</td><td><Bar value={f.score} /></td><td className="text-right tabular-nums">{fmt(f.contribution)}</td>
              </tr>
            ))}
            <tr><td className="py-1.5" colSpan={3}>Red flag ayirmasi ({card.flags.length} ta × 3, ko'pi bilan 15)</td><td className="text-right tabular-nums">{card.penalty ? `−${fmt(card.penalty)}` : "0"}</td></tr>
          </tbody>
        </table></div>
        {card.factors.some((f) => f.key === "credit" && f.score === null) && <p className="mt-1 text-xs text-gray-500">Kredit tarixi yo'q: omil tashlab ketildi, ball qolgan omillardan hisoblandi (tarix yo'qligi jazolanmaydi).</p>}
      </section>
      <section>
        <h3 className="mb-2 font-semibold">Red flaglar</h3>
        {card.flags.length ? <ul className="space-y-1">{card.flags.map((f) => <li key={f} className="rounded-md bg-red-50 px-3 py-1.5 text-sm text-red-800 dark:bg-red-900/20 dark:text-red-200">{f}</li>)}</ul> : <p className="text-sm text-gray-500">Aniqlanmadi.</p>}
      </section>
      {card.advice.length > 0 && (
        <section>
          <h3 className="mb-2 font-semibold">Ballni yaxshilash uchun</h3>
          <ul className="space-y-2">{card.advice.map((a) => (
            <li key={a.key} className="flex gap-2 text-sm"><Lightbulb className="mt-0.5 h-4 w-4 shrink-0 text-amber-500" /><span><b>{a.label}</b> (ball {Math.round(a.score)}): {a.text}</span></li>
          ))}</ul>
        </section>
      )}
      <section>
        <h3 className="mb-2 font-semibold">Ko'rsatkichlar</h3>
        <div className="overflow-x-auto"><table className="w-full text-sm">
          <thead><tr className="border-b border-gray-200 text-left text-xs text-gray-500 dark:border-gray-700"><th className="py-1.5 pr-2">Ko'rsatkich</th><th className="pr-2">Qiymat</th><th className="pr-2">0–100</th><th className="pr-2">Manba tizimi</th><th>Mezon</th></tr></thead>
          <tbody>{card.indicators.map((i) => (
            <tr key={i.key} className={`border-b border-gray-100 dark:border-gray-700 ${i.score === null ? "text-gray-400" : ""}`}>
              <td className="py-1.5 pr-2">{i.label}</td>
              <td className="pr-2 tabular-nums whitespace-nowrap">{fmt(i.value, 2)}{i.value !== null && i.unit ? ` ${i.unit}` : ""}</td>
              <td className="pr-2"><Bar value={i.score} /></td>
              <td className="pr-2"><div className="flex flex-wrap items-center gap-1"><SynthTag /><span className="text-xs">{i.source}</span></div></td>
              <td className="text-xs text-gray-500">{i.basis}</td>
            </tr>
          ))}</tbody>
        </table></div>
      </section>
    </div>
  );
}

export function Methodology({ m }: { m: PsMethodology }) {
  return (
    <details className={box}>
      <summary className="cursor-pointer font-semibold">Metodologiya (model {m.version})</summary>
      <p className="mt-2 text-sm text-gray-600 dark:text-gray-300">{m.note}</p>
      <ul className="mt-3 grid gap-1 text-sm md:grid-cols-2">{m.factors.map((f) => <li key={f.key}><b>{f.label}</b> — {f.weight}%. {f.basis}. Manba: {f.source}</li>)}</ul>
      <p className="mt-3 text-sm"><b>Cheklovlar:</b> {m.caps.map((c) => c.rule).join("; ")}.</p>
      <p className="mt-1 text-sm"><b>Reyting:</b> A 85+, B 70–84, C 55–69, D 40–54, E 40 dan past. Red flag: har biri −3, ko'pi bilan −15.</p>
      <p className="mt-1 text-sm"><b>Modelga ataylab kiritilmagan:</b> {m.excluded.join(", ")}.</p>
      <p className="mt-1 text-xs text-gray-500">Qaramlik yuki va jon boshiga daromad ko'p bolali oilalarga bilvosita ta'sir qiladi: ishga tushirishdan oldin guruhlar bo'yicha adolatlilik tekshiruvi kerak.</p>
    </details>
  );
}
