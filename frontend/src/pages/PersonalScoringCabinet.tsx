import { useState } from "react";
import { Link } from "react-router-dom";
import { AlertTriangle, LogOut, ShieldCheck } from "lucide-react";
import { fetchPsMe, fetchPsMethodology, psDispute, psLogin, psLogout, type PsMe } from "../api/personalScoring";
import useApi from "../hooks/useApi";
import { ErrorState, PageHeader, Skeleton } from "../components/ui";
import { Blocks, CardDetails, Gauge, Letter, Members, Methodology } from "../components/personalScoring/PsParts";
import { apiDetail, fmt } from "../components/personalScoring/psUtils";

const DEMO = [["AA0000001", "1958-04-18", "A"], ["AA0000002", "1971-05-26", "B"], ["AA0000003", "1959-04-05", "C"],
  ["AA0000004", "1986-11-09", "D"], ["AA0000005", "1989-04-26", "E"], ["AA0000006", "1959-07-18", "E"]];
const box = "rounded-xl border border-gray-200 bg-white p-4 dark:border-gray-700 dark:bg-gray-800";
const input = "w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-base dark:border-gray-600 dark:bg-gray-900";

function verdict(letter: string | null) {
  return { A: "Moliyaviy holat juda barqaror.", B: "Barqaror, kichik zaif joylar bor.", C: "O'rtacha: bir nechta ko'rsatkichni yaxshilash kerak.",
    D: "Zaif: qarz yoki majburiy to'lovlar bo'yicha muammolar bor.", E: "Xavfli: kechikishlar yoki ijro ishlari ballni pasaytirmoqda." }[letter ?? ""] ?? "Ball hisoblanmadi.";
}

