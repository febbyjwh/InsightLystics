import { createContext, useContext, useState, type FormEvent, type ReactNode } from 'react';
import { Activity, ArrowRight, BarChart3, Download, Lightbulb, LineChart, RefreshCw, ShieldAlert, ShieldCheck, Sparkles, Target, TrendingDown, TrendingUp } from 'lucide-react';
import { Link } from 'react-router';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { Empty, PageTitle } from './layout';

const categories = ['Makanan & Minuman', 'Elektronik', 'Handphone & Tablet', 'Olahraga', 'Pertukangan', 'Kesehatan'];
export type Input = { category: string; price: number; units: number; products: number; rating: number; promotion: boolean };
export type Prediction = { id: string; category: string; growth: number; trend: string; trendLabel?: string; risk: string };
export type FeatureContribution = { feature: string; inputValue: string | number; contribution: number; interpretation: string };
export type LimeContribution = { feature: string; contribution: number; interpretation: string };
export type Explanation = {
  importance: { feature: string; contribution: number }[];
  shap?: string[];
  lime?: Array<string | LimeContribution>;
  localContributions?: FeatureContribution[];
  positiveFactors?: FeatureContribution[];
  negativeFactors?: FeatureContribution[];
  conclusion?: string;
  summary?: {
    positiveFeatures?: number;
    negativeFeatures?: number;
    dominantFeature?: string;
    rawOutput?: number;
    adjustedOutput?: number;
    adjustmentExplanation?: string;
  };
};
type MarketingImpact = string | { category: string; description: string };
export type Recommendation = {
  context?: string;
  diagnosis: string[];
  impacts: MarketingImpact[];
  strategies: {
    title: string;
    priority?: number;
    priorityLabel?: string;
    impact: string;
    reasons?: string[];
    steps: string[];
    example: string;
  }[];
};

// Implement this adapter only when the agreed Python contracts are available.
export interface ForecastIntegration {
  predict(input: Input): Promise<Prediction>;
  analyze(id: string): Promise<Explanation>;
  recommend(id: string): Promise<Recommendation>;
  pdf(id: string): Promise<Blob>;
}

type Run = { prediction?: Prediction; explanation?: Explanation; recommendation?: Recommendation };
const Workflow = createContext<{ integration?: ForecastIntegration; run: Run; setRun: React.Dispatch<React.SetStateAction<Run>> } | null>(null);
export function WorkflowProvider({ children, integration }: { children: ReactNode; integration?: ForecastIntegration }) {
  const [run, setRun] = useState<Run>({});
  return <Workflow.Provider value={{ run, setRun, integration }}>{children}</Workflow.Provider>;
}
const useWorkflow = () => useContext(Workflow)!;

const defaults = { category: categories[0], price: '', units: '', products: '', rating: 0, promotion: 'Tidak' };
const numericFields = [
  { key: 'price', label: 'Rata-rata harga produk (Rp)', placeholder: 'Contoh: 75000' },
  { key: 'units', label: 'Unit terjual bulan lalu', placeholder: 'Contoh: 120' },
  { key: 'products', label: 'Jumlah produk aktif', placeholder: 'Contoh: 15' },
] as const;

