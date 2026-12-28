import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Building2, Gauge, LogIn } from "lucide-react";
import { useAuth } from "../../contexts/AuthContext";
import { fetchPrefill } from "../../hooks/usePrefill";
import { ErrorState, Skeleton } from "../../components/ui";
import { XhCard, XhShell, xhBtnPrimary, xhBtnSecondary } from "../../components/xh";
import { loginUrl } from "../../utils/loginRedirect";
import { CompanyProfileView } from "./CompanyProfile";

/**
 * "Shaxsiy scoring" (`/my-score`): kirgan foydalanuvchining o'z bali — korxonasi yoki YaTT STIR'i bo'yicha
 * (kabinet profilidagi `tin`). Begona shaxsning shaxsiy ma'lumoti ishlatilmaydi (KORXONA_SCORING.md 3-bo'lim):
 * ball faqat tadbirkorlik subyekti (STIR) uchun, egasiga hamma bo'lim bepul ochiq.
 */
export default function MyScore() {
  const { isAuthenticated } = useAuth();
  const [tin, setTin] = useState<string | null | undefined>(undefined);
  const [error, setError] = useState(false);

  useEffect(() => { document.title = "Mening ballim — shaxsiy scoring | my.stat.uz"; }, []);

  const load = () => {
    setError(false);
    setTin(undefined);
    fetchPrefill()
      .then((r) => {
        const v = r.fields.find((f) => f.field === "tin")?.value;
        setTin(r.has_organization && v ? String(v) : null);
      })
      .catch(() => setError(true));
  };
  useEffect(() => { if (isAuthenticated) load(); }, [isAuthenticated]);

  if (tin) return <CompanyProfileView stir={tin} personal />;

  return (
    <XhShell icon={Gauge} overline="Shaxsiy kabinet · Shaxsiy scoring" title="Mening ballim" closeTo="/cabinet" closeLabel="Yopish, kabinetga qaytish">
      {!isAuthenticated ? (
        <XhCard title="Ballingizni ko'rish uchun tizimga kiring">
          <p className="m-0 text-sm text-[rgb(var(--ds-text-muted))]">
            Shaxsiy scoring korxonangiz yoki yakka tartibdagi tadbirkor (YaTT) STIR'ingiz bo'yicha hisoblanadi. O'z balingizning
            hamma bo'limi, jumladan "Ball nimaga asoslangan" va "Chuqur tahlil", siz uchun bepul.
          </p>
          <Link to={loginUrl("/my-score")} className={`${xhBtnPrimary} mt-4 hover:no-underline`}><LogIn className="h-4 w-4" aria-hidden="true" /> Kirish</Link>
        </XhCard>
      ) : error ? (
        <ErrorState onRetry={load} />
      ) : tin === undefined ? (
        <Skeleton variant="card" rows={3} />
      ) : (
        <XhCard title="Profilingizga korxona yoki YaTT biriktirilmagan">
          <p className="m-0 text-sm text-[rgb(var(--ds-text-muted))]">
            Ball tadbirkorlik subyekti (STIR) uchun hisoblanadi. Kabinetda korxonangizni yoki YaTT STIR'ingizni qo'shing, shundan keyin
            balingiz shu yerda chiqadi. Boshqa korxonaning balini "Kontragentni tekshirish" orqali ko'rish mumkin.
          </p>
          <div className="mt-4 flex flex-wrap gap-2">
            <Link to="/cabinet/organization" className={`${xhBtnPrimary} hover:no-underline`}><Building2 className="h-4 w-4" aria-hidden="true" /> Korxona qo'shish</Link>
            <Link to="/check" className={`${xhBtnSecondary} hover:no-underline`}>Kontragentni tekshirish</Link>
          </div>
        </XhCard>
      )}
    </XhShell>
  );
}