export default function PersonalScoringCabinet() {
  const me = useApi(fetchPsMe, []);
  const meth = useApi(fetchPsMethodology, []);
  const [data, setData] = useState<PsMe | null>(null);
  const [passport, setPassport] = useState("AA0000002");
  const [birth, setBirth] = useState("1971-05-26");
  const [err, setErr] = useState<string | null>(null);
  const [dispute, setDispute] = useState<{ block: string; comment: string; done?: string } | null>(null);
  const cur = data ?? me.data;

  const login = async (e: React.FormEvent) => {
    e.preventDefault(); setErr(null);
    try { setData(await psLogin(passport, birth)); }
    catch (x) { setErr(apiDetail(x) ?? "Kirib bo'lmadi."); }
  };
  const logout = async () => { await psLogout(); setData({ authenticated: false, demo: true }); };
  const sendDispute = async (e: React.FormEvent) => {
    e.preventDefault(); if (!dispute) return;
    try { const r = await psDispute(dispute.block, dispute.comment); setDispute({ ...dispute, done: `E'tiroz №${r.id} qabul qilindi: ${r.source_system} ga yuboriladi.` }); }
    catch (x) { setDispute({ ...dispute, done: apiDetail(x) ?? "Yuborilmadi." }); }
  };

  return (
    <div className="py-2">
      <PageHeader title="Shaxsiy scoring kabineti" description="Moliyaviy barqarorlik balingiz (0–100, A–E): nimadan tashkil topgani, har bir ko'rsatkich qaysi tizimdan olingani va ballni yaxshilash bo'yicha tavsiyalar."
        actions={<Link to="/personal-scoring/platform" className="text-sm text-mg-primary underline">Tahlilchi sahifasi</Link>} />
      <div className="mb-5 flex items-start gap-2 rounded-lg border border-violet-200 bg-violet-50 p-3 text-sm text-violet-900 dark:border-violet-800 dark:bg-violet-900/20 dark:text-violet-200">
        <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
        <span><b>Demo: barcha shaxslar va qiymatlar to'qima.</b> Haqiqiy pasport ma'lumotingizni kiritmang. Bu ball bank kredit reytingi emas va bank qarori o'rnini bosmaydi. Real ishga tushirishda kirish faqat OneID orqali va har bir manba uchun roziligingiz bilan.</span>
      </div>

      {me.loading && !cur ? <Skeleton variant="card" /> : me.error ? <ErrorState onRetry={me.reload} /> : !cur?.authenticated ? (
        cur?.demo === false ? (
          <div className={box}><p>Shaxsiy scoring hozir faqat demo muhitda ishlaydi. Real ma'lumot manbalari (kredit byurosi, MIB, soliq, INPS va boshqalar) hali ulanmagan.</p></div>
        ) : (
          <div className="grid gap-6 lg:grid-cols-2">
            <form onSubmit={login} className={`${box} space-y-3`}>
              <h2 className="text-lg font-semibold">Demo kirish</h2>
              <label className="block text-sm">Pasport seriyasi va raqami<input id="ps-passport" className={input} value={passport} onChange={(e) => setPassport(e.target.value)} /></label>
              <label className="block text-sm">Tug'ilgan sana<input id="ps-birth" type="date" className={input} value={birth} onChange={(e) => setBirth(e.target.value)} /></label>
              {err && <p className="text-sm text-red-600">{err}</p>}
              <button type="submit" className="w-full rounded-lg bg-mg-primary px-4 py-2 font-medium text-white">Kirish</button>
              <p className="text-xs text-gray-500">Pasport va tug'ilgan sana kirish uchun yetarli emas: ularni boshqa odam ham bilishi mumkin. Bu faqat demo.</p>
            </form>
            <div className={box}>
              <h2 className="mb-2 text-lg font-semibold">Demo kirish ma'lumotlari</h2>
              <table className="w-full text-sm"><thead><tr className="text-left text-xs text-gray-500"><th className="py-1">Pasport</th><th>Tug'ilgan sana</th><th>Reyting</th></tr></thead>
                <tbody>{DEMO.map(([p, b, l]) => (
                  <tr key={p} className="cursor-pointer border-t border-gray-100 hover:bg-gray-50 dark:border-gray-700 dark:hover:bg-gray-700/40" onClick={() => { setPassport(p); setBirth(b); }}>
                    <td className="py-1.5 font-mono">{p}</td><td>{b}</td><td><Letter letter={l} /></td>
                  </tr>))}</tbody></table>
              <p className="mt-2 text-xs text-gray-500">Qatorni bosing, maydonlar to'ladi.</p>
            </div>
          </div>
        )
      ) : cur.card && cur.person && (
        <div className="space-y-6">
          <div className={`${box} grid gap-4 md:grid-cols-[auto_1fr]`}>
            <Gauge score={cur.card.score} letter={cur.card.letter} />
            <div>
              <div className="flex items-center gap-3"><Letter letter={cur.card.letter} lg /><div><div className="text-lg font-semibold">{verdict(cur.card.letter)}</div>
                <div className="text-sm text-gray-500">Ichki kod {cur.person.id} · {cur.person.age} yosh · ma'lumot sanasi {cur.asof}</div></div></div>
              <ul className="mt-3 space-y-1 text-sm">
                {cur.rank_hint && <li>Namunadagi {cur.rank_hint.sample} ta to'qima uy xo'jaligidan <b>{cur.rank_hint.better_than}%</b> idan yuqori.</li>}
                <li>Ishlash tartibi: <b>{cur.person.work_pattern}</b></li>
                <li>Jon boshiga daromad: <b>{fmt(cur.person.per_capita, 0)} ming so'm</b> (minimal iste'molning {fmt(cur.person.income_ratio, 2)} barobari)</li>
                <li>Model {cur.card.model_version} · vazn qamrovi {Math.round(cur.card.coverage * 100)}%</li>
              </ul>
              <button type="button" onClick={logout} className="mt-3 inline-flex items-center gap-1 text-sm text-gray-600 underline dark:text-gray-300"><LogOut className="h-4 w-4" /> Chiqish</button>
            </div>
          </div>

          <section><h2 className="mb-2 text-lg font-semibold">Mening ma'lumotlarim</h2>
            <div className={`${box} grid gap-4 lg:grid-cols-[1fr_2fr]`}>
              <dl className="text-sm">{cur.person.household.map(([k, v]) => <div key={k} className="flex justify-between gap-3 border-b border-gray-100 py-1 dark:border-gray-700"><dt className="text-gray-600 dark:text-gray-300">{k}</dt><dd className="font-medium tabular-nums">{fmt(v, 2)}</dd></div>)}</dl>
              <Members members={cur.person.members} />
            </div>
          </section>

          <section><h2 className="mb-2 text-lg font-semibold">Manbalar bo'yicha</h2>
            <Blocks blocks={cur.person.blocks} onDispute={(block) => setDispute({ block, comment: "" })} />
            {dispute && (
              <form onSubmit={sendDispute} className={`${box} mt-3 space-y-2`}>
                <h3 className="font-semibold">E'tiroz: {dispute.block}</h3>
                <textarea id="ps-dispute" className={input} rows={3} placeholder="Qaysi ma'lumot noto'g'ri va nima uchun" value={dispute.comment} onChange={(e) => setDispute({ ...dispute, comment: e.target.value, done: undefined })} />
                <div className="flex items-center gap-3"><button type="submit" className="rounded-lg bg-mg-primary px-4 py-1.5 text-sm text-white">Yuborish</button>
                  <button type="button" onClick={() => setDispute(null)} className="text-sm underline">Bekor qilish</button>
                  {dispute.done && <span className="text-sm">{dispute.done}</span>}</div>
              </form>
            )}
          </section>

          <section className={box}><CardDetails card={cur.card} /></section>
          <p className="flex items-center gap-1 text-xs text-gray-500"><ShieldCheck className="h-4 w-4" /> Ball faqat sizga ko'rsatiladi; bank, ish beruvchi yoki davlat organiga roziligingizsiz berilmaydi. Har bir ko'rish jurnalga yoziladi.</p>
        </div>
      )}
      {meth.data && <div className="mt-6"><Methodology m={meth.data} /></div>}
    </div>
  );
}
