# Analisis Kebutuhan Sistem — InsightLystics

Audit statis dan diagnostik read-only, dilakukan pada 11 Desember 2026. Tidak ada paket yang dipasang, source/config yang diubah, atau model pickle yang dimuat selama audit.

## 1. Ringkasan project

InsightLystics adalah project multi-komponen:

- Aplikasi utama adalah **Streamlit** (`InsightLystics.py` beserta `pages/`), yang menggunakan model XGBoost lokal untuk forecast, SHAP/LIME untuk penjelasan, dan ReportLab untuk ekspor PDF.
- Aplikasi Streamlit meminta data tren melalui **FastAPI** lokal pada `127.0.0.1:8000`. Keduanya harus berjalan bersamaan.
- Ada **React/TypeScript/Vite** frontend terpisah di `frontend/`. Market dapat meminta data dari FastAPI, tetapi kontrak forecasting Python belum dihubungkan; fitur forecast/analisis/rekomendasi React tidak menghasilkan prediksi saat ini.
- Notebook preprocessing, training, dan evaluasi tersedia, tetapi **tidak diperlukan untuk menjalankan aplikasi** selama dataset, model, dan data training yang sudah disertakan tetap tersedia.
- Tidak ada database yang terdeteksi. Tidak ada API eksternal untuk alur aplikasi utama; HTTP yang digunakan adalah localhost. Frontend memuat font dari Google Fonts.

## 2. Teknologi dan komponen

| Lokasi | Fungsi |
|---|---|
| `InsightLystics.py` | Entry point Streamlit; beranda dan permintaan tren ke API. |
| `pages/Forecast.py` | Form input dan prediksi menggunakan `models/xgb_growth_best.pkl`. |
| `pages/Analisis Forecast.py` | Penjelasan lokal/global menggunakan SHAP dan LIME; membaca `data/split/train_data.csv`. |
| `pages/Market.py` | Grafik tren menggunakan data FastAPI dan Altair. |
| `pages/Rekomendasi.py` | Rekomendasi aturan bisnis dan ekspor laporan PDF. |
| `MarketApi/main.py` | Membuat aplikasi FastAPI dan mendaftarkan router. |
| `MarketApi/app/` | Router, controller, service, model respons, dan pemrosesan dataset API. |
| `MarketApi/data/dataset.csv` | Dataset yang benar-benar dibaca API untuk tren. API membaca path relatif `data/dataset.csv`, sehingga server harus dijalankan dari folder `MarketApi`. |
| `pipeline.py` | Kelas pipeline alternatif yang memuat preprocessor dan model dengan joblib; tidak dipanggil oleh halaman Streamlit yang ditemukan. |
| `models/` | Model XGBoost dan artefak preprocessing. Halaman Forecast saat ini langsung memakai `xgb_growth_best.pkl`; preprocessor/scaler tidak tampak dipakai oleh alur halaman itu. |
| `data/raw/`, `data/split/`, `notebook/`, `src/` | Dataset sumber, data train/test, serta notebook preprocessing/training/evaluasi. |
| `utils/session_manager.py` | Menyimpan state Streamlit dan cache ke `cache/prediction_cache.pkl`. |
| `utils/pdf_export.py` | Membuat PDF strategi; memakai `icon_eksport.png` dari root. |
| `package.json`, `pnpm-lock.yaml`, `vite.config.ts`, `frontend/` | Frontend React/Vite. Vite meneruskan `/api/market/` ke FastAPI. |
| `.mise.toml` | Menyatakan versi Python `3.12`. |
| `.figma/make/requirements.txt` | Daftar dependency runtime Python. Tidak ada `requirements.txt` di root. |

Bahasa yang ditemukan: Python, TypeScript/JavaScript, CSS, JSON/YAML, serta Jupyter Notebook. Framework/library utama: Streamlit, FastAPI, React, Vite, pandas, NumPy, XGBoost, scikit-learn, SHAP, LIME, Altair, Plotly, ReportLab, dan Recharts.

## 3. Kebutuhan software

