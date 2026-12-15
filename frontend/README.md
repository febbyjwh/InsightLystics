# InsightLytics React

Frontend React terpisah dari halaman Streamlit dan kode bisnis Python.
Figma Make menjalankan React dan MarketApi melalui konfigurasi bootstrap repo.

- React lokal: jalankan `pnpm install --frozen-lockfile` dan `pnpm dev`.
  Jalankan MarketApi dari direktori `MarketApi/` dengan
  `python -m uvicorn main:app --host 127.0.0.1 --port 8000` menggunakan
  dependensi Python proyek. Vite meneruskan `/api/market/` ke MarketApi.
- Pembanding Streamlit: dengan MarketApi yang sama berjalan, jalankan
  `python -m streamlit run InsightLystics.py` dari root repo.
- Build: `pnpm verify`. Pada host produksi, arahkan `/api/market/` ke MarketApi
  tanpa prefix `/api`, dan gunakan fallback `index.html` untuk rute React.
- `ForecastIntegration` adalah titik integrasi untuk prediksi, analisis,
  rekomendasi, dan PDF. Tidak ada kontrak URL atau hasil simulasi di tahap ini.
