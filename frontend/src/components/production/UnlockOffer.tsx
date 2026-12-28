import { useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { Check, Receipt, Unlock } from "lucide-react";
import { formatSom, notifyCreditsChanged } from "../../api/credits";
import { unlockProduct, type UnlockResult, type UnlockState } from "../../api/production";
import { loginUrl } from "../../utils/loginRedirect";

const INCLUDES = [
  "Xomashyoni chetdan olib kelgan korxonalar: nomi, STIR, hududi va aloqasi",
  "O'zimizdagi ishlab chiqaruvchilar va raqobatchilar ro'yxati, qayerga sotishi, tumanlar kesimi",
  "Ulgurji sotuvchi, tashuvchi va omborlar: nomi, STIR, telefoni va manzili",
  "Tannarx, boshlang'ich mablag' va qoplanish hisobi: o'z sonlaringiz bilan",
  "Biznes pasport (PDF) va xomashyo smetasi (Excel)",
];

interface Props {
  slug: string;
  state: UnlockState;
  onUnlocked: (r: UnlockResult) => void;
}

const timeOf = (iso: string | null) => {
  if (!iso) return "";
  const d = new Date(iso);
  return `${d.toLocaleDateString("ru-RU")} ${d.toLocaleTimeString("ru-RU", { hour: "2-digit", minute: "2-digit" })}`;
};

/** XH-10: pullik blok. Narx va muddat backend'dan (`CreditPrice`, `PRODUCTION_UNLOCK_HOURS`), hamyondan yechiladi. */
export default function UnlockOffer({ slug, state, onUnlocked }: Props) {
  const location = useLocation();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const price = state.price != null ? formatSom(state.price) : "—";

  const pay = async () => {
    setBusy(true);
    setError(null);
    try {
      const r = await unlockProduct(slug);
      if (r.balance != null) notifyCreditsChanged(r.balance);
      onUnlocked(r);
    } catch (e) {
      const data = (e as { response?: { data?: { detail?: string } } })?.response?.data;
      setError(data?.detail || "Ochib bo'lmadi. Qayta urinib ko'ring.");
    } finally {
      setBusy(false);
    }
  };

  const btn = "flex h-12 w-full items-center justify-center gap-2 rounded-xl text-[15px] font-bold";
  let action: JSX.Element;
  let note: string | null = null;
  if (state.unlocked) {
    action = (
      <p role="status" className={`${btn} m-0 bg-white/10 text-white`}>
        <Unlock className="h-4 w-4" aria-hidden="true" />
        {state.expires_at ? `Ochiq: ${timeOf(state.expires_at)} gacha` : "Ochiq"}
      </p>
    );
  } else if (state.reason === "no_contacts" || state.contacts_count === 0) {
    action = <span className={`${btn} cursor-not-allowed bg-white/15 text-white/80`}>Ro'yxat hali yuklanmagan</span>;
    note = "Bu mahsulot bo'yicha korxonalar ro'yxati tayyorlanmoqda. Ro'yxat bo'lmasa pul yechilmaydi.";
  } else if (state.reason === "login") {
    action = <Link to={loginUrl(location.pathname + location.search)} className={`${btn} bg-[rgb(var(--xh-amber))] text-[rgb(22_32_48)] hover:brightness-105 hover:no-underline`}>Kirish va ochish: {price}</Link>;
    note = "To'lash uchun tizimga kiring, keyin shu sahifaga qaytasiz.";
  } else if (state.reason === "insufficient") {
    action = <Link to="/cabinet/credits" className={`${btn} bg-[rgb(var(--xh-amber))] text-[rgb(22_32_48)] hover:brightness-105 hover:no-underline`}>Hamyonni to'ldirish</Link>;
    note = `Kerak: ${price}, hamyonda: ${formatSom(state.balance ?? 0)}.`;
  } else if (state.reason === "unavailable") {
    action = <span className={`${btn} cursor-not-allowed bg-white/15 text-white/80`}>Hozir mavjud emas</span>;
  } else {
    action = (
      <button type="button" onClick={pay} disabled={busy}
        className={`${btn} bg-[rgb(var(--xh-amber))] text-[rgb(22_32_48)] hover:brightness-105 disabled:opacity-60`}>
        {busy ? "To'lanmoqda…" : `To'lash va ochish: ${price}`}
      </button>
    );
  }

  return (
    <section id="xh-unlock" aria-labelledby="xh-unlock-title" tabIndex={-1}
      className="scroll-mt-24 rounded-2xl bg-[rgb(var(--xh-ink))] p-6 text-white focus:outline-none sm:p-7">
      <div className="flex items-start justify-between gap-4">
        <span aria-hidden="true" className="flex h-10 w-10 items-center justify-center rounded-xl bg-[rgb(var(--xh-amber))] text-[rgb(22_32_48)]">
          <Receipt className="h-5 w-5" />
        </span>
        <span className="text-2xl font-extrabold tabular-nums text-[rgb(var(--xh-amber))]">{price}</span>
      </div>
      <h2 id="xh-unlock-title" className="mb-3 mt-4 text-xl font-bold">Kimdan olish: nomi va telefoni</h2>
      <ul className="m-0 mb-4 list-none space-y-2 p-0 text-sm text-white/90">
        {INCLUDES.map((t) => (
          <li key={t} className="flex items-start gap-2"><Check className="mt-0.5 h-4 w-4 shrink-0 text-[#5be37a]" aria-hidden="true" />{t}</li>
        ))}
      </ul>
      <p className="mb-4 text-xs text-white/75">
        {state.contacts_count > 0 ? `Ochiladigan ro'yxatda ${state.contacts_count} ta korxona bor. ` : ""}Natija {state.hours} soat davomida ochiq turadi, shu vaqt ichida qayta ochish pul yechmaydi.
      </p>
      {action}
      {note && <p className="mb-0 mt-2 text-center text-xs text-white/75">{note}</p>}
      {error && <p role="alert" className="mb-0 mt-2 text-center text-xs text-[#ffb4b4]">{error}</p>}
    </section>
  );
}