| Software | Kebutuhan/rekomendasi |
|---|---|
| OS | Windows 10/11 64-bit cocok untuk setup lokal ini. Audit dilakukan pada Windows 11 Pro 64-bit. |
| Python | **Python 3.12** direkomendasikan karena `.mise.toml` menyatakannya. Runtime dependency mencantumkan rentang versi paket, bukan `requires-python` atau versi Python yang dipin. Python 3.10.6 yang tersedia tampak memenuhi batas bawah mayoritas dependency, tetapi bukan versi yang dinyatakan konfigurasi project; gunakan 3.12 untuk kesesuaian terbaik. |
| Virtual environment | `venv` bawaan Python. Folder `venv` saat ini sudah ada, memakai Python 3.10.6, dan hanya memiliki pip/setuptools; package aplikasi belum terpasang di dalamnya. |
| pip | Gunakan `python -m pip`; pip di venv terdeteksi 26.3.1. Upgrade pip hanya dilakukan pada langkah instalasi. |
| VS Code | Terpasang (1.150.0). Extension yang disarankan: **Python** dan **Pylance** untuk aplikasi; **Jupyter** hanya bila menjalankan notebook. Status extension tidak diperiksa. |
| Git | Terpasang (2.48.1); dibutuhkan untuk clone/update, bukan untuk menjalankan aplikasi. |
| Node.js/pnpm | Hanya untuk frontend React. Terdeteksi Node 26.14.0 dan pnpm 12.8.1; Vite 7 memerlukan Node modern. `pnpm-lock.yaml` tersedia, gunakan instalasi frozen. |
| Database/CUDA | Tidak ditemukan database dan tidak dibutuhkan CUDA/GPU. Dependency model secara eksplisit menggunakan `xgboost-cpu`. |
| Koneksi internet | Diperlukan untuk memasang paket. Frontend meminta font Google Fonts; aplikasi Python memakai API localhost, bukan layanan eksternal. |

## 4. Minimum hardware requirements

Perkiraan untuk menjalankan aplikasi lokal, bukan hasil benchmark:

- CPU x64 minimal 2 core.
- RAM minimal sekitar **4 GB** agar proses inti dapat dimulai; kondisi aktual OS dan aplikasi lain sangat memengaruhi, dan proses interpretasi SHAP/LIME dapat membutuhkan lebih banyak memori.
- Ruang kosong sekitar **2 GB** untuk virtual environment dan dependency Python; lebih besar bila juga memasang tooling notebook/frontend.
- GPU dan VRAM: **tidak ada kebutuhan minimum**. Model runtime memakai XGBoost CPU; Intel integrated GPU dapat digunakan untuk tampilan saja.
- Internet hanya untuk setup/install dan pemuatan font frontend; API dan dataset utama berjalan lokal.

## 5. Recommended hardware requirements

- CPU x64 4 core atau lebih.
- RAM **8 GB atau lebih**, terutama untuk halaman analisis SHAP/LIME dan menjalankan VS Code/browser bersamaan.
- Ruang kosong **5–10 GB** agar tersedia ruang untuk paket, cache, notebook, dan build frontend.
- GPU diskret/CUDA/VRAM tidak diperlukan. CPU-only adalah konfigurasi yang sesuai dengan dependency yang ditemukan.

## 6. Dependency dan versi

Versi di bawah adalah constraint dari `.figma/make/requirements.txt`, bukan versi yang sudah dipasang atau diuji. File dependency runtime tersedia di folder tersebut, tetapi belum ada manifest Python di root. Status “tercantum” berarti ada di manifest itu; venv aktual tetap belum memiliki library aplikasi.

