import { Database, Lock } from "lucide-react";

interface Props {
  title: string;
  text: string;
  /** "Ma'lumotlar ombordan keladi" belgisi */
  fromWarehouse?: boolean;
  unlocked?: boolean;
  onOpen: () => void;
}

/**
 * XH-10: qulflangan qator — sariq qulf, nima ochilishi, "Ochish" tugmasi.
 * "Ochish" alohida oyna ochmaydi: pastdagi yagona pullik blokka (`#xh-unlock`) olib boradi.
 */
export default function LockedRow({ title, text, fromWarehouse, unlocked, onOpen }: Props) {
  return (
    <div className="flex items-center gap-3 rounded-xl bg-[rgb(var(--ds-surface))] p-3 shadow-[0_1px_2px_rgba(16,24,40,0.05)]">
      <span aria-hidden="true" className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-[rgb(var(--xh-amber))] text-[rgb(22_32_48)]">
        <Lock className="h-4 w-4" />
      </span>
      <div className="min-w-0 flex-1 text-[13px] leading-snug">
        <p className="m-0 text-[rgb(var(--ds-text))]"><b>{title}:</b> <span className="text-[rgb(var(--ds-text-muted))]">{text}</span></p>
        {fromWarehouse && (
          <span className="mt-1 inline-flex items-center gap-1 rounded-md bg-[rgb(var(--xh-sky))] px-1.5 py-0.5 text-[11px] font-medium text-[rgb(var(--xh-on-tint))]">
            <Database className="h-3 w-3" aria-hidden="true" /> Ma'lumotlar ombordan keladi
          </span>
        )}
      </div>
      <button type="button" onClick={onOpen}
        className="shrink-0 rounded-lg bg-[rgb(var(--xh-brand))] px-4 py-2 text-sm font-semibold text-white hover:brightness-110 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[rgb(var(--xh-brand))]">
        {unlocked ? "Ko'rish" : "Ochish"}
      </button>
    </div>
  );
}
