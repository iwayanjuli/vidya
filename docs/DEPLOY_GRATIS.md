# Panduan Lengkap Deploy Gratis VIDYA (100% Free Tier — Gradio SDK Tanpa Docker)

Panduan ini memandu deployment **VIDYA — Virtual Hindu Learning Platform** ke cloud secara **100% gratis tanpa kartu kredit** menggunakan **Hugging Face Spaces (Gradio SDK Gratis)** dengan model ringan **`paraphrase-multilingual-MiniLM-L12-v2` + `ms-marco-MiniLM-L-6-v2`** (~560 MB total, 6–8x lebih cepat & hemat RAM!), sehingga seluruh fitur **Nuxt 3 Frontend di Vercel** berjalan cepat dan penuh!

---

## Ringkasan Arsitektur Cloud 100% Gratis

1. **Database Utama (PostgreSQL)**: **Neon.tech** atau **Supabase** *(Free Tier — menyimpan user, dokumen, asesmen & riwayat chat secara permanen)*.
2. **Vector Database**: **Qdrant Cloud** *(Free Forever Cluster 1 GB — menyimpan vektor `BAAI/bge-m3` secara permanen)*.
3. **LLM Generator API**: **Groq** (`llama-3.3-70b-versatile`) atau **Google AI Studio** (`gemini-2.5-flash`) *(Free API Key)*.
4. **Backend FastAPI + Model AI RAG**: **Hugging Face Spaces — SDK: Gradio** *(Free CPU Basic: 16 GB RAM, 2 vCPU — **TANPA Docker**, langsung gratis!)*.
5. **Frontend Nuxt 3**: **Vercel** *(Free Hobby Plan — CDN global + HTTPS otomatis)*.

---

## Tahap 1 — Buat PostgreSQL Gratis (Neon.tech / Supabase)

1. Buka **https://neon.tech** (atau **https://supabase.com**) dan buat akun gratis.
2. Buat project baru bernama `vidya-db`.
3. Salin **Connection String (URI)** PostgreSQL Anda, contohnya:
   ```text
   postgresql://neondb_owner:password@ep-xxx.ap-southeast-1.aws.neon.tech/neondb?sslmode=require
   ```
   *(Backend VIDYA di `app/core/config.py` otomatis mengonversi `postgres://` atau `postgresql://` menjadi `postgresql+psycopg2://` untuk SQLAlchemy).*

---

## Tahap 2 — Buat Vector Cluster Gratis (Qdrant Cloud)

1. Buka **https://cloud.qdrant.io** dan daftar akun gratis.
2. Pilih **Clusters → Create Cluster → Free Tier (1 GB, Free Forever)**.
3. Setelah cluster aktif, buka **API Keys → Create API Key**.
4. Simpan dua nilai berikut:
   - `QDRANT_URL`: `https://xxxx-xxxx.aws.cloud.qdrant.io:6333`
   - `QDRANT_API_KEY`: `eyJhbGciOi...`

---

## Tahap 3 — Ambil API Key LLM Gratis (Pilih Salah Satu)

### Opsi A: Groq (Sangat Cepat — Direkomendasikan)
1. Buka **https://console.groq.com/keys** dan buat API Key gratis (`gsk_...`).
2. Gunakan variabel:
   - `LLM_PROVIDER` = `groq`
   - `GROQ_API_KEY` = `gsk_...`
   - `GROQ_MODEL` = `llama-3.3-70b-versatile`

### Opsi B: Google Gemini (Google AI Studio)
1. Buka **https://aistudio.google.com/apikey** dan buat API Key gratis (`AIzaSy...`).
2. Gunakan variabel:
   - `LLM_PROVIDER` = `openai`
   - `OPENAI_API_KEY` = `AIzaSy...`
   - `OPENAI_BASE_URL` = `https://generativelanguage.googleapis.com/v1beta/openai/`
   - `OPENAI_MODEL` = `gemini-2.5-flash`

---

## Tahap 4 — Deploy Backend ke Hugging Face Spaces (SDK: Gradio — GRATIS!)

1. Buka **https://huggingface.co/new-space**.
2. Isi pengaturan Space:
   - **Space name**: `vidya-backend`
   - **Select the Space SDK**: Pilih **Gradio** *(100% Gratis, tanpa Docker!)*.
   - **Space hardware**: **CPU basic · 2 vCPU · 16 GB · FREE**.
   - **Visibility**: **Public** *(wajib Public agar Frontend Vercel dapat memanggil `/api/v1`)*.