| Library | Versi yang diminta | Fungsi | Status |
|---|---:|---|---|
| `streamlit` | `>=1.45,<2` | UI aplikasi dan multipage | Tercantum; belum terpasang di venv |
| `fastapi` | `>=0.115,<1` | API tren lokal | Tercantum; belum terpasang di venv |
| `uvicorn` | `>=0.34,<1` | Menjalankan FastAPI | Tercantum; belum terpasang di venv |
| `pandas` | `>=2.2.3,<3` | Membaca dan mengolah data | Tercantum; belum terpasang di venv |
| `numpy` | `>=2.1,<3` | Komputasi numerik | Tercantum; belum terpasang di venv |
| `Pillow` | `>=11,<13` | Membaca logo/gambar melalui `PIL` | Tercantum; belum terpasang di venv |
| `requests` | `>=2.32,<3` | HTTP dari Streamlit ke API lokal | Tercantum; belum terpasang di venv |
| `altair` | `>=5,<7` | Grafik halaman Market Streamlit | Tercantum; belum terpasang di venv |
| `plotly` | `>=6,<7` | Grafik pada analisis | Tercantum; belum terpasang di venv |
| `xgboost-cpu` | `>=2.1,<4` | Model prediksi XGBoost CPU | Tercantum; belum terpasang di venv |
| `scikit-learn` | `>=1.6,<2` | Ekosistem preprocessing/model dan notebook | Tercantum; belum terpasang di venv |
| `shap` | `>=0.47,<1` | Interpretasi SHAP | Tercantum; belum terpasang di venv |
| `lime` | `==0.2.0.1` | Interpretasi LIME | Tercantum; belum terpasang di venv |
| `joblib` | `>=1.4,<2` | Memuat artefak pipeline di `pipeline.py` | Tercantum; belum terpasang di venv |
| `reportlab` | `>=4,<5` | Ekspor PDF | Tercantum; belum terpasang di venv |
| `pydantic` | Tidak dipin langsung | Model respons FastAPI; dependency FastAPI | Transitive, bukan baris langsung di manifest |
| `jupyterlab`/`notebook` | Belum diketahui | Menjalankan `.ipynb` | Tidak tercantum; opsional untuk app |
| `matplotlib` | Belum diketahui | Plot evaluasi notebook | Tidak tercantum; opsional untuk notebook |
| `openpyxl` | Belum diketahui | Baca/tulis Excel pada notebook | Tidak tercantum; opsional untuk notebook |

Modul standard library seperti `pickle`, `os`, `re`, `io`, `typing`, dan `pathlib` (jika dipakai notebook) tidak perlu diinstal terpisah.

**Potensi konflik/reproducibility:** versi dependency Python berupa rentang lebar, bukan lockfile. Versi aktual yang dipilih pip belum diketahui. File `.pkl` dapat bergantung pada versi saat training (khususnya scikit-learn/XGBoost); versi training tidak dinyatakan di metadata project yang diperiksa, sehingga kompatibilitas pickle tidak dapat dijamin tanpa verifikasi environment asal. Jangan memuat pickle dari sumber yang tidak dipercaya.

Dependency frontend tercatat di `package.json` dan dikunci di `pnpm-lock.yaml`: React/React DOM 19.3.1, React Router 7.18.7, Recharts 3.11.3, Vite 7.3.8, TypeScript 5.9.x (range manifest `^5.9.0`), Tailwind CSS 4.x, `@tailwindcss/vite` 4.x, dan Lucide React 0.577.0. Versi lain yang diminta manifest tercantum di `package.json`; gunakan lockfile agar hasil instalasi konsisten.

## 7. Dataset dan model

Semua file utama berikut sudah ada; tidak perlu mengunduh dataset/model eksternal untuk menjalankan alur yang tersedia:

- **API Market:** `MarketApi/data/dataset.csv` (~5.36 MiB, sekitar 65.543 baris data) memiliki kolom `month`, `product_category`, dan `revenue` yang dipakai kode API. Ini adalah file yang dibaca API.
- **Dataset di root:** `data/dataset.csv` (~4.10 MiB) ada, tetapi kode API tidak membacanya.
- **Dataset mentah:** `data/raw/dataset.csv` (~22.90 MiB; review/product/sentiment) merupakan input notebook preprocessing.
- **Model prediksi halaman Streamlit:** `models/xgb_growth_best.pkl` (~0.50 MiB), dibaca langsung oleh halaman Forecast dan Analisis.
- **Data interpretasi:** `data/split/train_data.csv` dibaca halaman Analisis Forecast untuk sampel SHAP/LIME.
- **Artefak preprocessing:** `models/preproces.pkl`, `models/preprocessor.pkl`, `models/scaler.pkl` tersedia; pipeline alternatif mengharapkan preprocessor dan model, tetapi halaman utama tidak menggunakannya secara langsung.
- **Split data lain:** `data/split/X_train.pkl`, `X_test.pkl`, `y_train.pkl`, `y_test.pkl`, `train_data.csv`, `test_data.csv`.
- **Excel dan hasil preprocessing:** `assets/data_penjualan.xlsx`, file Excel/CSV di `notebook/`, dan `data/preprocessing [1]/` digunakan/ditujukan untuk eksperimen notebook, bukan persyaratan aplikasi runtime utama.
- **Cache:** `cache/prediction_cache.pkl` dipakai untuk state forecast/analisis; `cache/forecast_session.pkl` tampak 0 byte dan tidak ditemukan sebagai input kode utama. Cache bukan pengganti model/data.

