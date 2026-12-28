import { useCallback, useEffect, useRef, useState } from "react";
import { Link, Navigate, useNavigate, useParams, useSearchParams } from "react-router-dom";
import { ArrowLeft, ChevronRight, FileSpreadsheet, FileText, Layers, Lock } from "lucide-react";
import { XhShell, XhTabs } from "../../components/xh";
import {
  downloadEstimate, fetchProduct, fetchProductContacts, fetchProducts, formatDate,
  type ContactGroups, type ProductDetail, type ProductList, type UnlockResult,
} from "../../api/production";
import { ErrorState, Skeleton } from "../../components/ui";
import InputCards, { InputPanel } from "../../components/production/InputCards";
import KpiCards from "../../components/production/KpiCards";
import ProductHero from "../../components/production/ProductHero";
import SupplierCards from "../../components/production/SupplierCards";
import UnlockOffer from "../../components/production/UnlockOffer";
import { productIcon } from "../../components/production/icons";
import { exportElementToPdf } from "../../utils/exportPdf";

/**
 * MAHSULOT_SAHIFA_DIZAYN.md: "Ishlab chiqarish: xomashyo va hamkorlar" — bitta mahsulot sahifasi.
 * URL: `/production/:slug?tab=…&input=…` (holat URL'da, ulashilganda o'sha ko'rinish ochiladi).
 */

const SERVICE_NUMBER = 903;

const TABS = [
  { id: "xomashyo", label: "Xomashyo va yetkazib beruvchilar" },
  { id: "zavodlar", label: "Zavodlar va raqobat" },
  { id: "mablag", label: "Mablag' va qoplanish" },
  { id: "tashish", label: "Tashish" },
  { id: "hududlar", label: "Hududlar" },
] as const;
type TabId = (typeof TABS)[number]["id"];

const focusUnlock = () => {
  const el = document.getElementById("xh-unlock");
  if (!el) return;
  el.scrollIntoView({ behavior: "smooth", block: "center" });
  el.focus({ preventScroll: true });
};

/** `/production` — birinchi tayyor mahsulotga yo'naltiradi. */
export function ProductionIndex() {
  const [target, setTarget] = useState<string | null>(null);
  const [error, setError] = useState(false);
  useEffect(() => {
    fetchProducts()
      .then((l) => setTarget((l.results.find((p) => p.ready) ?? l.results[0])?.slug ?? null))
      .catch(() => setError(true));
  }, []);
  if (error) return <ErrorState className="py-20" />;
  if (target) return <Navigate to={`/production/${target}`} replace />;
  return <Skeleton variant="card" rows={3} className="py-10" />;
}