3. Upload isi folder **`backend/`** ke repository Hugging Face Space tersebut (tanpa folder `data/`, `uploads/`, atau `Dockerfile`):
   - File & folder dari dalam `backend/` yang wajib ada di root Space:
     - `README.md` *(salin dari isi `backend/HF_SPACE_README.md` agar header `sdk: gradio` dan `app_file: app.py` aktif)*
     - `app.py` *(entrypoint gabungan FastAPI + Gradio)*
     - `requirements.txt`
     - folder `app/` *(seluruh kode FastAPI & Advanced RAG)*
     - folder `migrations/` *(skrip migrasi database)*
   - **Cara cepat via Git dari folder `backend/`**:
     ```powershell
     cd backend
     Copy-Item HF_SPACE_README.md README.md -Force
     git init
     git remote add space https://huggingface.co/spaces/<USERNAME_HF_ANDA>/vidya-backend
     git add README.md app.py requirements.txt app migrations
     git commit -m "Deploy VIDYA FastAPI + Gradio SDK Backend"
     git push -u space main --force
     ```
4. Buka halaman Space Anda → klik tab **Settings → Variables and secrets**, lalu tambahkan **Secrets** berikut:

| Nama Secret / Variable | Contoh Nilai |
| :--- | :--- |
| `SECRET_KEY` | *(buat kalimat rahasia acak minimal 32 karakter)* |
| `DATABASE_URL` | *(URI PostgreSQL dari Tahap 1)* |
| `QDRANT_URL` | *(URL Qdrant Cloud dari Tahap 2)* |
| `QDRANT_API_KEY` | *(API Key Qdrant Cloud dari Tahap 2)* |
| `LLM_PROVIDER` | `groq` *(atau `openai` jika memakai Gemini)* |
| `GROQ_API_KEY` | `gsk_...` *(jika memakai Groq)* |
| `HF_LOCAL_FILES_ONLY` | `false` |

5. Tunggu status Space menjadi **Running** (~3–5 menit untuk instalasi paket & unduh model `BAAI/bge-m3` pertama kali):
   - Halaman utama Space Anda akan langsung menampilkan **Dasbor Status & Penguji Cepat Advanced RAG Gradio**!
   - URL publik API Anda untuk Frontend Vercel adalah:
     - **Domain langsung `.hf.space`**: `https://<username-hf>-vidya-backend.hf.space` *(catatan: jika username mengandung tanda hubung/huruf besar, klik menu **⋮ → Embed this Space** di kanan atas Space untuk menyalin **Direct URL** `https://xxxx.hf.space` yang paling akurat!)*.
   - Anda bisa memastikan API FastAPI aktif dengan membuka:
     - `https://<direct-url-space-anda>.hf.space/health`
     - `https://<direct-url-space-anda>.hf.space/docs`

---

## Tahap 5 — Deploy Frontend Nuxt 3 ke Vercel (Gratis)

1. Push seluruh proyek utama Anda ke repository **GitHub** (file `.gitignore` sudah memastikan `backend/data` dan `node_modules` tidak ikut ter-upload).
2. Buka **https://vercel.com/new** dan login dengan GitHub.
3. Pilih repository proyek VIDYA Anda, lalu atur:
   - **Root Directory**: Klik **Edit** → pilih **`frontend`**.
   - **Framework Preset**: Otomatis **Nuxt.js** (membaca `frontend/vercel.json`).
4. Pada bagian **Environment Variables**, tambahkan **1 variabel**:
   - **Name**: `NUXT_PUBLIC_API_BASE`
   - **Value**: `https://<direct-url-space-anda>.hf.space/api/v1`
5. Klik **Deploy**!
6. Buka URL `https://<project-anda>.vercel.app` — seluruh 8 modul pembelajaran + Admin Panel VIDYA siap digunakan secara penuh dan gratis!

---

## Tips Penting Pasca-Deploy
- **Ambil Direct URL Space dengan Tepat**: Di halaman Hugging Face Space, klik ikon titik tiga (**⋮**) di kanan atas → pilih **Embed this Space** → salin **Direct URL** (`https://...-vidya-backend.hf.space`), lalu tambahkan `/api/v1` di belakangnya untuk `NUXT_PUBLIC_API_BASE` di Vercel.
- **Ubah Password Default**: Setelah berhasil login ke Panel Admin (`admin@vidya.edu` / `VidyaAdmin2026!`), segera perbarui kata sandi melalui menu **Settings**.