Preprocessing atau training ulang tidak diperlukan untuk memulai aplikasi. Bila melakukan training ulang, periksa path hard-coded pada beberapa notebook split; sebagian masih mengarah ke direktori Windows lama yang tidak ada pada mesin ini. Model pickle harus berasal dari repository/sumber yang dipercaya.

## 8. Konfigurasi environment

- Tidak ditemukan file `.env` atau kebutuhan API key/database credential.
- Aplikasi Streamlit mengakses `http://127.0.0.1:8000/market/trends`; port default Streamlit adalah `8501`.
- Frontend menggunakan Vite (default `5173`) dan proxy ke API `127.0.0.1:8000`.
- `FIGMA_PUBLIC_URL` dan `PORT` digunakan oleh skrip preview `.figma/make/serve.py`/konfigurasi Vite khusus preview, bukan dibutuhkan untuk menjalankan dua layanan lokal secara manual. Jangan menetapkan `PORT=8000` untuk skrip preview karena dipakai API.
- Pastikan current working directory benar: root repo untuk Streamlit, folder `MarketApi` untuk FastAPI agar path dataset relatif cocok.

## 9. Hasil pemeriksaan komputer

| Komponen | Hasil |
|---|---|
| Windows | Windows 11 Pro, 64-bit, build 26300 |
| Python global | 3.10.6, `C:\laragon\bin\python\python-3.10\python.exe` |
| Python Launcher | `py` tidak ditemukan pada PATH saat audit |
| pip global | 22.2.2 |
| Python venv project | `D:\2026\Porto\insightlystics\venv\Scripts\python.exe`, Python 3.10.6; pip 26.3.1; hanya `pip` dan `setuptools` terpasang |
| Dependency venv | `pip check` bersih karena belum ada dependency aplikasi |
| CPU | Intel Core i5-10500T, 6 core / 12 thread |
| RAM | 7.34 GiB terdeteksi; sekitar 0.77 GiB bebas saat pengukuran |
| GPU | Intel UHD Graphics 630; tidak ada NVIDIA GPU yang terdeteksi |
| CUDA | `nvidia-smi` dan `nvcc` tidak ditemukan |
| D: | 738.83 GiB bebas dari 911.85 GiB |
| VS Code | 1.150.0 terpasang |
| Git | 2.48.1 terpasang |
| Node/pnpm (opsional frontend) | Node 26.14.0, npm 11.21.3, pnpm 12.8.1 |

Nilai memori bebas adalah snapshot saat audit dan dapat berubah. Informasi VRAM khusus tidak dapat dipastikan dari laporan Windows untuk integrated GPU; CUDA/GPU bukan kebutuhan project.

## 10. Perbandingan dengan kebutuhan

1. **Minimum:** CPU memenuhi. RAM terpasang lebih tinggi dari perkiraan minimum 4 GB. Ruang disk lebih dari cukup. Secara kapasitas mesin memenuhi minimum perkiraan, tetapi RAM bebas hanya sekitar 0.77 GiB saat diukur sehingga aplikasi analisis dapat kehabisan memori atau berjalan lambat.
2. **Recommended:** CPU memenuhi; RAM 7.34 GiB sedikit di bawah rekomendasi 8 GiB. Tidak ada GPU NVIDIA/CUDA, tetapi hal ini bukan kekurangan untuk project CPU-only. Penyimpanan memenuhi.
3. **Konfigurasi tambahan:** pasang/siapkan Python 3.12 untuk konsisten dengan `.mise.toml` (atau gunakan Python 3.10 yang ada dengan catatan versi berbeda), lalu install dependency ke venv yang dipilih. Extension VS Code Python/Pylance disarankan. Node/pnpm sudah tersedia bila akan menjalankan React.
4. **Batasan:** venv saat ini kosong; analisis SHAP/LIME lebih berat dibanding API/beranda; frontend React belum mengintegrasikan forecast Python. Tidak ada keharusan untuk memasang CUDA.

