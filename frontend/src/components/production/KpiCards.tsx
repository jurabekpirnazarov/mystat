import type { ReactNode } from "react";
import { Factory, Gauge, Lock, Receipt, Ship } from "lucide-react";
import { formatDate, formatUsd, groupNum, type ProductDetail } from "../../api/production";

const REGIONS_TOTAL = 14; // 12 viloyat, Qoraqalpog'iston, Toshkent shahri

function Card({ tone, icon, title, children, foot }: {
  tone: "mint" | "deep" | "amber" | "white"; icon: ReactNode; title: string; children: ReactNode; foot?: ReactNode;
}) {
  const cls = {
    mint: "bg-[rgb(var(--xh-mint))] text-[rgb(var(--xh-on-tint))]",
    deep: "bg-[rgb(var(--xh-brand-deep))] text-white",
    amber: "bg-[rgb(var(--xh-amber))] text-[rgb(22_32_48)]",
    white: "bg-[rgb(var(--ds-surface))] text-[rgb(var(--ds-text))]",
  }[tone];
  const iconCls = tone === "deep" ? "bg-white/15" : "bg-white/70 dark:bg-white/10";
  return (
    <article className={`flex min-h-[230px] flex-col rounded-2xl p-5 shadow-[0_1px_2px_rgba(16,24,40,0.05)] ${cls}`}>
      <h3 className="m-0 flex items-center gap-2 text-sm font-semibold">
        <span aria-hidden="true" className={`flex h-8 w-8 items-center justify-center rounded-lg ${iconCls}`}>{icon}</span>{title}
      </h3>
      <div className="mt-3 flex-1">{children}</div>
      {foot && <p className="mb-0 mt-3 border-t border-current/15 pt-3 text-xs opacity-80">{foot}</p>}
    </article>
  );
}

const Big = ({ children }: { children: ReactNode }) => <p className="m-0 text-[32px] font-bold leading-tight tabular-nums">{children}</p>;
const Small = ({ children }: { children: ReactNode }) => <p className="m-0 mt-1 text-xs opacity-80">{children}</p>;

/** XH-05: 4 ta KPI kartasi. Ma'lumot yo'q bo'lsa "—" va sababi (karta yashirilmaydi). */
export default function KpiCards({ product, onOpenLocked }: { product: ProductDetail; onOpenLocked: () => void }) {
  const k = product.kpi ?? {};
  const producers = k.producers;
  const imports = k.imports;
  const bars = producers ? [...producers.by_region].sort((a, b) => b.count - a.count) : [];
  const max = bars[0]?.count || 1;
  const top = bars[0];

  return (
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      <Card tone="mint" icon={<Factory className="h-4 w-4" />} title="Ishlab chiqaruvchilar"
        foot={top ? `Eng ko'pi: ${top.name}, ${top.count} ta. ${producers?.note ?? ""}` : "Manba: korxonalar reyestri"}>
        {producers ? (
          <>
            <Big>{groupNum(producers.count)} ta</Big>
            <Small>faol korxona, {formatDate(producers.date)}</Small>
            <div className="mt-3 flex h-12 items-end gap-1" role="img"
              aria-label={`Viloyatlar bo'yicha: ${bars.map((b) => `${b.name} ${b.count}`).join(", ")}`}>
              {Array.from({ length: REGIONS_TOTAL }, (_, i) => bars[i]).map((b, i) => (
                <span key={i} title={b ? `${b.name}: ${b.count}` : undefined}
                  className={b ? "w-2.5 rounded-sm bg-[#1f8a4c]" : "h-0.5 w-2.5 rounded-sm bg-current opacity-25"}
                  style={b ? { height: `${Math.max(8, (b.count / max) * 100)}%` } : undefined} />
              ))}
            </div>
          </>
        ) : <><Big>—</Big><Small>hali yuklanmagan</Small></>}
      </Card>

      <Card tone="deep" icon={<Gauge className="h-4 w-4" />} title="Bozor sig'imi" foot="Manba: Milliy statistika qo'mitasi">
        {k.market_size ? (
          <><Big>{groupNum(k.market_size.value)} {k.market_size.unit}</Big><Small>{k.market_size.year}-yil</Small></>
        ) : <><Big>—</Big><Small>hali yuklanmagan</Small></>}
      </Card>

      <Card tone="amber" icon={<Ship className="h-4 w-4" />} title="Import hajmi"
        foot={imports ? `Mahalliy mahsulot o'rnini bosishi mumkin bo'lgan hajm.${imports.countries_total ? ` Jami ${imports.countries_total} ta davlatdan.` : ""}` : undefined}>
        {imports ? (
          <>
            <Big>{formatUsd(imports.value_usd)}</Big>
            <Small>chetdan olib kelindi, {imports.year}</Small>
            <ul className="m-0 mt-3 list-none space-y-1.5 p-0">
              {imports.top.map((c) => (
                <li key={c.name} className="text-xs">
                  <span className="flex justify-between"><span>{c.name}</span><b className="tabular-nums">{c.share}%</b></span>
                  <span className="mt-0.5 block h-1 rounded bg-black/15" aria-hidden="true">
                    <span className="block h-1 rounded bg-[rgb(22_32_48)]" style={{ width: `${c.share}%` }} />
                  </span>
                </li>
              ))}
            </ul>
          </>
        ) : <><Big>—</Big><Small>hali yuklanmagan</Small></>}
      </Card>

      <Card tone="white" icon={<Receipt className="h-4 w-4 text-[rgb(var(--xh-brand))]" />} title="Tannarx va chakana"
        foot="Miqdor, import narxi va tarif tayyor turadi, siz o'z sonlaringizga almashtirasiz.">
        {k.cost ? <Big>{groupNum(k.cost.value)} {k.cost.unit}</Big> : <Big>—</Big>}
        <Small>Hisob to'lovdan keyin ochiladi</Small>
        <div className="mt-3 flex flex-wrap gap-1.5">
          {["Xomashyo", "Elektr va gaz", "Ish haqi", "Boshqa xarajatlar"].map((c) => (
            <button key={c} type="button" onClick={onOpenLocked}
              className="inline-flex items-center gap-1 rounded-full border border-[rgb(var(--xh-amber))] bg-[rgb(var(--xh-amber-soft))] px-2 py-0.5 text-[11px] font-medium text-[rgb(var(--ds-text))]">
              <Lock className="h-3 w-3" aria-hidden="true" />{c}
            </button>
          ))}
        </div>
      </Card>
    </div>
  );
}