function PredictionCard({ prediction }: { prediction: Prediction }) {
  const isIncreasing = prediction.trend === 'kenaikan';
  const isDecreasing = prediction.trend === 'penurunan';
  const isStable = prediction.trend === 'fluktuatif' || prediction.trendLabel?.toLocaleLowerCase('id-ID').includes('stabil');
  const trendLabel = isIncreasing
    ? 'Kenaikan'
    : isDecreasing
      ? 'Penurunan'
      : isStable
        ? 'Stabil'
        : prediction.trendLabel ?? prediction.trend;
  const TrendIcon = isIncreasing ? TrendingUp : isDecreasing ? TrendingDown : Activity;
  const trendAccent = isIncreasing
    ? 'bg-emerald-50 text-emerald-700'
    : isDecreasing
      ? 'bg-rose-50 text-rose-700'
      : 'bg-slate-100 text-slate-600';
  const normalizedRisk = prediction.risk.toLocaleLowerCase('id-ID');
  const riskLevel = normalizedRisk.includes('perubahan cukup besar')
    ? 'Tinggi'
    : normalizedRisk.includes('indikasi kenaikan')
      ? 'Sedang'
      : normalizedRisk.includes('perubahan relatif kecil')
        ? 'Rendah'
        : 'Sesuai indikasi';
  const RiskIcon = riskLevel === 'Rendah' ? ShieldCheck : ShieldAlert;
  const riskAccent = riskLevel === 'Rendah'
    ? 'text-emerald-700'
    : riskLevel === 'Tinggi'
      ? 'text-rose-700'
      : riskLevel === 'Sedang'
        ? 'text-amber-700'
        : 'text-slate-600';
  const growth = new Intl.NumberFormat('id-ID', { minimumFractionDigits: 2, maximumFractionDigits: 2 });

  return <div className="mt-4 space-y-3">
    <div className="rounded-xl border border-blue-100 bg-blue-50 p-4 sm:p-5">
      <p className="text-sm font-medium text-blue-900">Prediksi pertumbuhan bulan berikutnya</p>
      <div className="mt-1 flex flex-wrap items-center gap-x-3 gap-y-1">
        <p className="text-4xl leading-none font-bold tracking-tight text-[#17233a] tabular-nums sm:text-5xl">{growth.format(prediction.growth)}%</p>
        <span className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-semibold ${trendAccent}`}>
          <TrendIcon size={15} aria-hidden="true" />{trendLabel}
        </span>
      </div>
      <p className="mt-2 text-sm text-slate-600">Estimasi pertumbuhan penjualan</p>
    </div>

    <div className="grid grid-cols-2 gap-3">
      <div className="rounded-lg border border-slate-200 bg-slate-50 p-3 sm:p-4">
        <div className="flex items-center gap-2 text-slate-500"><TrendIcon size={16} aria-hidden="true" /><h3 className="text-xs font-medium sm:text-sm">Arah Tren</h3></div>
        <p className="mt-1.5 text-sm font-semibold text-slate-800 sm:text-base">{trendLabel}</p>
      </div>
      <div className="rounded-lg border border-slate-200 bg-slate-50 p-3 sm:p-4">
        <div className="flex items-center gap-2 text-slate-500"><RiskIcon size={16} aria-hidden="true" /><h3 className="text-xs font-medium sm:text-sm">Tingkat Risiko</h3></div>
        <p className={`mt-1.5 text-sm font-semibold sm:text-base ${riskAccent}`}>{riskLevel}</p>
      </div>
    </div>

    <div className="flex items-start gap-3 rounded-lg border border-slate-200 bg-white p-3 sm:p-4">
      <span className="mt-0.5 grid size-8 shrink-0 place-items-center rounded-lg bg-amber-50 text-amber-700"><ShieldAlert size={17} aria-hidden="true" /></span>
      <div className="min-w-0">
        <h3 className="text-sm font-semibold text-slate-800">Indikasi Risiko</h3>
        <p className="mt-1 text-sm leading-5 text-slate-600">{prediction.risk}</p>
      </div>
    </div>
  </div>;
}

const output = new Intl.NumberFormat('id-ID', { maximumFractionDigits: 3 });
const importanceFormat = new Intl.NumberFormat('id-ID', { maximumFractionDigits: 2 });
const factorShareFormat = new Intl.NumberFormat('id-ID', { maximumFractionDigits: 1 });
const businessLabels: Record<string, string> = {
  'Total Produk Terjual': 'Jumlah Produk Terjual',
  'Rating Produk': 'Penilaian Produk',
  'Revenue Bulan Lalu': 'Penjualan Bulan Lalu',
  'Revenue Dua Bulan Lalu': 'Penjualan Dua Bulan Lalu',
  'Unit Terjual Bulan Lalu': 'Produk Terjual Bulan Lalu',
  'Rata-rata Revenue 3 Bulan': 'Rata-rata Penjualan 3 Bulan',
  'Fluktuasi Revenue 3 Bulan': 'Perubahan Penjualan 3 Bulan',
  'Rasio Review Positif': 'Ulasan Positif',
};

function SectionEmpty({ text }: { text: string }) {
  return <p className="mt-3 rounded-lg border border-dashed border-slate-300 bg-slate-50 px-4 py-5 text-sm leading-6 text-slate-600">{text}</p>;
}

function businessLabel(feature: string) {
  return businessLabels[feature] ?? feature;
}

function businessInterpretation(text: string) {
  const cleaned = text
    .replace(/memperkuat output model/gi, 'mendukung proyeksi penjualan')
    .replace(/menahan output model/gi, 'memberi tekanan pada proyeksi penjualan')
    .replace(/pada output model/gi, 'pada proyeksi penjualan')
    .replace(/Faktor ini turut diperhitungkan oleh model\.?/gi, 'Penjelasan bisnis untuk faktor ini belum tersedia.')
    .replace(/diperhitungkan oleh model/gi, 'berkaitan dengan penjualan');
  return Object.entries(businessLabels).reduce(
    (result, [technicalLabel, label]) => result.split(technicalLabel).join(label),
    cleaned,
  );
}

function businessNarrative(item: FeatureContribution | undefined, limeRows: LimeContribution[]) {
  if (!item) return 'Penjelasan bisnis untuk faktor ini belum tersedia.';
  const lime = limeRows.find(row =>
    row.feature === item.feature &&
    Math.sign(row.contribution) === Math.sign(item.contribution) &&
    row.interpretation.trim(),
  );
  const interpretation = businessInterpretation(lime?.interpretation ?? item.interpretation);
  return interpretation.includes('Penjelasan bisnis untuk faktor ini belum tersedia.')
    ? 'Penjelasan bisnis untuk faktor ini belum tersedia.'
    : interpretation;
}

function conciseBusinessNarrative(item: FeatureContribution | undefined, limeRows: LimeContribution[]) {
  const narrative = businessNarrative(item, limeRows);
  if (!item || narrative.includes('belum tersedia')) return narrative;
  const clauses = narrative.split(';');
  return clauses.length > 1
    ? `${businessLabel(item.feature)}: ${clauses[clauses.length - 1].trim()}`
    : narrative;
}

function AnalysisSummary({ prediction }: { prediction: Prediction }) {
  return <dl className="grid gap-3 sm:grid-cols-3">
    <div className="summary-tile"><dt>Prediksi Pertumbuhan</dt><dd>{output.format(prediction.growth)}%</dd></div>
    <div className="summary-tile"><dt>Ringkasan Tren</dt><dd className="text-lg! leading-6!">{prediction.trendLabel ?? prediction.trend}</dd></div>
    <div className="summary-tile"><dt>Indikasi Risiko</dt><dd className="text-sm! leading-5! font-semibold!">{prediction.risk}</dd></div>
  </dl>;
}

export function Forecast() {
  const { integration, run, setRun } = useWorkflow();
  const [form, setForm] = useState(defaults);
  const [status, setStatus] = useState('');
  const [busy, setBusy] = useState(false);
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!integration) return setStatus('Prediksi tidak dijalankan. Endpoint forecasting Python belum terhubung.');
    setBusy(true); setStatus(''); setRun({});
    try {
      const prediction = await integration.predict({ category: form.category, price: Number(form.price), units: Number(form.units), products: Number(form.products), rating: form.rating, promotion: form.promotion === 'Ya' });
      setRun({ prediction });
    } catch { setStatus('Prediksi gagal dijalankan. Silakan coba lagi.'); }
    finally { setBusy(false); }
  }
  return <>
    <PageTitle title="Forecast" description="Siapkan kondisi penjualan saat ini untuk memprediksi pertumbuhan bulan berikutnya." />
    <div className="grid items-start gap-4 lg:grid-cols-[minmax(0,1.45fr)_minmax(0,1fr)]">
      <form onSubmit={submit} className="panel p-5 sm:p-6">
        <h2 className="section-title">Kondisi Penjualan Saat Ini</h2><p className="mt-1 text-sm text-slate-600">Isi kategori dan indikator penjualan bisnis Anda.</p>
        <div className="mt-5 grid gap-4 sm:grid-cols-2">
          <label className="block text-sm font-semibold">Kategori produk<select className="field mt-2" value={form.category} onChange={e => setForm({ ...form, category: e.target.value })}>{categories.map(cat => <option key={cat}>{cat}</option>)}</select></label>
          {numericFields.map(({ key, label, placeholder }) => <label key={key} className="block text-sm font-semibold">{label}<input className="field mt-2" type="number" min={1} step={1} required placeholder={placeholder} value={form[key]} onChange={e => setForm({ ...form, [key]: e.target.value })} /></label>)}
          <label className="block text-sm font-semibold"><span className="flex justify-between gap-2">Rata-rata rating <output className="text-blue-800">{form.rating.toLocaleString('id-ID', { minimumFractionDigits: 1 })} / 5</output></span><input className="h-11 w-full accent-blue-700" type="range" min={0} max={5} step={0.1} value={form.rating} onChange={e => setForm({ ...form, rating: Number(e.target.value) })} /></label>
          <label className="block text-sm font-semibold">Promo aktif<select className="field mt-2" value={form.promotion} onChange={e => setForm({ ...form, promotion: e.target.value })}><option>Tidak</option><option>Ya</option></select></label>
        </div>
        {!integration && <p className="notice mt-4">Layanan prediksi Python belum terhubung. Anda dapat mengisi dan mereset formulir, tetapi prediksi belum dapat dijalankan.</p>}
        {status && <p className="mt-3 text-sm text-slate-700" role="status">{status}</p>}
        <div className="mt-5 flex flex-wrap gap-2"><button className="button primary" disabled={busy}><LineChart size={17} />{busy ? 'Memproses…' : 'Buat Prediksi'}</button><button type="button" className="button secondary" disabled={busy} onClick={() => { setForm(defaults); setRun({}); setStatus('Form dan hasil analisis dikosongkan.'); }}><RefreshCw size={16} />Reset</button></div>
      </form>
      <section className="panel p-5 sm:p-6">
        <header className="flex items-center justify-between gap-3">
          <h2 className="section-title">Hasil Prediksi</h2>
          {run.prediction && <span className="inline-flex shrink-0 items-center gap-1.5 rounded-full bg-blue-50 px-2.5 py-1 text-xs font-medium text-blue-800">
            <span className="size-1.5 rounded-full bg-blue-600" aria-hidden="true" />Prediksi tersedia
          </span>}
        </header>
        {run.prediction ? <>
          <PredictionCard prediction={run.prediction} />
          <Link className="button secondary mt-3" to="/analisis-forecast">Lihat Analisis Forecast <ArrowRight size={16} /></Link>
        </> : <Empty title="Belum ada hasil prediksi" text="Pertumbuhan penjualan, arah tren, dan indikasi risiko akan tampil setelah model Python menghasilkan prediksi." icon={Activity} />}
      </section>
    </div>
    <Link to="/market" className="button secondary mt-5">Lihat kondisi Market <ArrowRight size={16} /></Link>
  </>;
}

export function Analysis() {
  const { integration, run, setRun } = useWorkflow();
  const [status, setStatus] = useState('');
  const [busy, setBusy] = useState(false);
  async function analyze() {
    if (!integration || !run.prediction) return;
    const { id } = run.prediction;
    setBusy(true); setStatus('');
    try {
      const explanation = await integration.analyze(id);
      setRun(old => old.prediction?.id === id ? { ...old, explanation } : old);
    } catch { setStatus('Analisis tidak dapat dimuat. Silakan coba lagi.'); }
    finally { setBusy(false); }
  }
  const explanation = run.explanation;
  const localRows = explanation?.localContributions ?? [];
  const positiveRows = explanation?.positiveFactors ?? localRows.filter(item => item.contribution > 0);
  const negativeRows = explanation?.negativeFactors ?? localRows.filter(item => item.contribution < 0);
  const limeRows = (explanation?.lime ?? []).filter(
    (item): item is LimeContribution => typeof item !== 'string',
  );
  const positiveCount = explanation?.summary?.positiveFeatures ?? positiveRows.length;
  const negativeCount = explanation?.summary?.negativeFeatures ?? negativeRows.length;
  const topFactors = [...(explanation?.importance ?? [])]
    .sort((a, b) => b.contribution - a.contribution)
    .slice(0, 6)
    .map(item => ({ ...item, feature: businessLabel(item.feature) }));
  const topFactor = topFactors[0];
  const topFactorLocal = localRows.find(item => businessLabel(item.feature) === topFactor?.feature);
  const sortedLocal = [...localRows].sort((a, b) => Math.abs(b.contribution) - Math.abs(a.contribution));
  const factorImpacts = sortedLocal
    .filter(item => businessLabel(item.feature) !== topFactor?.feature)
    .slice(0, 3);
  const totalImportance = topFactors.reduce((sum, item) => sum + item.contribution, 0);
  const driver = [...positiveRows].sort((a, b) => b.contribution - a.contribution)[0];
  const challenge = [...negativeRows].sort((a, b) => a.contribution - b.contribution)[0];
  const outlook = run.prediction?.trendLabel ?? run.prediction?.trend;
  const growthText = run.prediction ? `${output.format(run.prediction.growth)}%` : 'belum tersedia';
  const totalLocalFactors = positiveCount + negativeCount;
  const positiveShare = totalLocalFactors ? positiveCount / totalLocalFactors * 100 : 0;
  const negativeShare = totalLocalFactors ? negativeCount / totalLocalFactors * 100 : 0;
  const factorBalance = positiveCount === negativeCount
    ? `Jumlah faktor pendorong dan penekan seimbang (${positiveCount} masing-masing).`
    : positiveCount > negativeCount
      ? `Faktor pendorong lebih banyak (${positiveCount}) daripada faktor penekan (${negativeCount}).`
      : `Faktor penekan lebih banyak (${negativeCount}) daripada faktor pendorong (${positiveCount}).`;
  const conditionInsight = explanation && run.prediction
    ? `${factorBalance} Forecast memproyeksikan ${outlook} sebesar ${growthText}. ${driver ? conciseBusinessNarrative(driver, limeRows) : 'Interpretasi bisnis untuk faktor pendorong belum tersedia.'}`
    : 'Insight kondisi bisnis akan tersedia setelah hasil Forecast dan analisis dimuat.';
  const conclusion = run.prediction && topFactor
    ? `Kondisi bisnis menunjukkan ${outlook} dengan proyeksi pertumbuhan ${growthText}. ${driver ? `Pendorong utama saat ini adalah ${businessLabel(driver.feature)}.` : 'Belum ada faktor pendorong yang teridentifikasi.'} ${challenge ? `Tantangan utama adalah ${businessLabel(challenge.feature)}.` : 'Belum ada faktor penghambat yang teridentifikasi.'}`
    : 'Kesimpulan bisnis akan tersedia setelah hasil Forecast dan analisis berhasil dimuat.';

  return <>
    <PageTitle title="Analisis Forecast" description="Pahami risiko dan faktor yang memengaruhi hasil prediksi penjualan." />
    <section className="panel p-4 sm:p-5"><h2 className="section-title mb-3">Ringkasan Hasil Forecasting</h2>
      {run.prediction ? <AnalysisSummary prediction={run.prediction} /> : <Empty title="Belum ada data Forecast" text="Jalankan Forecast untuk melihat ringkasan dan risiko bisnis." />}
      <div className="mt-3 flex flex-wrap items-center gap-3">
        {!run.prediction && <Link className="button secondary" to="/forecast">Buka Forecast <ArrowRight size={16} /></Link>}
        {run.prediction && integration && !run.explanation && <button className="button primary" disabled={busy} onClick={analyze}>{busy ? 'Menganalisis…' : 'Muat Analisis Bisnis'}</button>}
        {status && <p role="status" className="text-sm text-slate-700">{status}</p>}
      </div>
    </section>

    <section className="panel mt-4 p-4 sm:p-5">
      <h2 className="section-title">Faktor Utama yang Memengaruhi Pertumbuhan Penjualan</h2>
      <div className="mt-3 grid items-center gap-4 lg:grid-cols-[minmax(0,1.35fr)_minmax(260px,1fr)]">
        <div>
          {topFactors.length ? <div className="h-[250px] min-w-0">
            <ResponsiveContainer>
              <BarChart data={topFactors} layout="vertical" margin={{ left: 4, right: 20, top: 4, bottom: 4 }} accessibilityLayer>
                <CartesianGrid horizontal={false} stroke="#e2e8f0" />
                <XAxis type="number" tick={{ fontSize: 11, fill: '#475569' }} axisLine={false} tickLine={false} />
                <YAxis dataKey="feature" type="category" width={180} tick={{ fontSize: 11, fill: '#334155' }} axisLine={false} tickLine={false} />
                <Tooltip formatter={value => importanceFormat.format(Number(value))} />
                <Bar dataKey="contribution" name="Besarnya pengaruh" fill="#3568d4" radius={[0, 5, 5, 0]} isAnimationActive={false} />
              </BarChart>
            </ResponsiveContainer>
          </div> : <SectionEmpty text="Faktor utama belum tersedia dalam hasil analisis." />}
        </div>
        <article className="rounded-xl border border-blue-100 bg-blue-50 p-4">
          <h3 className="text-sm font-semibold text-blue-950">Insight Utama</h3>
          {topFactor ? <>
            <p className="mt-2 text-sm leading-6 text-slate-700">
              {`Penjualan diperkirakan ${outlook ?? 'berubah'} sebesar ${growthText}. ${topFactor.feature} menjadi faktor yang paling berpengaruh (${totalImportance ? `${importanceFormat.format(topFactor.contribution / totalImportance * 100)}% dari total pengaruh enam faktor teratas` : 'nilai pengaruh tersedia'}).`}
            </p>
            <p className="mt-2 text-sm leading-6 text-slate-700">
              {businessNarrative(topFactorLocal, limeRows)}
            </p>
          </> : <p className="mt-2 text-sm leading-6 text-slate-700">Insight bisnis akan tersedia setelah hasil analisis berhasil dimuat.</p>}
        </article>
      </div>
    </section>

    <section className="mt-4 grid gap-4 lg:grid-cols-2">
      <article className="panel p-4 sm:p-5">
        <h2 className="section-title">Kondisi Bisnis Saat Ini</h2>
        <div className="mt-3 grid grid-cols-2 gap-3">
          <dl className="rounded-lg border border-slate-200 bg-slate-50 p-3">
            <div className="flex items-center gap-2">
              <span className="grid size-8 shrink-0 place-items-center rounded-lg bg-emerald-50 text-emerald-700"><TrendingUp size={17} aria-hidden="true" /></span>
              <dt className="text-sm font-semibold text-slate-700">Faktor Pendorong</dt>
            </div>
            <dd className="mt-2 text-2xl leading-none font-bold tabular-nums">{explanation ? positiveCount : '—'}</dd>
            <p className="mt-1 text-xs text-slate-600">Mendukung pertumbuhan</p>
          </dl>
          <dl className="rounded-lg border border-slate-200 bg-slate-50 p-3">
            <div className="flex items-center gap-2">
              <span className="grid size-8 shrink-0 place-items-center rounded-lg bg-rose-50 text-rose-700"><TrendingDown size={17} aria-hidden="true" /></span>
              <dt className="text-sm font-semibold text-slate-700">Faktor Penekan</dt>
            </div>
            <dd className="mt-2 text-2xl leading-none font-bold tabular-nums">{explanation ? negativeCount : '—'}</dd>
            <p className="mt-1 text-xs text-slate-600">Menahan pertumbuhan</p>
          </dl>
        </div>
        <div className="mt-3 rounded-lg border border-slate-200 bg-white p-3">
          <h3 className="text-sm font-semibold">Komposisi Faktor Bisnis</h3>
          <div
            className="mt-2 flex h-3 overflow-hidden rounded-full bg-slate-100"
            role="img"
            aria-label={explanation
              ? `Proporsi jumlah faktor: ${positiveCount} pendorong dan ${negativeCount} penekan`
              : 'Komposisi faktor bisnis belum tersedia'}
          >
            {totalLocalFactors > 0 && <>
              <span className="h-full bg-emerald-500" style={{ width: `${positiveShare}%` }} />
              <span className="h-full bg-rose-500" style={{ width: `${negativeShare}%` }} />
            </>}
          </div>
          <div className="mt-2 flex flex-wrap justify-between gap-x-3 gap-y-1 text-xs text-slate-600">
            <span><span className="mr-1.5 inline-block size-2 rounded-full bg-emerald-500" />Pendorong: {explanation ? `${positiveCount} (${factorShareFormat.format(positiveShare)}%)` : '—'}</span>
            <span><span className="mr-1.5 inline-block size-2 rounded-full bg-rose-500" />Penekan: {explanation ? `${negativeCount} (${factorShareFormat.format(negativeShare)}%)` : '—'}</span>
          </div>
          <p className="mt-1 text-xs text-slate-500">Persentase merupakan proporsi jumlah faktor.</p>
        </div>
        <div className="mt-3 rounded-lg border border-blue-100 bg-blue-50 p-3">
          <div className="flex items-center gap-2">
            <span className="iconbox size-8"><Lightbulb size={16} aria-hidden="true" /></span>
            <h3 className="text-sm font-semibold">Insight Kondisi Bisnis</h3>
          </div>
          <p className="mt-2 text-sm leading-5 text-slate-700">{conditionInsight}</p>
        </div>
      </article>
      <article className="panel p-4 sm:p-5">
        <h2 className="section-title">Dampak Faktor terhadap Penjualan</h2>
        {factorImpacts.length ? <ul className="mt-3 space-y-2">
          {factorImpacts.map((item, index) => <li key={`${item.feature}-${index}`} className="rounded-lg border border-slate-200 px-3 py-2.5">
            <div className="flex flex-wrap items-center justify-between gap-x-3 gap-y-1">
              <h3 className="text-sm font-semibold">{businessLabel(item.feature)}</h3>
              <span className={`rounded-full px-2 py-0.5 text-xs font-semibold ${item.contribution > 0 ? 'bg-emerald-50 text-emerald-700' : item.contribution < 0 ? 'bg-rose-50 text-rose-700' : 'bg-slate-100 text-slate-600'}`}>
                {item.contribution > 0 ? 'Pendorong penjualan' : item.contribution < 0 ? 'Tekanan penjualan' : 'Pengaruh terbatas'}
              </span>
            </div>
            <p className="mt-1 text-sm leading-5 text-slate-600">
              {businessNarrative(item, limeRows)}
            </p>
          </li>)}
        </ul> : <SectionEmpty text="Penjelasan faktor pada kondisi ini belum tersedia." />}
      </article>
    </section>

    <section className="panel mt-4 p-4 sm:p-5">
      <h2 className="section-title">Kesimpulan Bisnis</h2>
      <p className="mt-2 text-sm leading-6 text-slate-700">{conclusion}</p>
    </section>
    {explanation && <Link className="button primary mt-5" to="/rekomendasi">Lihat Rekomendasi <ArrowRight size={16} /></Link>}
  </>;
}

export function Recommendations() {
  const { integration, run, setRun } = useWorkflow();
  const [status, setStatus] = useState('');
  const [busy, setBusy] = useState(false);
  async function request(pdf: boolean) {
    if (!integration || !run.prediction || !run.explanation) return;
    const { id, category } = run.prediction;
    setBusy(true); setStatus('');
    try {
      if (pdf) {
        const url = URL.createObjectURL(await integration.pdf(id));
        const link = document.createElement('a');
        link.href = url; link.download = `strategi_marketing_${category}.pdf`; link.click();
        window.setTimeout(() => URL.revokeObjectURL(url), 1000);
      } else {
        const recommendation = await integration.recommend(id);
        setRun(old => old.prediction?.id === id ? { ...old, recommendation } : old);
      }
    } catch { setStatus(pdf ? 'PDF tidak dapat diunduh.' : 'Rekomendasi tidak dapat dimuat.'); }
    finally { setBusy(false); }
  }
  const recommendation = run.recommendation;
  const impactDetails = (recommendation?.impacts ?? []).map(item => typeof item === 'string'
    ? { category: 'Dampak Marketing', description: item }
    : item);
  return <>
    <PageTitle title="Rekomendasi Strategi Digital Marketing" description={recommendation?.context ?? (run.prediction
      ? `Rekomendasi berdasarkan hasil forecasting dan analisis kategori ${run.prediction.category} dengan tren ${run.prediction.trend}.`
      : 'Rekomendasi disusun berdasarkan hasil Forecast dan Analisis Forecast.')} />
    {!recommendation && <section className="panel mb-5 p-5 text-center">
      <Empty title="Rekomendasi belum tersedia" text="Selesaikan Forecast dan Analisis Forecast agar sistem Python dapat menyiapkan strategi." icon={Sparkles} />
      {run.explanation && integration ? <button className="button primary" disabled={busy} onClick={() => request(false)}>Muat Rekomendasi</button> : <Link to="/analisis-forecast" className="button secondary">Buka Analisis Forecast <ArrowRight size={16} /></Link>}
    </section>}

    <section className="mt-5"><h2 className="section-title">Ringkasan Kondisi Bisnis</h2><p className="mt-1 text-sm text-slate-600">Diagnosis utama berdasarkan forecast dan kontribusi SHAP.</p>
      {recommendation?.diagnosis.length ? <div className="mt-4 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">{recommendation.diagnosis.map((item, index) => <article className="panel p-5" key={index}><span className="text-xs font-semibold tracking-wide text-blue-700 uppercase">Insight {index + 1}</span><p className="mt-3 text-sm leading-6 text-slate-700">{item}</p></article>)}</div> : <SectionEmpty text="Insight kondisi bisnis belum tersedia dalam respons rekomendasi." />}
    </section>

    <section className="mt-6"><h2 className="section-title">Dampak Marketing</h2><p className="mt-1 text-sm text-slate-600">Potensi dampak dari strategi yang direkomendasikan.</p>
      {impactDetails.length ? <div className="mt-4 grid gap-4 md:grid-cols-2 xl:grid-cols-3">{impactDetails.map((item, index) => <article className="panel p-5" key={`${item.category}-${index}`}><span className="inline-flex rounded-full bg-blue-50 px-3 py-1 text-xs font-semibold text-blue-800">{item.category}</span><p className="mt-3 text-sm leading-6 text-slate-700">{item.description}</p></article>)}</div> : <SectionEmpty text="Dampak marketing belum tersedia dalam respons rekomendasi." />}
    </section>

    <section className="mt-6"><h2 className="section-title">Strategi Rekomendasi</h2><p className="mt-1 text-sm text-slate-600">Prioritas, dasar analisis, dan langkah eksekusi yang dapat langsung ditindaklanjuti.</p>
      {recommendation?.strategies.length ? <div className="mt-4 grid items-stretch gap-4 lg:grid-cols-3">{recommendation.strategies.map((strategy, index) => <article className="panel flex h-full flex-col p-5 sm:p-6" key={`${strategy.title}-${index}`}>
        <div className="flex items-start gap-3"><span className="grid size-9 shrink-0 place-items-center rounded-full bg-blue-700 text-sm font-bold text-white">{strategy.priority ?? index + 1}</span><div><p className="text-xs font-semibold tracking-wide text-blue-700 uppercase">{strategy.priorityLabel ?? `Prioritas ${strategy.priority ?? index + 1}`}</p><h3 className="mt-1 text-lg font-semibold tracking-tight">{strategy.title}</h3></div></div>
        <div className="mt-5 border-t border-slate-200 pt-4"><h4 className="flex items-center gap-2 text-sm font-semibold"><Target size={16} className="text-blue-700" aria-hidden="true" />Dampak Marketing</h4><p className="mt-2 text-sm leading-6 text-slate-600">{strategy.impact || 'Dampak belum tersedia.'}</p></div>
        <div className="mt-4"><h4 className="flex items-center gap-2 text-sm font-semibold"><Lightbulb size={16} className="text-blue-700" aria-hidden="true" />Alasan berdasarkan SHAP</h4>{strategy.reasons?.length ? <ul className="mt-2 list-disc space-y-1.5 pl-5 text-sm leading-6 text-slate-600">{strategy.reasons.map((reason, reasonIndex) => <li key={reasonIndex}>{reason}</li>)}</ul> : <p className="mt-2 text-sm leading-6 text-slate-500">Alasan SHAP tidak tersedia dalam respons strategi.</p>}</div>
        <div className="mt-4"><h4 className="text-sm font-semibold">Langkah Eksekusi</h4>{strategy.steps.length ? <ol className="mt-2 space-y-2 text-sm leading-6 text-slate-600">{strategy.steps.map((step, stepIndex) => <li className="flex gap-2" key={stepIndex}><span className="font-semibold text-blue-700">{stepIndex + 1}.</span><span>{step}</span></li>)}</ol> : <p className="mt-2 text-sm text-slate-500">Langkah eksekusi belum tersedia.</p>}</div>
        <div className="notice mt-5"><strong className="block text-xs tracking-wide uppercase">Contoh praktis</strong><p className="mt-1">{strategy.example || 'Contoh belum tersedia.'}</p></div>
      </article>)}</div> : <SectionEmpty text="Detail strategi belum tersedia dalam respons rekomendasi." />}
      {recommendation && run.prediction && <p className="notice mt-5">Ringkasan tren: {run.prediction.trend} · {run.prediction.category}</p>}
      <button className="button secondary mt-5" disabled={!integration || !run.recommendation || busy} onClick={() => request(true)}><Download size={17} aria-hidden="true" />Unduh PDF Strategi</button>
      {!recommendation && <p className="mt-2 text-sm text-slate-600">PDF tersedia setelah rekomendasi berhasil dibuat.</p>}
      {status && <p role="status" className="mt-3 text-sm">{status}</p>}
    </section>
  </>;
}
