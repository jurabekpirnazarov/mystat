import { useState, type ReactNode } from "react";
import { ChevronRight, Factory, Ship, Store, Truck } from "lucide-react";
import { formatUsd, groupNum, type ContactGroups, type ContactRow, type InputDetail } from "../../api/production";
import LockedRow from "./LockedRow";

interface Props {
  inputName: string;
  detail: InputDetail | undefined;
  codes?: { oked?: string[]; hs?: string[]; mxik?: string[] };
  unlocked: boolean;
  contacts?: ContactGroups;
  onOpen: () => void;
}

const TONE = {
  sky: "bg-[rgb(var(--xh-sky))]", sand: "bg-[rgb(var(--xh-sand))]", mint: "bg-[rgb(var(--xh-mint))]", slate: "bg-[rgb(var(--xh-slate))]",
};

function Card({ tone, icon, title, subtitle, children }: {
  tone: "sky" | "sand" | "mint" | "slate"; icon: ReactNode; title: string; subtitle: string; children: ReactNode;
}) {
  return (
    <article className={`flex flex-col gap-3 rounded-2xl p-5 text-[rgb(var(--xh-on-tint))] ${TONE[tone]}`}>
      <header className="flex items-start justify-between gap-3">
        <div>
          <h3 className="m-0 text-lg font-bold">{title}</h3>
          <p className="m-0 text-xs opacity-75">{subtitle}</p>
        </div>
        <span aria-hidden="true" className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-[rgb(var(--ds-surface))] text-[rgb(var(--ds-text))]">{icon}</span>
      </header>
      {children}
    </article>
  );
}

function ContactList({ rows }: { rows: ContactRow[] | undefined }) {
  if (!rows?.length) return <p className="m-0 rounded-xl bg-[rgb(var(--ds-surface))] p-3 text-xs text-[rgb(var(--ds-text-muted))]">Bu guruhda korxona topilmadi.</p>;
  return (
    <ul className="m-0 list-none space-y-2 p-0">
      {rows.map((r) => (
        <li key={`${r.stir}-${r.name}`} className="rounded-xl bg-[rgb(var(--ds-surface))] p-3 text-xs text-[rgb(var(--ds-text))]">
          <b className="text-sm">{r.name}</b>{r.stir && <span className="mono ml-2 text-[rgb(var(--ds-text-muted))]">STIR {r.stir}</span>}
          <span className="mt-1 block text-[rgb(var(--ds-text-muted))]">{[r.region, r.address, r.phone, r.site].filter(Boolean).join(" · ")}</span>
        </li>
      ))}
    </ul>
  );
}

const Count = ({ n, rest }: { n: number; rest: string }) => (
  <p className="m-0 text-sm"><b className="text-xl tabular-nums">{groupNum(n)} ta</b> <span className="opacity-80">{rest}</span></p>
);

