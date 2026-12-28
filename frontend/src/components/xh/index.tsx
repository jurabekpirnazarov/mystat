import { useRef, type KeyboardEvent, type ReactNode } from "react";
import { Link } from "react-router-dom";
import type { LucideIcon } from "lucide-react";
import { X } from "lucide-react";

/**
 * MAHSULOT_SAHIFA_DIZAYN.md XH-01..XH-06 umumiy qismlari: xizmat qobig'i (teal sarlavha + yumaloq panel), kartalar,
 * segment tablar va hero. Mahsulot sahifasi va scoring sahifalari (korxona profili, kontragent tekshiruvi) shularni ishlatadi.
 */

export const xhShadow = "shadow-[0_1px_2px_rgba(16,24,40,0.05)]";

export function XhShell({ icon: Icon, overline, title, closeTo, closeLabel = "Yopish", children }: {
  icon: LucideIcon; overline: string; title: string; closeTo?: string; closeLabel?: string; children: ReactNode;
}) {
  return (
    <div className="mx-auto mb-10 max-w-[1200px] overflow-hidden rounded-3xl bg-[rgb(var(--ds-bg))] shadow-[0_18px_40px_-28px_rgba(16,24,40,0.35)] ring-1 ring-[rgb(var(--ds-border))]">
      <header className="flex items-start justify-between gap-4 bg-[linear-gradient(120deg,rgb(var(--xh-brand))_0%,rgb(var(--xh-brand-deep))_100%)] px-6 py-5 text-white sm:px-8">
        <div className="flex items-center gap-4">
          <span aria-hidden="true" className="flex h-11 w-11 items-center justify-center rounded-xl bg-white/15"><Icon className="h-6 w-6" /></span>
          <div>
            <p className="m-0 text-xs text-white/80">{overline}</p>
            <p className="m-0 text-lg font-bold sm:text-xl">{title}</p>
          </div>
        </div>
        {closeTo && (
          <Link to={closeTo} aria-label={closeLabel}
            className="rounded-xl bg-white/15 p-2 text-white hover:bg-white/25 focus-visible:outline focus-visible:outline-2 focus-visible:outline-white">
            <X className="h-5 w-5" aria-hidden="true" />
          </Link>
        )}
      </header>
      <div className="space-y-8 p-4 sm:p-6 lg:p-8">{children}</div>
    </div>
  );
}

export function XhCard({ title, aside, children, className = "" }: {
  title?: ReactNode; aside?: ReactNode; children: ReactNode; className?: string;
}) {
  return (
    <section className={`rounded-2xl bg-[rgb(var(--ds-surface))] p-5 text-[rgb(var(--ds-text))] ${xhShadow} ${className}`}>
      {(title || aside) && (
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          {title && <h2 className="m-0 text-base font-bold">{title}</h2>}
          {aside}
        </div>
      )}
      {children}
    </section>
  );
}

export type XhTone = "mint" | "deep" | "amber" | "white" | "sky" | "sand" | "slate";

const TONES: Record<XhTone, string> = {
  mint: "bg-[rgb(var(--xh-mint))] text-[rgb(var(--xh-on-tint))]",
  deep: "bg-[rgb(var(--xh-brand-deep))] text-white",
  amber: "bg-[rgb(var(--xh-amber))] text-[rgb(22_32_48)]",
  white: "bg-[rgb(var(--ds-surface))] text-[rgb(var(--ds-text))]",
  sky: "bg-[rgb(var(--xh-sky))] text-[rgb(var(--xh-on-tint))]",
  sand: "bg-[rgb(var(--xh-sand))] text-[rgb(var(--xh-on-tint))]",
  slate: "bg-[rgb(var(--xh-slate))] text-[rgb(var(--xh-on-tint))]",
};

/** XH-05 uslubidagi rangli KPI kartasi. */
export function XhKpi({ tone, icon, title, children, foot, className = "" }: {
  tone: XhTone; icon: ReactNode; title: string; children: ReactNode; foot?: ReactNode; className?: string;
}) {
  const iconCls = tone === "deep" ? "bg-white/15" : "bg-white/70 dark:bg-white/10";
  return (
    <article className={`flex min-h-[200px] flex-col rounded-2xl p-5 ${xhShadow} ${TONES[tone]} ${className}`}>
      <h3 className="m-0 flex items-center gap-2 text-sm font-semibold">
        <span aria-hidden="true" className={`flex h-8 w-8 items-center justify-center rounded-lg ${iconCls}`}>{icon}</span>{title}
      </h3>
      <div className="mt-3 flex-1">{children}</div>
      {foot && <p className="mb-0 mt-3 border-t border-current/15 pt-3 text-xs opacity-80">{foot}</p>}
    </article>
  );
}

