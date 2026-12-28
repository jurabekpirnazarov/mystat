import { useState } from "react";
import { Copy } from "lucide-react";
import { formatDate, groupNum, type ProductDetail } from "../../api/production";
import { DemoBadge } from "../ui";
import { productIcon } from "./icons";

function SourceLink({ label, url }: { label: string; url: string | null | undefined }) {
  return url
    ? <a href={url} target="_blank" rel="noreferrer" className="font-semibold underline">{label}</a>
    : <span className="font-semibold underline decoration-dotted">{label}</span>;
}

/** XH-04: mahsulot hero'si (nomi, tavsif, MXIK) va o'ngda e'lonlardagi o'rtacha narx kartasi; ostida standart qatori. */
export default function ProductHero({ product }: { product: ProductDetail }) {
  const Icon = productIcon(product.icon);
  const [copied, setCopied] = useState(false);
  const price = product.price;

  const copy = async () => {
    if (!product.mxik) return;
    try {
      await navigator.clipboard.writeText(product.mxik);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch { /* clipboard yopiq — jim */ }
  };

  return (
    <section aria-labelledby="xh-product-title" className="overflow-hidden rounded-2xl bg-[rgb(var(--ds-surface))] shadow-[0_1px_2px_rgba(16,24,40,0.05)]">
      <div className="relative overflow-hidden bg-[linear-gradient(120deg,rgb(var(--xh-brand-deep))_0%,rgb(var(--xh-brand))_100%)] p-6 text-white sm:p-8">
        <svg aria-hidden="true" className="pointer-events-none absolute -right-16 -top-16 h-72 w-72 opacity-20" viewBox="0 0 200 200">
          <circle cx="100" cy="100" r="98" fill="none" stroke="white" />
          <circle cx="100" cy="100" r="60" fill="none" stroke="white" />
        </svg>
        <div className="relative flex flex-wrap items-start gap-6">
          <div className="min-w-0 flex-[3_1_420px]">
            <div className="mb-4 flex flex-wrap items-center gap-2">
              <span className="inline-flex items-center gap-1.5 rounded-full bg-white/15 px-3 py-1 text-xs font-semibold">
                <span className="h-1.5 w-1.5 rounded-full bg-[#5be37a]" aria-hidden="true" /> Kirish bepul, viloyatlar va hisob pullik
              </span>
              {product.is_sample && <DemoBadge label="Namuna" />}
            </div>
            <div className="flex items-center gap-4">
              <span aria-hidden="true" className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl bg-white/15">
                <Icon className="h-7 w-7" />
              </span>
              <h1 id="xh-product-title" className="m-0 text-[clamp(28px,4vw,40px)] font-bold leading-tight tracking-[-0.02em]">{product.name}</h1>
            </div>
            {product.description && <p className="mb-0 mt-3 max-w-2xl text-[15px] text-white/90">{product.description}</p>}
            {product.mxik && (
              <p className="mb-0 mt-3 flex items-center gap-2 text-sm text-white/85">
                MXIK: <b className="mono tabular-nums text-white">{product.mxik}</b>
                <button type="button" onClick={copy} aria-label="MXIK kodidan nusxa olish"
                  className="rounded-md bg-white/15 p-1.5 hover:bg-white/25 focus-visible:outline focus-visible:outline-2 focus-visible:outline-white">
                  <Copy className="h-3.5 w-3.5" aria-hidden="true" />
                </button>
                <span role="status" className="text-xs text-white/80">{copied ? "Nusxa olindi" : ""}</span>
              </p>
            )}
          </div>
          <div className="min-w-[240px] flex-[1_1_280px] rounded-2xl border border-white/20 bg-white/10 p-5">
            <p className="m-0 text-xs font-semibold text-white/80">E'lonlardagi narx, o'rtacha</p>
            {price ? (
              <>
                <p className="m-0 mt-1 text-[32px] font-bold tabular-nums leading-tight">{groupNum(price.value)} {price.currency}</p>
                <p className="m-0 mt-2 text-xs text-white/80">
                  {price.unit} uchun.
                  {price.listings != null && ` ${price.listings} ta e'lon`}
                  {price.min != null && price.max != null && `, ${groupNum(price.min)} – ${groupNum(price.max)} so'm oralig'ida`}
                  {price.date && ` (${formatDate(price.date)})`}.
                  {price.source && <> Manba: <SourceLink label={price.source.label} url={price.source.url} /></>}
                </p>
              </>
            ) : (
              <p className="m-0 mt-2 text-sm text-white/85">Narx hali to'planmagan</p>
            )}
          </div>
        </div>
      </div>
      {(product.standard || product.mxik_source) && (
        <p className="m-0 px-6 py-3 text-xs text-[rgb(var(--ds-text-muted))] sm:px-8">
          {product.standard && <>Standart: <SourceLink label={product.standard.code} url={product.standard.url} />. O'zbekistonda amal qilishini <a href="https://standart.uz" target="_blank" rel="noreferrer" className="underline">standart.uz</a> dan tekshiring. </>}
          {product.mxik_source && <>MXIK manbasi: <SourceLink label={product.mxik_source.label} url={product.mxik_source.url} /></>}
        </p>
      )}
    </section>
  );
}