/** XH-03: mahsulot chiplari — oddiy havolalar ro'yxati, faol chipda `aria-current`. */
function ProductChips({ list, active, tab }: { list: ProductList | null; active: string; tab: string }) {
  if (!list) return <Skeleton rows={1} />;
  return (
    <nav id="xh-products" aria-labelledby="xh-products-title" tabIndex={-1} className="focus:outline-none">
      <div className="mb-2 flex flex-wrap items-baseline justify-between gap-2">
        <h2 id="xh-products-title" className="m-0 text-sm font-semibold">Sanoat yo'nalishini tanlang</h2>
        <span className="text-xs text-[rgb(var(--ds-text-muted))]">Hozircha tayyor {list.ready_count} ta mahsulot</span>
      </div>
      <ul className="m-0 flex list-none gap-2 overflow-x-auto p-0 pb-1 md:flex-wrap md:overflow-visible">
        {list.results.map((p) => {
          const Icon = productIcon(p.icon);
          const on = p.slug === active;
          return (
            <li key={p.slug} className="shrink-0">
              <Link to={`/production/${p.slug}${tab !== "xomashyo" ? `?tab=${tab}` : ""}`} aria-current={on ? "page" : undefined}
                className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1.5 text-[13px] font-medium hover:no-underline ${
                  on ? "border-[rgb(var(--xh-brand))] bg-[rgb(var(--xh-ink))] text-white"
                    : "border-[rgb(var(--ds-border))] bg-[rgb(var(--ds-surface))] text-[rgb(var(--ds-text))] hover:border-[rgb(var(--xh-brand))]"}`}>
                <Icon className="h-3.5 w-3.5" aria-hidden="true" />{p.name}
                {!p.ready && <span className="text-[10px] text-[rgb(var(--ds-text-muted))]">(tez orada)</span>}
              </Link>
            </li>
          );
        })}
      </ul>
    </nav>
  );
}

/** "Tannarx: 1 m² qanchaga tushadi" — sariq ogohlantirish qatori (8-blok). */
function CostRow({ unit, unlocked }: { unit: string | null; unlocked: boolean }) {
  return (
    <section aria-labelledby="xh-cost-title">
      <h2 id="xh-cost-title" className="m-0 mb-3 text-2xl font-bold tracking-[-0.01em]">Tannarx: {unit ?? "1 birlik"} qanchaga tushadi</h2>
      <div className="flex flex-wrap items-center gap-3 rounded-2xl border border-[rgb(var(--xh-amber))]/50 bg-[rgb(var(--xh-amber-soft))] p-4">
        <span aria-hidden="true" className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-[rgb(var(--xh-amber))] text-[rgb(22_32_48)]"><Lock className="h-4 w-4" /></span>
        <p className="m-0 min-w-0 flex-1 text-[13px] text-[rgb(var(--ds-text))]">
          <b>Tannarx tarkibi:</b> xomashyo, elektr va gaz, ish haqi, sof foyda. Miqdor, import narxi va tarif tayyor turadi, siz o'z sonlaringizga almashtirasiz.
        </p>
        <button type="button" onClick={focusUnlock}
          className="rounded-lg bg-[rgb(var(--xh-brand))] px-4 py-2 text-sm font-semibold text-white hover:brightness-110">
          {unlocked ? "Smetada ko'rish" : "Ochish"}
        </button>
      </div>
    </section>
  );
}

/** XH-12: sahifa oxiri — boshqa mahsulot. */
function OtherProduct({ total, onPassport }: { total: number | null; onPassport: () => void }) {
  return (
    <section className="flex flex-wrap items-center gap-4 rounded-2xl bg-[rgb(var(--ds-surface))] p-5 shadow-[0_1px_2px_rgba(16,24,40,0.05)]">
      <div className="min-w-0 flex-[1_1_320px]">
        <h2 className="m-0 text-base font-bold">Boshqa mahsulot ishlab chiqarmoqchimisiz?</h2>
        <p className="m-0 mt-1 text-xs text-[rgb(var(--ds-text-muted))]">
          Milliy katalogdagi {total ?? "barcha"} ta mahsulotdan birini qidiring: bozori, importi, texnologiyasi bo'yicha xomashyo tarkibi va korxonalar soni ochiladi.
        </p>
      </div>
      <div className="flex flex-wrap gap-2">
        <Link to="/industry" className="rounded-xl border border-[rgb(var(--ds-border))] px-4 py-2.5 text-sm font-semibold text-[rgb(var(--ds-text))] hover:no-underline hover:border-[rgb(var(--xh-brand))]">Katalogdan qidirish</Link>
        <button type="button" onClick={onPassport} className="inline-flex items-center gap-2 rounded-xl bg-[rgb(var(--xh-brand))] px-4 py-2.5 text-sm font-semibold text-white hover:brightness-110">
          <FileText className="h-4 w-4" aria-hidden="true" /> Shu mahsulot pasporti (PDF)
        </button>
      </div>
    </section>
  );
}

export default function ProductPage() {
  const { slug = "" } = useParams();
  const navigate = useNavigate();
  const [params, setParams] = useSearchParams();
  const tab = (TABS.find((t) => t.id === params.get("tab"))?.id ?? "xomashyo") as TabId;

  const [list, setList] = useState<ProductList | null>(null);
  const [product, setProduct] = useState<ProductDetail | null>(null);
  const [error, setError] = useState<number | null>(null);
  const [contacts, setContacts] = useState<Record<string, ContactGroups> | null>(null);
  const [busy, setBusy] = useState<"pdf" | "xlsx" | null>(null);
  const passportRef = useRef<HTMLDivElement>(null);

  useEffect(() => { fetchProducts().then(setList).catch(() => setList(null)); }, []);

  const load = useCallback(() => {
    setError(null);
    setProduct(null);
    setContacts(null);
    fetchProduct(slug)
      .then((p) => {
        setProduct(p);
        document.title = `${p.name} — xomashyo va hamkorlar | my.stat.uz`;
      })
      .catch((e) => setError((e as { response?: { status?: number } })?.response?.status ?? 0));
  }, [slug]);
  useEffect(load, [load]);

  const unlocked = !!product?.unlock.unlocked;
  useEffect(() => {
    if (unlocked) fetchProductContacts(slug).then((r) => setContacts(r.contacts)).catch(() => setContacts(null));
  }, [unlocked, slug]);

  const setParam = (key: string, value: string | null) => {
    const next = new URLSearchParams(params);
    if (value) next.set(key, value); else next.delete(key);
    setParams(next, { replace: true });
  };

  const onUnlocked = (r: UnlockResult) => {
    setProduct((p) => p && { ...p, unlock: { ...p.unlock, unlocked: true, reason: null, expires_at: r.expires_at, balance: r.balance } });
  };

  const passport = async () => {
    if (!unlocked || !passportRef.current) return focusUnlock();
    setBusy("pdf");
    try {
      await exportElementToPdf(passportRef.current, `biznes-pasport-${slug}.pdf`, !!product?.is_sample);
    } finally {
      setBusy(null);
    }
  };

  const estimate = async () => {
    if (!unlocked) return focusUnlock();
    setBusy("xlsx");
    try {
      await downloadEstimate(slug);
    } finally {
      setBusy(null);
    }
  };

  const goOther = () => {
    const el = document.getElementById("xh-products");
    el?.scrollIntoView({ behavior: "smooth", block: "center" });
    el?.focus({ preventScroll: true });
  };

  if (error === 404) {
    return (
      <div className="mx-auto max-w-[1200px] py-16 text-center">
        <p className="text-lg font-semibold">Mahsulot topilmadi</p>
        <button type="button" onClick={() => navigate("/production")} className="mt-3 rounded-xl bg-[rgb(var(--xh-brand))] px-4 py-2 text-sm font-semibold text-white">Mahsulotlar ro'yxatiga</button>
      </div>
    );
  }

  const inputs = product?.inputs ?? [];
  const selected = inputs.find((i) => i.slug === params.get("input"))?.slug ?? inputs[0]?.slug ?? "";
  const input = inputs.find((i) => i.slug === selected);
  const detail = selected ? product?.input_details?.[selected] : undefined;
  const fileBtn = "inline-flex items-center gap-2 rounded-xl px-4 py-2.5 text-sm font-semibold disabled:opacity-60";

  return (
    <XhShell icon={Layers} overline={`Sanoat · Xizmat № ${SERVICE_NUMBER}`} title="Ishlab chiqarish: xomashyo va hamkorlar"
      closeTo="/spheres/9" closeLabel="Xizmatni yopish, Sanoat sohasiga qaytish">
        {/* 2-blok: navigatsiya va yuklab olish */}
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex min-w-0 items-center gap-2 text-sm">
            <button type="button" onClick={goOther}
              className="inline-flex items-center gap-1.5 rounded-xl bg-[rgb(var(--ds-surface))] px-3 py-2 text-[13px] text-[rgb(var(--ds-text-muted))] shadow-[0_1px_2px_rgba(16,24,40,0.05)] hover:text-[rgb(var(--ds-text))]">
              <ArrowLeft className="h-4 w-4" aria-hidden="true" /><span className="hidden sm:inline">Boshqa mahsulot</span>
            </button>
            <ChevronRight className="h-4 w-4 shrink-0 text-[rgb(var(--ds-text-muted))]" aria-hidden="true" />
            <span className="truncate font-semibold" aria-current="page">{product?.name ?? "…"}</span>
          </div>
          <div className="flex gap-2">
            <button type="button" onClick={passport} disabled={!product || busy !== null} aria-label="Biznes pasport (PDF)"
              className={`${fileBtn} bg-[rgb(var(--xh-brand))] text-white hover:brightness-110`}>
              {unlocked ? <FileText className="h-4 w-4" aria-hidden="true" /> : <Lock className="h-4 w-4" aria-hidden="true" />}
              <span className="hidden sm:inline">{busy === "pdf" ? "Tayyorlanmoqda…" : "Biznes pasport (PDF)"}</span>
            </button>
            <button type="button" onClick={estimate} disabled={!product || busy !== null} aria-label="Xomashyo smetasi (Excel)"
              className={`${fileBtn} bg-[rgb(var(--ds-surface))] text-[rgb(var(--ds-text))] shadow-[0_1px_2px_rgba(16,24,40,0.05)] hover:ring-1 hover:ring-[rgb(var(--xh-brand))]`}>
              {unlocked ? <FileSpreadsheet className="h-4 w-4" aria-hidden="true" /> : <Lock className="h-4 w-4" aria-hidden="true" />}
              <span className="hidden sm:inline">{busy === "xlsx" ? "Tayyorlanmoqda…" : "Xomashyo smetasi (Excel)"}</span>
            </button>
          </div>
        </div>

        <ProductChips list={list} active={slug} tab={tab} />

        {error !== null && <ErrorState onRetry={load} />}
        {!product && error === null && <Skeleton variant="card" rows={4} />}

        {product && (
          <div ref={passportRef} className="space-y-8">
            <ProductHero product={product} />
            {!product.ready ? (
              <p className="rounded-2xl bg-[rgb(var(--ds-surface))] p-6 text-sm text-[rgb(var(--ds-text-muted))]">
                Bu mahsulot sahifasi tayyorlanmoqda: xomashyo tarkibi, narxlar va korxonalar soni hali yuklanmagan. Hozircha tayyor mahsulotlardan birini tanlang.
              </p>
            ) : (
              <>
                <KpiCards product={product} onOpenLocked={focusUnlock} />
                <XhTabs tabs={[...TABS]} value={tab} label="Sahifa bo'limlari" onChange={(t) => setParam("tab", t === "xomashyo" ? null : t)} />
                <div id="xh-tabpanel" role="tabpanel" aria-labelledby={`xh-tab-${tab}`} className="space-y-8">
                  {tab === "xomashyo" ? (
                    <>
                      <CostRow unit={product.unit} unlocked={unlocked} />
                      <InputCards unit={product.unit} inputs={inputs} selected={selected} qtySource={product.qty_source}
                        onSelect={(s) => setParam("input", s === inputs[0]?.slug ? null : s)} />
                      {input && <InputPanel input={input} detail={detail} />}
                      {input && (
                        <SupplierCards inputName={input.name} detail={detail} codes={product.codes} unlocked={unlocked}
                          contacts={contacts?.[selected]} onOpen={focusUnlock} />
                      )}
                    </>
                  ) : (
                    <p className="rounded-2xl bg-[rgb(var(--ds-surface))] p-8 text-center text-sm text-[rgb(var(--ds-text-muted))]">
                      <b className="block text-base text-[rgb(var(--ds-text))]">{TABS.find((t) => t.id === tab)?.label}</b>
                      Bu bo'lim tez orada qo'shiladi. Hozircha "Xomashyo va yetkazib beruvchilar" bo'limidan foydalaning.
                    </p>
                  )}
                </div>
              </>
            )}
          </div>
        )}

        {product?.ready && <UnlockOffer slug={slug} state={product.unlock} onUnlocked={onUnlocked} />}
        <OtherProduct total={list?.catalog_total ?? null} onPassport={passport} />
        {product?.updated_at && (
          <p className="m-0 text-right text-xs text-[rgb(var(--ds-text-muted))]">Ma'lumot yangilangan sana: {formatDate(product.updated_at)}</p>
        )}
    </XhShell>
  );
}