## 11. Panduan instalasi (PowerShell di VS Code)

Panduan ini tidak menjalankan instalasi sekarang. Ada venv `venv` yang dapat dipakai. Untuk kesesuaian dengan `.mise.toml`, prefer Python 3.12; sebelum membuat venv baru pastikan `python --version` menunjukkan 3.12. Saat ini `python` mengarah ke 3.10.6 dan `py` belum tersedia. Alternatif langsung adalah memakai venv project yang sudah ada (Python 3.10.6), karena constraint dependency tidak menyatakan versi training yang lebih spesifik; kompatibilitas artefak pickle tetap belum terverifikasi.

### A. Siapkan venv dan dependency Python

Di terminal PowerShell:

```powershell
Set-Location 'D:\2026\Porto\insightlystics'
python --version
```

Jika sudah memasang Python 3.12 dan `python --version` menunjukkan versi tersebut, buat venv baru:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Jika memakai venv yang sudah ada (Python 3.10.6):

```powershell
Set-Location 'D:\2026\Porto\insightlystics'
.\venv\Scripts\Activate.ps1
```

Jika PowerShell menolak aktivasi script, izinkan hanya untuk proses terminal ini:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

Lanjutkan saat prompt menunjukkan venv aktif:

```powershell
python -m pip install --upgrade pip
python -m pip install -r .figma\make\requirements.txt
python -m pip check
```

Notebook tidak dibutuhkan untuk aplikasi. Jika memang ingin menjalankan notebook preprocessing/evaluasi, install tambahan yang tidak tercantum di manifest runtime:

```powershell
python -m pip install jupyterlab matplotlib openpyxl
```

### B. Persiapan data/model

Verifikasi file yang diperlukan sudah ada; jangan mengganti file dataset API dengan dataset lain:

```powershell
Test-Path .\MarketApi\data\dataset.csv
Test-Path .\models\xgb_growth_best.pkl
Test-Path .\data\split\train_data.csv
Test-Path .\icon_eksport.png
```

Dataset dan model tersebut tersedia dalam project yang diaudit. Tidak ada tahap download, migrasi database, atau training wajib.

### C. Jalankan API dan Streamlit

**Terminal 1 — FastAPI** (biarkan tetap berjalan):

```powershell
Set-Location 'D:\2026\Porto\insightlystics\MarketApi'
..\venv\Scripts\Activate.ps1
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Jika menggunakan venv Python 3.12 baru di `.venv`, ganti baris aktivasi menjadi `..\.venv\Scripts\Activate.ps1`.

**Terminal 2 — Streamlit**:

```powershell
Set-Location 'D:\2026\Porto\insightlystics'
.\venv\Scripts\Activate.ps1
python -m streamlit run InsightLystics.py
```

Untuk `.venv`, ganti path aktivasi seperti di atas. Buka URL yang ditampilkan Streamlit, biasanya `http://localhost:8501`.

Uji API dari terminal ketiga:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/
Invoke-RestMethod http://127.0.0.1:8000/market/trends
```

Halaman Market seharusnya menampilkan data tren. Uji Forecast dengan input harga, unit terjual, dan produk aktif di atas nol; uji Analisis Forecast setelah prediksi; lalu Recommendations/PDF setelah analisis.

### D. Frontend React (opsional)

API tetap harus berjalan. Dari root project:

```powershell
Set-Location 'D:\2026\Porto\insightlystics'
pnpm install --frozen-lockfile
pnpm dev
```

Buka URL Vite yang ditampilkan (biasanya `http://localhost:5173`). Untuk pemeriksaan build/type:

```powershell
pnpm verify
```

Halaman market dapat memanggil API melalui proxy. Jangan menganggap Forecast/Analisis/Rekomendasi React aktif: interface `ForecastIntegration` belum diberi implementasi backend.

## 12. Panduan menjalankan program

Untuk alur utama lokal, jalankan FastAPI dan Streamlit dalam dua terminal berbeda. Urutannya: aktifkan venv di masing-masing terminal, mulai API dari folder `MarketApi`, pastikan API merespons pada port 8000, kemudian jalankan Streamlit dari root. Tidak ada perintah migrasi database karena database tidak ditemukan.

