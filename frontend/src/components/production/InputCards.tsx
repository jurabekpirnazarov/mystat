import { useRef, type KeyboardEvent } from "react";
import { ChevronRight } from "lucide-react";
import { formatDate, formatUsd, groupNum, type InputDetail, type ProductInput } from "../../api/production";

const fmtQty = (n: number) => String(n).replace(".", ",");

interface Props {
  unit: string | null;
  inputs: ProductInput[];
  selected: string;
  onSelect: (slug: string) => void;
  qtySource?: string;
}

/** XH-07: "1 m² uchun nima kerak" — raqamlangan xomashyo kartalari; tanlangan karta pastdagi bloklarni boshqaradi. */
export default function InputCards({ unit, inputs, selected, onSelect, qtySource }: Props) {
  const refs = useRef<(HTMLButtonElement | null)[]>([]);
  const onKey = (e: KeyboardEvent, i: number) => {
    const d = e.key === "ArrowRight" || e.key === "ArrowDown" ? 1 : e.key === "ArrowLeft" || e.key === "ArrowUp" ? -1 : 0;
    if (!d) return;
    e.preventDefault();
    const next = (i + d + inputs.length) % inputs.length;
    onSelect(inputs[next].slug);
    refs.current[next]?.focus();
  };

  return (
    <section aria-labelledby="xh-inputs-title">
      <h2 id="xh-inputs-title" className="m-0 text-2xl font-bold tracking-[-0.01em]">{unit ?? "1 birlik"} uchun nima kerak</h2>
      <p className="m-0 mt-1 text-xs text-[rgb(var(--ds-text-muted))]">Kartani bosing: shu xomashyoni kimdan olish mumkinligi pastda ochiladi</p>
      <div role="radiogroup" aria-label="Xomashyo"
        className="-mx-1 mt-4 flex snap-x gap-3 overflow-x-auto px-1 pb-2 md:grid md:grid-cols-2 md:overflow-visible xl:grid-cols-4">
        {inputs.map((inp, i) => {
          const on = inp.slug === selected;
          return (
            <button key={inp.slug} ref={(el) => { refs.current[i] = el; }} type="button" role="radio" aria-checked={on}
              tabIndex={on ? 0 : -1} onClick={() => onSelect(inp.slug)} onKeyDown={(e) => onKey(e, i)}
              className={`flex w-[260px] shrink-0 snap-start flex-col rounded-2xl p-4 text-left shadow-[0_1px_2px_rgba(16,24,40,0.05)] transition md:w-auto focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[rgb(var(--xh-brand))] ${
                on ? "bg-[rgb(var(--xh-brand-deep))] text-white" : "bg-[rgb(var(--ds-surface))] text-[rgb(var(--ds-text))] hover:ring-1 hover:ring-[rgb(var(--xh-brand))]"}`}>
              <span className="flex items-start gap-3">
                <span aria-hidden="true" className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-sm font-bold ${on ? "bg-white/15" : "bg-[rgb(var(--xh-sky))] text-[rgb(var(--xh-brand))]"}`}>{i + 1}</span>
                <span className="text-sm font-semibold leading-snug">{inp.name}</span>
              </span>
              {inp.qty != null ? (
                <>
                  <span className="mt-3 text-2xl font-bold tabular-nums">{fmtQty(inp.qty)} <span className="text-xs font-medium">{inp.unit}</span></span>
                  <span className={`mt-2 block h-1.5 rounded ${on ? "bg-white/25" : "bg-[rgb(var(--ds-border))]"}`} aria-hidden="true">
                    <span className={`block h-1.5 rounded ${on ? "bg-white" : "bg-[rgb(var(--xh-brand))]"}`} style={{ width: `${Math.max(2, inp.share ?? 0)}%` }} />
                  </span>
                  <span className="mt-1 text-[11px] opacity-80">umumiy vaznning {inp.share ?? "—"}% qismi</span>
                </>
              ) : (
                <>
                  <span className="mt-3 text-sm font-medium">Birga hisoblangan</span>
                  {inp.combined_with && <span className="mt-1 text-[11px] opacity-80">{inp.combined_with.toLowerCase()} miqdori ichida</span>}
                </>
              )}
              <span className={`mt-3 block border-t pt-2 text-[11px] leading-relaxed ${on ? "border-white/20" : "border-[rgb(var(--ds-border))] text-[rgb(var(--ds-text-muted))]"}`}>
                {inp.import_usd != null && <>Import {inp.import_year}: <b>{formatUsd(inp.import_usd)}</b><br /></>}
                {inp.main_country && <>asosan {inp.main_country}{inp.main_share != null && ` (${inp.main_share}%)`}<br /></>}
                {inp.inner_price && <>Ichki narx: <b>{groupNum(inp.inner_price.value)} so'm / {inp.inner_price.unit}</b></>}
              </span>
            </button>
          );
        })}
      </div>
      {qtySource && (
        <details className="group mt-2 text-xs text-[rgb(var(--ds-text-muted))]">
          <summary className="inline-flex cursor-pointer list-none items-center gap-1 font-medium text-[rgb(var(--xh-brand))]">
            <ChevronRight className="h-3.5 w-3.5 transition group-open:rotate-90" aria-hidden="true" /> Miqdorlar qayerdan olingan
          </summary>
          <p className="mb-0 mt-1 pl-5">{qtySource}</p>
        </details>
      )}
    </section>
  );
}

/** XH-08: tanlangan xomashyo — ichki bozor narxi (chapda) va shu faoliyat turidagi korxonalar soni (o'ngda). */
export function InputPanel({ input, detail }: { input: ProductInput; detail: InputDetail | undefined }) {
  const price = detail?.price;
  const act = detail?.activity;
  return (
    <div className="grid gap-4 lg:grid-cols-[3fr_2fr]">
      <div className="rounded-2xl bg-[rgb(var(--ds-surface))] p-6 shadow-[0_1px_2px_rgba(16,24,40,0.05)]">
        <p className="m-0 text-sm font-semibold">{input.name}, ichki bozorda</p>
        {price ? (
          <>
            <p className="m-0 mt-2 text-[36px] font-bold tabular-nums leading-tight text-[rgb(var(--xh-brand))]">{groupNum(price.value)} so'm / {price.unit}</p>
            {price.product && <p className="m-0 mt-2 text-xs text-[rgb(var(--ds-text-muted))]">{price.product}</p>}
            <p className="m-0 mt-1 text-xs text-[rgb(var(--ds-text-muted))]">
              {price.source && (price.source.url
                ? <a href={price.source.url} target="_blank" rel="noreferrer" className="font-medium text-[rgb(var(--xh-brand))] underline">{price.source.label}</a>
                : <span className="font-medium text-[rgb(var(--xh-brand))] underline decoration-dotted">{price.source.label}</span>)}
              {price.date && `, ${formatDate(price.date)}`}{price.note && `. ${price.note}`}
            </p>
          </>
        ) : <p className="m-0 mt-2 text-sm text-[rgb(var(--ds-text-muted))]">Ichki narx hali to'planmagan</p>}
      </div>
      <div className="rounded-2xl bg-[rgb(var(--xh-mint))] p-6 text-[rgb(var(--xh-on-tint))]">
        {act ? (
          <>
            <p className="m-0 text-xs font-semibold leading-snug">{act.name}</p>
            <p className="m-0 mt-2 text-[36px] font-bold tabular-nums leading-tight">{groupNum(act.count)}</p>
            <p className="m-0 text-xs opacity-80">faol korxona, {formatDate(act.date)} holatiga</p>
            <ul className="m-0 mt-3 list-none space-y-1 p-0 text-xs">
              {act.regions.map((r) => (
                <li key={r.name} className="flex justify-between"><span>{r.name}</span><b className="tabular-nums">{r.count}</b></li>
              ))}
            </ul>
          </>
        ) : <p className="m-0 text-sm opacity-80">Shu xomashyo bo'yicha korxonalar soni hali yuklanmagan</p>}
      </div>
    </div>
  );
}
