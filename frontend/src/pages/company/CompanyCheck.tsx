import { useEffect, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { ArrowRight, BookOpen, Building2, FileDown, Search, ShieldCheck } from "lucide-react";
import { XhShell, xhBtnPrimary, xhBtnSecondary, xhShadow } from "../../components/xh";
import { fetchCompanyCard, searchCompanies, type CardSearchRow, type CompanyCard } from "../../api/companyCard";
import { ApiErrorState, EmptyState, Skeleton } from "../../components/ui";
import CompanyScoreBadge from "../../components/company-score/CompanyScoreBadge";
import { CardBadges, CertificateLink, DisciplineBlock, PassportBlock, ProductionBlock } from "../../components/company-card/CardBlocks";
import { exportElementToPdf } from "../../utils/exportPdf";
import NotFoundCard from "../../components/company-card/NotFoundCard";
import { formatDateTime } from "../../utils/format";

/**
 * IHAMKOR_MUQOBIL.md IH-08: "Kontragentni tekshirish" — STIR yoki nom → bepul karta (pasport, xulosa belgilari,
 * statistik hisobotlar, ishlab chiqarish). Hammasi real manbalardan; ball faqat ochiq bo'lsa va belgisi bilan.
 * STIR URL'da (`/check?stir=`), havolani ulashish mumkin.
 */
export default function CompanyCheck() {
  const [params, setParams] = useSearchParams();
  const stir = params.get("stir") ?? "";
  const q = params.get("q") ?? "";
  const [input, setInput] = useState(stir || q);
  const [card, setCard] = useState<CompanyCard | null>(null);
  const [rows, setRows] = useState<CardSearchRow[] | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [loading, setLoading] = useState(false);
  const [pdfBusy, setPdfBusy] = useState(false);
  const cardRef = useRef<HTMLDivElement>(null);

  useEffect(() => { document.title = "Kontragentni tekshirish — my.stat.uz"; }, []);

  useEffect(() => {
    const ctrl = new AbortController();
    setError(null);
    if (/^\d{9}$/.test(stir)) {
      setLoading(true);
      setRows(null);
      fetchCompanyCard(stir, ctrl.signal).then(setCard)
        .catch((e) => { if (!ctrl.signal.aborted) { setError(e); setCard(null); } })
        .finally(() => !ctrl.signal.aborted && setLoading(false));
    } else if (q.length >= 3) {
      setLoading(true);
      setCard(null);
      searchCompanies(q, ctrl.signal).then(setRows)
        .catch((e) => !ctrl.signal.aborted && setError(e))
        .finally(() => !ctrl.signal.aborted && setLoading(false));
    } else {
      setCard(null);
      setRows(null);
    }
    return () => ctrl.abort();
  }, [stir, q]);

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    const v = input.trim();
    if (/^\d{9}$/.test(v)) setParams({ stir: v });
    else if (v.length >= 3) setParams({ q: v });
  };

  return (
    <XhShell icon={ShieldCheck} overline="Korxonalar va tashkilotlar · Xizmat № 102" title="Kontragentni tekshirish" closeTo="/spheres/1" closeLabel="Yopish, soha sahifasiga qaytish">
        <div className="rounded-2xl bg-[linear-gradient(120deg,rgb(var(--xh-brand-deep))_0%,rgb(var(--xh-brand))_100%)] p-6 text-white sm:p-8">
        <h1 className="sr-only">Kontragentni tekshirish</h1>
        <p className="m-0 mb-4 max-w-3xl text-[15px] text-white/90">Bitim oldidan: korxonaning statistik rekvizitlari, majburiy hisobotlari, ishlab chiqarishi va bali — rasmiy statistik manbalardan, bepul.</p>
        <form onSubmit={submit} className="flex gap-2 rounded-2xl bg-white p-2 shadow-[0_22px_44px_-20px_rgba(0,0,0,0.45)]">
          <label htmlFor="check-q" className="sr-only">STIR yoki korxona nomi</label>
          <input id="check-q" value={input} onChange={(e) => setInput(e.target.value)} autoComplete="off"
            placeholder="STIR (9 raqam) yoki korxona nomi"
            className="h-12 min-w-0 flex-1 rounded-xl border-0 bg-transparent px-3 text-base text-[#1b2530] outline-none placeholder:text-[#6b7885]" />
          <button type="submit" disabled={input.trim().length < 3}
            className="inline-flex h-12 items-center gap-2 rounded-xl bg-[rgb(var(--xh-brand))] px-5 font-bold text-white hover:brightness-110 disabled:opacity-50">
            <Search className="h-4 w-4" aria-hidden="true" /><span className="hidden sm:inline">Tekshirish</span>
          </button>
        </form>
        </div>

        {loading ? (
          <div className="space-y-4"><Skeleton variant="card" /><Skeleton variant="table" rows={5} /></div>
        ) : error && stir && (error as { response?: { status?: number } }).response?.status === 404 ? (
          <NotFoundCard stir={stir} onSearchByName={() => {
            setInput("");
            document.querySelector<HTMLInputElement>("main form input")?.focus();
          }} />
        ) : error ? (
          <ApiErrorState error={error} />
        ) : card ? (
          <div className="space-y-4">
          {/* IH-11: "Karta xulosasi" PDF — shu blok (sarlavha, belgilar, bo'limlar, izoh) sahifadagi ko'rinishida */}
          <div ref={cardRef} className="space-y-4">
            <p className="m-0 text-xs text-[rgb(var(--ds-text-muted))]">my.stat.uz · Kontragent kartasi · {formatDateTime(new Date().toISOString())}</p>
            <div className={`flex flex-col gap-3 rounded-2xl bg-[rgb(var(--ds-surface))] p-5 sm:flex-row sm:items-center sm:justify-between ${xhShadow}`}>
              <div className="flex min-w-0 items-center gap-4">
                <span aria-hidden="true" className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-[rgb(var(--xh-sky))] text-[rgb(var(--xh-brand))]"><Building2 className="h-6 w-6" /></span>
                <div className="min-w-0">
                  <h2 className="m-0 text-xl font-bold">{card.passport.name ?? `STIR ${card.stir}`}</h2>
                  <p className="m-0 text-sm text-[rgb(var(--ds-text-muted))]">STIR <b className="mono">{card.stir}</b>{card.passport.okpo ? ` · OKPO ${card.passport.okpo}` : ""}</p>
                </div>
              </div>
              {card.score && <CompanyScoreBadge score={card.score} size="md" to={card.links.profile} />}
            </div>
            <CardBadges badges={card.badges} />
            <PassportBlock p={card.passport} />
            <div className="grid gap-4 lg:grid-cols-2">
              <DisciplineBlock d={card.discipline} />
              <ProductionBlock p={card.production} />
            </div>
            <p className="flex gap-2 text-xs text-gray-500"><ShieldCheck className="h-4 w-4 shrink-0" aria-hidden="true" />{card.note}</p>
          </div>
            <div className="flex flex-wrap gap-2">
              <button type="button" disabled={pdfBusy}
                onClick={async () => {
                  if (!cardRef.current) return;
                  setPdfBusy(true);
                  try { await exportElementToPdf(cardRef.current, `kontragent-${card.stir}.pdf`, !!card.score?.is_synthetic); }
                  finally { setPdfBusy(false); }
                }}
                className={xhBtnSecondary}>
                <FileDown className="h-4 w-4 text-[rgb(var(--xh-brand))]" aria-hidden="true" />{pdfBusy ? "Tayyorlanmoqda..." : "Karta xulosasi (PDF)"}
              </button>
              <CertificateLink to={card.links.certificate} />
              <Link to="/methodology/company-card" className="inline-flex items-center gap-2 rounded-xl px-3 py-2 text-sm text-[rgb(var(--ds-text-muted))] hover:text-[rgb(var(--xh-brand))]">
                <BookOpen className="h-4 w-4" aria-hidden="true" />Manbalar va cheklovlar
              </Link>
              {card.score && (
                <Link to={card.links.profile} className={`${xhBtnPrimary} hover:no-underline`}>
                  Korxona profili va ball tarkibi <ArrowRight className="h-4 w-4" aria-hidden="true" />
                </Link>
              )}
            </div>
          </div>
        ) : rows ? (
          rows.length === 0 ? (
            <EmptyState title="Korxona topilmadi" description="STIR'ni to'liq (9 raqam) kiriting yoki nomning boshqa qismini yozing." />
          ) : (
            <ul className={`m-0 list-none divide-y divide-[rgb(var(--ds-border))] overflow-hidden rounded-2xl bg-[rgb(var(--ds-surface))] p-0 ${xhShadow}`}>
              {rows.map((r) => (
                <li key={r.stir}>
                  <Link to={`/check?stir=${r.stir}`} className="flex items-center justify-between gap-3 px-5 py-3.5 hover:bg-[rgb(var(--ds-bg))] hover:no-underline">
                    <span className="min-w-0">
                      <span className="block truncate font-semibold text-[rgb(var(--ds-text))]">{r.name}</span>
                      <span className="text-xs text-gray-500">
                        STIR {r.stir}{r.district ? ` · ${r.district}` : ""}{r.products ? ` · ${r.products} mahsulot turi` : ""}
                      </span>
                    </span>
                    <ArrowRight className="h-4 w-4 shrink-0 text-gray-400" aria-hidden="true" />
                  </Link>
                </li>
              ))}
            </ul>
          )
        ) : (
          <div className="grid gap-4 sm:grid-cols-3">
            {[
              ["Pasport", "Rekvizitlar, OKED, hudud va mulkchilik"],
              ["Hisobot intizomi", "Majburiy statistik hisobotlar va muddatlar"],
              ["Ball", "Korxona bali va sinfi (ochiq bo'lsa)"],
            ].map(([t, d], i) => (
              <div key={t} className={`rounded-2xl p-5 ${["bg-[rgb(var(--xh-sky))]", "bg-[rgb(var(--xh-mint))]", "bg-[rgb(var(--xh-sand))]"][i]} text-[rgb(var(--xh-on-tint))]`}>
                <p className="m-0 font-bold">{t}</p>
                <p className="m-0 mt-1 text-xs opacity-80">{d}</p>
              </div>
            ))}
            <p className="m-0 text-sm text-[rgb(var(--ds-text-muted))] sm:col-span-3">STIR yoki korxona nomini kiriting. Karta bepul va ro'yxatdan o'tishni talab qilmaydi. O'z balingiz: <Link to="/my-score" className="font-medium text-[rgb(var(--xh-brand))] underline">Mening ballim</Link>.</p>
          </div>
        )}
    </XhShell>
  );
}