## 13. Potensi error dan solusi

| Gejala | Penyebab yang ditemukan/mungkin | Solusi |
|---|---|---|
| `ModuleNotFoundError` untuk Streamlit/FastAPI/SHAP | Venv project kosong; dependency belum dipasang | Aktifkan venv yang benar, lalu instal `.figma\make\requirements.txt`. Pastikan `python -m pip --version` menunjuk ke venv. |
| `python -m uvicorn` gagal / API tidak merespons | Terminal tidak memakai venv atau port 8000 dipakai | Aktifkan venv; periksa proses/port 8000 dan hentikan proses yang memang milik Anda atau pilih port yang konsisten dengan URL konfigurasi. |
| API error file `data/dataset.csv` tidak ditemukan | API dijalankan dari root, padahal path relatif terhadap working directory | Jalankan Uvicorn setelah `Set-Location ...\MarketApi`. |
| Beranda/Market menampilkan data tidak tersedia atau connection refused | API belum berjalan, URL/port salah, atau API gagal startup | Jalankan API dahulu; uji `/` dan `/market/trends` dengan `Invoke-RestMethod`. |
| `FileNotFoundError` model | Current directory salah atau artefak model hilang | Jalankan Streamlit dari root repo dan pastikan `models\xgb_growth_best.pkl` ada. |
| Error di Analisis Forecast membaca train data | `data/split/train_data.csv` tidak ada/working directory salah | Pastikan file tersedia dan Streamlit dijalankan dari root repo. |
| `ImportError`, warning versi, atau unpickle error | Rentang paket tidak dipin dan versi training model tidak diketahui | Gunakan Python 3.12 sesuai `.mise.toml`; jangan sembarang memperbarui paket setelah setup yang bekerja. Versi dependency model asal belum tersedia, sehingga error pickle mungkin memerlukan environment training yang cocok. |
| Memori penuh/lambat saat SHAP/LIME | RAM bebas aktual rendah; halaman analisis mengambil sampel training dan menjalankan explainer | Tutup aplikasi berat, mulai dari API/beranda/forecast, lalu buka analisis; upgrade RAM ke 8 GB+ bila masalah berulang. GPU tidak menyelesaikan kebutuhan CPU-only ini. |
| Error membuka gambar atau membuat PDF | Working directory salah atau `icon_eksport.png` tidak ditemukan | Jalankan dari root repo; verifikasi aset ada. |
| Port 8501/5173 sudah digunakan | Aplikasi lain memakai port default | Tutup proses aplikasi milik Anda atau atur port alternatif pada perintah service terkait. Port API Streamlit harus cocok dengan URL `127.0.0.1:8000` yang ditulis di kode. |
| PowerShell menolak `Activate.ps1` | Execution policy sesi | Gunakan `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` pada terminal tersebut saja. |
| React forecast selalu belum terhubung | Integrasi backend belum dibuat; API saat ini hanya menyediakan tren | Gunakan alur Streamlit untuk forecasting. React dapat diuji untuk market/UI, tetapi kontrak forecasting belum tersedia. |
| Notebook gagal menemukan file | Beberapa notebook berisi path absolut dari mesin lama | Perbaiki path hanya bila memang menjalankan notebook; hal ini tidak menghalangi aplikasi runtime yang memakai artefak tersedia. |

## 14. Kesimpulan kesiapan project

Project memiliki komponen runtime, dataset API, model prediksi, data interpretasi, dan instruksi dependency yang cukup untuk dicoba secara lokal pada Windows. Komputer memenuhi kebutuhan CPU/disk dan tidak membutuhkan GPU. Namun **belum siap dijalankan langsung** karena venv yang ada belum berisi dependency aplikasi. Gunakan Python 3.12 sesuai `.mise.toml` bila memungkinkan, atau venv Python 3.10.6 yang tersedia dengan catatan versi tersebut tidak sama dengan konfigurasi project. Kinerja halaman SHAP/LIME mungkin terbatas karena RAM bebas saat audit kurang dari 1 GiB. Jalankan API dari folder `MarketApi` dan Streamlit dari root. Frontend React adalah jalur terpisah dan forecasting-nya belum terhubung ke backend.