export const XhBig = ({ children }: { children: ReactNode }) => <p className="m-0 text-[32px] font-bold leading-tight tabular-nums">{children}</p>;
export const XhSmall = ({ children }: { children: ReactNode }) => <p className="m-0 mt-1 text-xs opacity-80">{children}</p>;

/** XH-04 uslubidagi hero: chapda nom va tavsif, o'ngda shaffof karta. */
export function XhHero({ badges, icon: Icon, title, titleId, subtitle, children, aside, foot }: {
  badges?: ReactNode; icon: LucideIcon; title: string; titleId: string; subtitle?: ReactNode; children?: ReactNode;
  aside?: ReactNode; foot?: ReactNode;
}) {
  return (
    <section aria-labelledby={titleId} className={`overflow-hidden rounded-2xl bg-[rgb(var(--ds-surface))] ${xhShadow}`}>
      <div className="relative overflow-hidden bg-[linear-gradient(120deg,rgb(var(--xh-brand-deep))_0%,rgb(var(--xh-brand))_100%)] p-6 text-white sm:p-8">
        <svg aria-hidden="true" className="pointer-events-none absolute -right-16 -top-16 h-72 w-72 opacity-20" viewBox="0 0 200 200">
          <circle cx="100" cy="100" r="98" fill="none" stroke="white" />
          <circle cx="100" cy="100" r="60" fill="none" stroke="white" />
        </svg>
        <div className="relative flex flex-wrap items-start gap-6">
          <div className="min-w-0 flex-[3_1_420px]">
            {badges && <div className="mb-4 flex flex-wrap items-center gap-2">{badges}</div>}
            <div className="flex items-center gap-4">
              <span aria-hidden="true" className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl bg-white/15"><Icon className="h-7 w-7" /></span>
              <h1 id={titleId} className="m-0 break-words text-[clamp(26px,3.6vw,40px)] font-bold leading-tight tracking-[-0.02em]">{title}</h1>
            </div>
            {subtitle && <p className="mb-0 mt-3 max-w-2xl text-[15px] text-white/90">{subtitle}</p>}
            {children}
          </div>
          {aside && <div className="min-w-[240px] flex-[1_1_280px] rounded-2xl border border-white/20 bg-white/10 p-5">{aside}</div>}
        </div>
      </div>
      {foot && <div className="px-6 py-3 text-xs text-[rgb(var(--ds-text-muted))] sm:px-8">{foot}</div>}
    </section>
  );
}

export const XhPill = ({ children }: { children: ReactNode }) => (
  <span className="inline-flex items-center gap-1.5 rounded-full bg-white/15 px-3 py-1 text-xs font-semibold">{children}</span>
);

/** XH-06: segment tablar (`role="tablist"`, chap/o'ng strelka). */
export function XhTabs<T extends string>({ tabs, value, onChange, label, idPrefix = "xh", className = "" }: {
  tabs: { id: T; label: ReactNode }[]; value: T; onChange: (t: T) => void; label: string; idPrefix?: string; className?: string;
}) {
  const refs = useRef<(HTMLButtonElement | null)[]>([]);
  const onKey = (e: KeyboardEvent, i: number) => {
    const d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
    if (!d) return;
    e.preventDefault();
    const n = (i + d + tabs.length) % tabs.length;
    onChange(tabs[n].id);
    refs.current[n]?.focus();
  };
  return (
    <div role="tablist" aria-label={label} className={`flex gap-1 overflow-x-auto rounded-2xl bg-[rgb(var(--ds-surface))] p-1.5 ${xhShadow} ${className}`}>
      {tabs.map((t, i) => {
        const on = t.id === value;
        return (
          <button key={t.id} ref={(el) => { refs.current[i] = el; }} type="button" role="tab" id={`${idPrefix}-tab-${t.id}`}
            aria-selected={on} aria-controls={`${idPrefix}-tabpanel`} tabIndex={on ? 0 : -1}
            onClick={() => onChange(t.id)} onKeyDown={(e) => onKey(e, i)}
            className={`min-w-max flex-1 rounded-xl px-4 py-2.5 text-[13px] font-semibold transition focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[rgb(var(--xh-brand))] ${
              on ? "bg-[rgb(var(--xh-brand))] text-white" : "text-[rgb(var(--ds-text-muted))] hover:bg-[rgb(var(--ds-bg))]"}`}>
            {t.label}
          </button>
        );
      })}
    </div>
  );
}

export const xhBtnPrimary = "inline-flex items-center gap-2 rounded-xl bg-[rgb(var(--xh-brand))] px-4 py-2.5 text-sm font-semibold text-white hover:brightness-110 disabled:opacity-60";
export const xhBtnSecondary = `inline-flex items-center gap-2 rounded-xl bg-[rgb(var(--ds-surface))] px-4 py-2.5 text-sm font-semibold text-[rgb(var(--ds-text))] ${xhShadow} hover:ring-1 hover:ring-[rgb(var(--xh-brand))] disabled:opacity-60`;