/** XH-09: "<xomashyo>: kimdan olish mumkin" — 4 ta karta; sonlar bepul, ro'yxatlar qulf ortida. */
export default function SupplierCards({ inputName, detail, codes, unlocked, contacts, onOpen }: Props) {
  const s = detail?.suppliers;
  const [years, setYears] = useState(false);
  const top = (r?: { name: string; count: number } | null) => (r ? `faol korxona, eng ko'pi: ${r.name}, ${r.count} ta` : "faol korxona");
  const lock = (title: string, text: string, warehouse = true) =>
    <LockedRow title={title} text={text} fromWarehouse={warehouse} unlocked={unlocked} onOpen={onOpen} />;

  return (
    <section aria-labelledby="xh-suppliers-title">
      <h2 id="xh-suppliers-title" className="m-0 text-2xl font-bold tracking-[-0.01em]">{inputName}: kimdan olish mumkin</h2>
      {!s ? (
        <p className="mt-3 rounded-2xl bg-[rgb(var(--ds-surface))] p-5 text-sm text-[rgb(var(--ds-text-muted))]">Bu xomashyo bo'yicha yetkazib beruvchilar ma'lumoti hali yuklanmagan.</p>
      ) : (
        <div className="mt-4 grid gap-4 lg:grid-cols-2">
          <Card tone="sky" icon={<Factory className="h-5 w-5" />} title="O'zimizda ishlab chiqaruvchilar"
            subtitle={s.local ? `Ochiq manbada ${s.local.found} ta zavod topildi` : "Ma'lumot hali yuklanmagan"}>
            {unlocked && contacts ? <ContactList rows={contacts.local} /> : (
              <>
                {lock("Zavodlar nomi va aloqasi", "telefon, manzil, sayt", false)}
                {lock("Reyestrdagi korxonalar", "nomi, STIR, viloyat va tumani")}
              </>
            )}
          </Card>

          <Card tone="sand" icon={<Ship className="h-5 w-5" />} title="Chetdan olib keluvchilar" subtitle="Importyor korxonalar va davlatlar">
            {s.importers ? (
              <>
                <p className="m-0 text-sm">
                  <b className="text-xl tabular-nums">{formatUsd(s.importers.value_usd)}</b>{" "}
                  <span className="opacity-80">
                    {s.importers.year}-yilda keltirildi
                    {s.importers.growth_pct != null && `, o'tgan yildan ${s.importers.growth_pct}% ${s.importers.growth_pct >= 0 ? "ko'p" : "kam"}`}.
                  </span>
                </p>
                {(s.importers.weight_t != null || s.importers.note) && (
                  <p className="m-0 text-xs opacity-80">{s.importers.weight_t != null && `Vazni ${groupNum(s.importers.weight_t)} tonna. `}{s.importers.note}</p>
                )}
                {(s.importers.by_year?.length || s.importers.by_country?.length) ? (
                  <div>
                    <button type="button" aria-expanded={years} onClick={() => setYears((v) => !v)}
                      className="inline-flex items-center gap-1 rounded-full bg-[rgb(var(--ds-surface))] px-3 py-1 text-xs font-medium text-[rgb(var(--xh-brand))]">
                      <ChevronRight className={`h-3.5 w-3.5 transition ${years ? "rotate-90" : ""}`} aria-hidden="true" /> Davlatlar va yillar
                    </button>
                    {years && (
                      <div className="mt-2 grid gap-3 rounded-xl bg-[rgb(var(--ds-surface))] p-3 text-xs text-[rgb(var(--ds-text))] sm:grid-cols-2">
                        <table className="w-full">
                          <caption className="pb-1 text-left font-semibold">Yillar</caption>
                          <tbody>{s.importers.by_year?.map((y) => <tr key={y.year}><td>{y.year}</td><td className="text-right tabular-nums">{formatUsd(y.value_usd)}</td></tr>)}</tbody>
                        </table>
                        <table className="w-full">
                          <caption className="pb-1 text-left font-semibold">Davlatlar</caption>
                          <tbody>{s.importers.by_country?.map((c) => <tr key={c.name}><td>{c.name}</td><td className="text-right tabular-nums">{c.share}%</td></tr>)}</tbody>
                        </table>
                      </div>
                    )}
                  </div>
                ) : null}
              </>
            ) : <p className="m-0 text-xs opacity-80">Import ma'lumoti hali yuklanmagan</p>}
            {unlocked && contacts ? <ContactList rows={contacts.importers} /> : lock("Olib kelgan korxonalar ro'yxati", "nomi, STIR, hududi va aloqasi")}
          </Card>

          <Card tone="mint" icon={<Store className="h-5 w-5" />} title="Ulgurji sotuvchilar" subtitle="Kichik hajmda olish uchun">
            {s.wholesale ? <Count n={s.wholesale.count} rest={top(s.wholesale.top_region)} /> : <p className="m-0 text-xs opacity-80">Ma'lumot hali yuklanmagan</p>}
            {unlocked && contacts ? <ContactList rows={contacts.wholesale} /> : lock("Korxonalar ro'yxati", "nomi, STIR, telefoni va manzili")}
          </Card>

          <Card tone="slate" icon={<Truck className="h-5 w-5" />} title="Tashish va ombor" subtitle="Yetkazib berish xizmati">
            {s.logistics ? <Count n={s.logistics.count} rest={top(s.logistics.top_region)} /> : <p className="m-0 text-xs opacity-80">Ma'lumot hali yuklanmagan</p>}
            {unlocked && contacts ? <ContactList rows={contacts.logistics} /> : lock("Korxonalar ro'yxati", "nomi, STIR, telefoni va manzili")}
          </Card>
        </div>
      )}
      <p className="mb-0 mt-3 text-xs text-[rgb(var(--ds-text-muted))]">Eng kam buyurtma hajmi va sifat belgisi rasmiy manbalarda yo'q, ularni korxonaning o'zidan so'rang.</p>
      {codes && (
        <details className="group mt-2 text-xs text-[rgb(var(--ds-text-muted))]">
          <summary className="inline-flex cursor-pointer list-none items-center gap-1 font-medium text-[rgb(var(--xh-brand))]">
            <ChevronRight className="h-3.5 w-3.5 transition group-open:rotate-90" aria-hidden="true" /> Mutaxassislar uchun: kodlar
          </summary>
          <dl className="mb-0 mt-1 grid grid-cols-[auto_1fr] gap-x-3 gap-y-1 pl-5">
            {codes.oked?.length ? <><dt>OKED</dt><dd className="mono m-0">{codes.oked.join(", ")}</dd></> : null}
            {codes.hs?.length ? <><dt>TN VED (HS)</dt><dd className="mono m-0">{codes.hs.join(", ")}</dd></> : null}
            {codes.mxik?.length ? <><dt>MXIK</dt><dd className="mono m-0">{codes.mxik.join(", ")}</dd></> : null}
          </dl>
        </details>
      )}
    </section>
  );
}
