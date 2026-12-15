import { useEffect, useMemo, useState } from 'react';
import { ArrowUpRight, CalendarDays, ChartNoAxesCombined, Database, Layers3, Lightbulb, ShoppingCart, Wallet, type LucideIcon } from 'lucide-react';
import { Link } from 'react-router';
import { Area, CartesianGrid, ComposedChart, Legend, Line, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { Empty, PageTitle } from './layout';

type Row = Record<string, string | number>;
const colors = ['#2563eb', '#0e7490', '#7c3aed', '#b45309', '#15803d', '#be185d'];
export const number = new Intl.NumberFormat('id-ID');
const compact = new Intl.NumberFormat('id-ID', { notation: 'compact', maximumFractionDigits: 1 });
const money = (value: number) => `Rp ${number.format(value)}`;
const axis = (value: number) => compact.format(value);
const keys = (rows: Row[]) => [...new Set(rows.flatMap(row => Object.keys(row).filter(key => key !== 'year' && key !== 'month_str')))];

function useMarket(year = '') {
  const [result, setResult] = useState<{ key: string; rows?: Row[]; error?: boolean }>();
  const [attempt, retry] = useState(0);
  const key = `${year}:${attempt}`;
  useEffect(() => {
    const controller = new AbortController();
    const query = year ? `?${new URLSearchParams({ level: 'monthly', year })}` : '';
    fetch(`/api/market/trends${query}`, { signal: controller.signal })
      .then(async response => {
        if (!response.ok) throw Error('Market API');
        const payload: unknown = await response.json();
        const period = year ? 'month_str' : 'year';
        if (!Array.isArray(payload) || !payload.every(row => row && typeof row === 'object' &&
          typeof row[period] === (year ? 'string' : 'number') &&
          Object.entries(row).every(([k, v]) => k === period || typeof v === 'number' && Number.isFinite(v)))) throw Error('Format Market API');
        if (!controller.signal.aborted) setResult({ key, rows: payload });
      }).catch(() => { if (!controller.signal.aborted) setResult({ key, error: true }); });
    return () => controller.abort();
  }, [key, year]);
  return { rows: result?.key === key ? result.rows : undefined, error: result?.key === key && result.error, retry: () => retry(n => n + 1) };
}

function DataNotice({ data }: { data: ReturnType<typeof useMarket> }) {
  if (data.error) return <div role="alert" className="p-5 text-sm text-slate-700">Data Market API tidak dapat dimuat. <button className="button secondary ml-2" onClick={data.retry}>Coba lagi</button></div>;
  if (!data.rows) return <p role="status" className="px-5 py-8 text-slate-600">Memuat data Market API…</p>;
  return <Empty title="Belum ada data pasar" text="Tidak ada data untuk periode yang dipilih." />;
}

function RevenueChart({ rows, categories, palette = categories, total = false }: { rows: Row[]; categories: string[]; palette?: string[]; total?: boolean }) {
  const period = rows[0]?.month_str ? 'month_str' : 'year';
  const series = total ? ['Total penjualan'] : categories;
  const points = rows.map(row => ({
    ...row, ...(total ? { 'Total penjualan': categories.reduce((sum, cat) => sum + Number(row[cat] ?? 0), 0) } : {}),
  }));
  if (!rows.length || !categories.length) return <Empty title="Tidak ada seri untuk ditampilkan" text="Data penjualan tidak tersedia untuk kategori atau periode ini." />;
  return <div className={total ? 'h-[224px] min-w-0' : 'h-[300px] min-w-0 sm:h-[285px]'} role="group" aria-label={`Grafik penjualan berdasarkan ${period === 'year' ? 'tahun' : 'bulan'}, dalam rupiah`}>
    <ResponsiveContainer width="100%" height="100%">
      <ComposedChart data={points} margin={{ top: 8, right: 12, left: 0, bottom: 4 }} accessibilityLayer>
        <CartesianGrid stroke="#e5ebf3" vertical={false} strokeDasharray="4 4" />
        <XAxis dataKey={period} tick={{ fill: '#475569', fontSize: 12 }} tickLine={false} axisLine={{ stroke: '#e2e8f0' }} tickMargin={10} minTickGap={20} tickFormatter={value => period === 'year' ? String(value) : String(value).slice(5)} />
        <YAxis tick={{ fill: '#475569', fontSize: 12 }} tickLine={false} axisLine={false} tickFormatter={axis} width={57} />
        <Tooltip formatter={value => money(Number(value))} labelFormatter={value => String(value)} />
        {!total && <Legend wrapperStyle={{ fontSize: 14, paddingTop: 14 }} />}
        {total
          ? <Area dataKey={series[0]} stroke="#3568d4" strokeWidth={2.5} fill="#eaf2ff" fillOpacity={1} dot={{ r: 3, fill: '#fff', strokeWidth: 2 }} activeDot={{ r: 5 }} type="linear" isAnimationActive={false} />
          : series.map(name => <Line key={name} dataKey={name} stroke={colors[Math.max(0, palette.indexOf(name)) % colors.length]} strokeWidth={2.5} dot={false} activeDot={{ r: 4 }} type="linear" isAnimationActive={false} />)}
      </ComposedChart>
    </ResponsiveContainer>
  </div>;
}

const summary = (rows: Row[], categories: string[]) => categories.map(name => ({
  name, sum: rows.reduce((sum, row) => sum + Number(row[name] ?? 0), 0),
})).sort((a, b) => b.sum - a.sum);

const percent = new Intl.NumberFormat('id-ID', { style: 'percent', maximumFractionDigits: 1 });
const marketTotal = (value: number) => `Rp ${compact.format(value)}`;

function MetricCard({ label, value, note, icon: Icon }: { label: string; value: string; note: string; icon: LucideIcon }) {
  return <article className="panel p-4 sm:p-5">
    <div className="flex items-center gap-2.5"><span className="iconbox"><Icon size={17} aria-hidden="true" /></span><h3 className="text-sm font-semibold text-slate-700">{label}</h3></div>
    <p className="mt-3 text-2xl leading-tight font-bold tracking-tight tabular-nums">{value}</p>
    <p className="mt-1 text-sm leading-5 text-slate-600">{note}</p>
  </article>;
}

export function Dashboard() {
  const data = useMarket();
  const rows = [...(data.rows ?? [])].sort((a, b) => Number(a.year) - Number(b.year));
  const categories = keys(rows);
  const ranking = summary(rows, categories);
  const total = ranking.reduce((sum, cat) => sum + cat.sum, 0);
  const first = rows[0];
  const latest = rows.at(-1);
  const prior = rows.at(-2);
  const period = first && latest ? first.year === latest.year ? String(first.year) : `${first.year}–${latest.year}` : undefined;
  const annualTotal = (row: Row) => categories.reduce((sum, name) => sum + Number(row[name] ?? 0), 0);
  const latestTotal = latest ? annualTotal(latest) : undefined;
  const priorTotal = prior ? annualTotal(prior) : undefined;
  const change = latestTotal !== undefined && priorTotal !== undefined && priorTotal > 0 ? (latestTotal - priorTotal) / priorTotal : undefined;
  const leading = ranking[0];
  const metrics = [
    { label: 'Kategori Produk', value: rows.length ? number.format(categories.length) : '—', note: 'Kategori dalam dataset', icon: Layers3 },
    { label: 'Total Transaksi', value: rows.length ? '65.543' : '—', note: 'Jumlah baris dataset asli', icon: ShoppingCart },
    { label: 'Total Penjualan', value: ranking.length ? marketTotal(total) : '—', note: 'Akumulasi penjualan pasar', icon: Wallet },
    { label: 'Periode Data', value: period ?? '—', note: 'Cakupan historis dataset', icon: CalendarDays },
  ];
  return <>
    <PageTitle title="Dashboard" description="Pantau kinerja penjualan dan tren historis pasar e-commerce dalam satu tampilan."
      aside={<span className="inline-flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm font-medium text-slate-700"><CalendarDays size={16} className="text-blue-700" aria-hidden="true" />{period ? `Periode data: ${period}` : 'Data historis'}</span>} />
    <section aria-labelledby="ringkasan">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2"><h2 id="ringkasan" className="section-title">Ringkasan Pasar</h2><span className="inline-flex items-center gap-1.5 text-sm text-slate-600"><Database size={15} aria-hidden="true" />Sumber: Market API</span></div>
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4 lg:gap-4">
        {metrics.map(metric => <MetricCard key={metric.label} {...metric} />)}
      </div>
    </section>
    <div className="mt-5 grid gap-4 lg:grid-cols-[minmax(0,1.65fr)_minmax(0,1fr)]">
      <section className="panel p-4 sm:p-5"><div className="mb-4 flex flex-wrap items-center justify-between gap-2"><div><h2 className="section-title">Tren Penjualan Pasar</h2><p className="mt-1 text-sm text-slate-600">Total penjualan tahunan (Rp)</p></div><Link className="button secondary" to="/market">Lihat Market <ArrowUpRight size={15} aria-hidden="true" /></Link></div>
        {rows.length ? <RevenueChart rows={rows} categories={categories} total /> : <DataNotice data={data} />}
      </section>
      <section className="panel p-4 sm:p-5"><h2 className="section-title">Penjualan per Kategori</h2><p className="mt-1 text-sm text-slate-600">Porsi terhadap total penjualan</p>
        {ranking.length ? <ol className="mt-5 space-y-3">{ranking.map(({ name, sum }) => {
          const share = total ? sum / total : 0;
          return <li key={name}><div className="mb-1 flex justify-between gap-2 text-sm"><span className="wrap-anywhere">{name}</span><strong className="shrink-0 tabular-nums">{percent.format(share)}</strong></div><div className="h-1.5 rounded-full bg-[#edf2f9]"><div className="h-full rounded-full bg-[#5080de]" style={{ width: `${Math.max(0, Math.min(share, 1)) * 100}%` }} /></div></li>;
        })}</ol> : <p className="mt-5 text-sm text-slate-600">Porsi kategori ditampilkan saat data tersedia.</p>}
      </section>
      <section className="panel flex items-start gap-3 p-4 sm:p-5"><span className="iconbox"><Lightbulb size={18} aria-hidden="true" /></span><div className="min-w-0"><h2 className="section-title">Insight Pasar</h2><p className="mt-1 text-sm leading-6 text-slate-600">{leading && total > 0 ? <><strong className="font-semibold text-slate-900">{leading.name}</strong> mencatat penjualan tertinggi, dengan kontribusi {percent.format(leading.sum / total)} terhadap total pasar. Gunakan halaman Market untuk membandingkan kategori menurut periode.</> : 'Kategori dengan kontribusi terbesar ditampilkan saat data penjualan tersedia.'}</p></div></section>
      <section className="panel flex items-start gap-3 p-4 sm:p-5"><span className="iconbox"><ChartNoAxesCombined size={18} aria-hidden="true" /></span><div className="min-w-0"><h2 className="section-title">Ringkasan Performa Bisnis</h2><p className="mt-1 text-sm leading-6 text-slate-600">{latestTotal !== undefined && latest && ranking.length ? <>Total penjualan pada <strong className="text-slate-900">{latest.year}</strong> tercatat {marketTotal(latestTotal)}.{change !== undefined && prior && <> {change === 0 ? `Tidak berubah dibanding data ${prior.year}.` : `${change > 0 ? 'Naik' : 'Turun'} ${percent.format(Math.abs(change))} dibanding data ${prior.year}.`}</>}</> : 'Ringkasan penjualan dan perbandingan antarperiode ditampilkan saat data tersedia.'}</p></div></section>
    </div>
  </>;
}

export function Market() {
  const annual = useMarket();
  const [year, setYear] = useState('');
  const monthly = useMarket(year);
  const data = year ? monthly : annual;
  const [excluded, setExcluded] = useState<string[]>([]);
  const categories = useMemo(() => keys(annual.rows ?? []), [annual.rows]);
  const rows = data.rows ?? [];
  const available = keys(rows);
  const visible = categories.filter(cat => !excluded.includes(cat) && available.includes(cat));
  const ranking = summary(rows, visible);
  return <>
    <PageTitle title="Market" description="Jelajahi tren penjualan historis pasar e-commerce menurut periode dan kategori." />
    <section className="panel mb-5 p-5"><h2 className="section-title">Filter Pasar</h2>
      <div className="mt-4 grid gap-4 sm:grid-cols-[180px_1fr]">
        <label className="text-sm font-semibold">Tahun<select className="field mt-2" value={year} onChange={e => setYear(e.target.value)}><option value="">Semua tahun</option>{annual.rows?.map(row => <option key={row.year} value={row.year}>{row.year}</option>)}</select></label>
        <fieldset><legend className="text-sm font-semibold">Kategori produk</legend><div className="mt-2 flex flex-wrap gap-2">{categories.map(cat => <label key={cat} className="chip"><input type="checkbox" checked={!excluded.includes(cat)} onChange={() => setExcluded(old => old.includes(cat) ? old.filter(item => item !== cat) : [...old, cat])} />{cat}</label>)}</div></fieldset>
      </div>
    </section>
    <section className="panel p-5"><h2 className="section-title">Tren Penjualan per Kategori</h2><p className="mt-1 mb-4 text-sm text-slate-600">{year ? `Penjualan bulanan tahun ${year}` : 'Penjualan tahunan'} (Rp) · Sumber: Market API</p>
      {rows.length ? <RevenueChart rows={rows} categories={visible} palette={categories} /> : <DataNotice data={data} />}
    </section>
    <section className="mt-5"><h2 className="section-title mb-3">Insight Kondisi Pasar</h2><div className="grid gap-4 sm:grid-cols-2">
      {[{ item: ranking[0], label: 'Rata-rata Penjualan Tertinggi', note: 'Pertimbangkan kategori ini saat mengevaluasi peluang ekspansi.' }, { item: ranking.at(-1), label: 'Rata-rata Penjualan Terendah', note: 'Pertimbangkan strategi yang lebih selektif dan efisien.' }].map(({ item, label, note }) =>
        <article className="panel p-5" key={label}><h3 className="text-sm font-semibold text-slate-700">{label}</h3><p className="mt-2 text-xl font-bold">{item?.name ?? '—'}</p>{item && <p className="mt-1 text-sm text-blue-800">{money(item.sum / rows.length)} / {year ? 'bulan' : 'tahun'}</p>}<p className="mt-2 text-sm text-slate-600">{note}</p></article>)}
    </div></section>
  </>;
}
