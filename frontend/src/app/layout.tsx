import { Activity, BarChart3, LayoutDashboard, LineChart, Sparkles, type LucideIcon } from 'lucide-react';
import { useEffect, useRef, type ReactNode } from 'react';
import { Link, NavLink, Outlet, useLocation } from 'react-router';
import logo from '../../../inly.png';

const navigation = [
  { to: '/', name: 'Dashboard', icon: LayoutDashboard },
  { to: '/forecast', name: 'Forecast', icon: LineChart },
  { to: '/analisis-forecast', name: 'Analisis Forecast', icon: BarChart3 },
  { to: '/rekomendasi', name: 'Rekomendasi', icon: Sparkles },
  { to: '/market', name: 'Market', icon: Activity },
];

export function Layout() {
  const { pathname } = useLocation();
  const main = useRef<HTMLElement>(null);
  const title = navigation.find(item => item.to === pathname)?.name ?? 'Halaman tidak ditemukan';
  useEffect(() => {
    document.title = `${title} | InsightLytics`;
    main.current?.focus({ preventScroll: true });
    window.scrollTo(0, 0);
  }, [pathname, title]);

  return <div className="min-h-screen">
    <a className="sr-only focus:not-sr-only focus:fixed focus:z-50 focus:bg-white focus:p-4" href="#konten">Lewati ke konten</a>
    <header className="border-b border-slate-200 bg-white">
      <div className="mx-auto flex min-h-17 max-w-[1360px] flex-wrap items-center gap-x-7 gap-y-1 px-4 py-2 sm:px-7 lg:px-9">
        <Link to="/" className="flex min-h-11 shrink-0 items-center gap-2.5 rounded-lg">
          <span className="relative grid size-9 shrink-0 place-items-center overflow-hidden rounded-lg bg-blue-50 text-blue-700">
            <Activity size={20} aria-hidden="true" />
            <img src={logo} alt="" className="absolute inset-0 size-full bg-blue-50 object-contain p-1" onError={e => e.currentTarget.hidden = true} />
          </span>
          <strong className="text-lg tracking-tight">InsightLytics</strong>
        </Link>
        <nav aria-label="Navigasi utama" className="flex w-full flex-wrap gap-1 border-t border-slate-100 pt-1.5 md:w-auto md:border-0 md:pt-0">
          {navigation.map(({ to, name, icon: Icon }) => <NavLink end key={to} to={to} className="nav-item">
            <Icon className="hidden shrink-0 min-[410px]:block" size={16} aria-hidden="true" /> <span>{name}</span>
          </NavLink>)}
        </nav>
        <div className="ml-auto hidden items-center gap-2 border-l border-slate-200 pl-5 text-sm font-medium text-slate-600 xl:flex"><span className="size-2 rounded-full bg-blue-500" aria-hidden="true" /> Analitik E-Commerce</div>
      </div>
    </header>
    <main id="konten" ref={main} tabIndex={-1} className="mx-auto max-w-[1360px] px-4 pt-7 pb-10 focus-visible:outline-none sm:px-7 lg:px-9 lg:pt-8"><Outlet /></main>
  </div>;
}

export function PageTitle({ title, description, aside }: { title: string; description: string; aside?: ReactNode }) {
  return <div className="mb-6 flex flex-wrap items-end justify-between gap-3">
    <div><h1>{title}</h1><p className="mt-1.5 text-sm leading-6 text-slate-600">{description}</p></div>
    {aside}
  </div>;
}

export function Empty({ title, text, icon: Icon = BarChart3 }: { title: string; text: string; icon?: LucideIcon }) {
  return <div className="grid justify-items-center px-4 py-8 text-center">
    <span className="iconbox mb-3"><Icon size={20} aria-hidden="true" /></span>
    <h3 className="font-semibold">{title}</h3><p className="mt-1 max-w-md text-sm leading-6 text-slate-600">{text}</p>
  </div>;
}

export function NotFound() {
  return <><PageTitle title="Halaman tidak ditemukan" description="Alamat ini tidak tersedia." /><Link className="button primary" to="/">Kembali ke Dashboard</Link></>;
}
