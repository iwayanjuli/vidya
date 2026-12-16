# VIDYA — Virtual Hindu Learning Platform

> **"Empowering Tri Hita Karana Through Intelligent Education."**

VIDYA adalah ekosistem pembelajaran digital cerdas untuk pendidikan Agama Hindu dan falsafah **Tri Hita Karana** (*Parahyangan, Pawongan, dan Palemahan*) yang ditenagai oleh arsitektur **12-Stage Advanced Retrieval-Augmented Generation (Advanced RAG)**.

---

## 1. Fitur & Modul Ekosistem

1. **Dashboard Pembelajaran**: Sambutan terpersonalisasi, 3 indikator visual kemajuan pilar (*Parahyangan, Pawongan, Palemahan*), *Refleksi Dharma Harian* bersumber sloka terverifikasi, rekomendasi materi adaptif, materi terakhir diakses, dan percakapan AI Tutor terbaru.
2. **VIDYA AI Tutor (12-Stage Advanced RAG)**: Antarmuka percakapan kontekstual dengan memori percakapan, resolusi pertanyaan lanjutan, klasifikasi topik & pilar otomatis, streaming SSE, adaptasi 3 tingkat pengetahuan (*Beginner / Intermediate / Advanced*), format jawaban edukatif 6 bagian, sitasi halaman `[S1..Sn]`, telemetri pipeline RAG, salin jawaban, serta regenerasi respons.
3. **Tri Hita Karana Learning Center**: Kurikulum interaktif terbagi atas *Parahyangan*, *Pawongan*, dan *Palemahan* lengkap dengan referensi filosofis, contoh nyata, aktivitas belajar interaktif, simpanan materi (*bookmark*), dan tautan diskusi AI Tutor.
4. **Case-Based Learning**: Studi kasus dilema keagamaan, sosial-multikultural, dan krisis lingkungan dengan alur analisis situasi, identifikasi pilar, dan umpan balik filosofis berbasis RAG.
5. **Knowledge Assessment**: Evaluasi interaktif (*Pre-Test, Latihan, Post-Test*) dengan tipe soal Pilihan Ganda, Benar/Salah, dan Berbasis Skenario, progresi kesulitan adaptif (*Easy → Medium → Hard*), serta penjelasan instan bersumber pustaka.
6. **Hindu Knowledge Library**: Repositori digital 9 kategori pustaka Hindu (*Hindu scriptures, Bhagavad Gita, Upanishads, Hindu philosophy, Tri Hita Karana literature, Balinese cultural knowledge, Traditional wisdom and Lontar, Religious and customary guidelines, Academic journals and research*) lengkap dengan pratinjau halaman, metadata asal-usul (*provenance*), dan status verifikasi pakar.
7. **Dharma Action**: Jurnal aksi nyata dan refleksi diri (*Svadhyaya*) pada kegiatan spiritual, pelayanan sosial, dan konservasi lingkungan—tanpa menyamakan catatan kegiatan dengan ukuran kesalehan/nilai spiritual seseorang.
8. **Administrator Dashboard & RAG Evaluation Framework**: Unggah dokumen (`PDF`, `DOCX`, `TXT`), pipeline ingesti 10 tahap ke Qdrant (`BAAI/bge-m3`) & Sparse `BM25` (`bm25s` + `PySastrawi`), verifikasi pakar & tata kelola *desa-kala-patra*, penguji *Hybrid Retrieval* langsung, konfigurasi parameter RAG, pemantauan topik percakapan terkontrol privasi, serta dashboard evaluasi teknis **RAGAS** & dampak edukasi.

---

## 2. Arsitektur Teknologi

- **Frontend**: Nuxt 3, Vue 3, TypeScript, Tailwind CSS, Lucide Icons (`lucide-vue-next`), Marked.
- **Backend**: Python 3.12+, FastAPI, SQLAlchemy 2.0, Pydantic v2, PyJWT, Bcrypt, SSE Streaming.
- **AI & Advanced RAG**:
  - **Dense Retrieval**: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (384-dim, ringan & mendukung Bahasa Indonesia) + **Qdrant** Vector Database (mendukung mode *embedded persistent disk* maupun Qdrant Cloud).
  - **Sparse Retrieval**: `bm25s` + stemmer Bahasa Indonesia `PySastrawi` dengan preservasi terminologi Sanskerta.
  - **Fusion & Reranking**: *Reciprocal Rank Fusion (RRF)* + Cross-Encoder Reranker ringan (`cross-encoder/ms-marco-MiniLM-L-6-v2`).
  - **LLM Abstraction**: Mendukung OpenAI / OpenAI-compatible (Gemini, OpenRouter, vLLM), Groq, Anthropic, Ollama lokal, serta *Extractive Grounded Synthesis* bebas halusinasi ketika API key eksternal belum dikonfigurasi.
- **Database**: PostgreSQL 16 (produksi/Docker) atau SQLite WAL persisten (`backend/data/vidya.db`) untuk eksekusi lokal langsung tanpa daemon tambahan.

---

## 3. Instalasi & Menjalankan Secara Lokal

### A. Persiapan Konfigurasi Lingkungan

Salin `.env.example` menjadi `.env` di direktori utama proyek (opsional tambahkan `OPENAI_API_KEY` / `GROQ_API_KEY` / `ANTHROPIC_API_KEY` / `OLLAMA_BASE_URL`):

```powershell
Copy-Item .env.example .env
```

### B. Menjalankan Backend (FastAPI + Hybrid RAG)

```powershell
cd backend
pip install -r requirements.txt
python migrations/migrate.py
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

- Saat pertama kali dijalankan, `seeder.py` secara otomatis membuat akun evaluasi dan mengindeks 9 dokumen korpus otoritatif Hindu & Tri Hita Karana ke dalam Qdrant (`BAAI/bge-m3`) dan `BM25`.
- Swagger OpenAPI tersedia di: http://localhost:8000/docs

### C. Menjalankan Frontend (Nuxt 3)

```powershell
cd frontend
pnpm install
pnpm run dev
```

- Antarmuka web tersedia di: http://localhost:3000

### D. Akun Evaluasi Bawaan

| Peran | Email | Kata Sandi | Hak Akses |
| :--- | :--- | :--- | :--- |
| **Pembelajar** | `siswa@vidya.edu` | `VidyaSiswa2026!` | Seluruh modul belajar, AI Tutor, Kasus, Asesmen, Pustaka, Dharma Action |
| **Pakar Peninjau** | `pakar@vidya.edu` | `VidyaPakar2026!` | Verifikasi dokumen keagamaan, unggah pustaka, uji RAG & evaluasi |
| **Administrator** | `admin@vidya.edu` | `VidyaAdmin2026!` | Akses penuh sistem, konfigurasi RAG, manajemen pengguna & indeks |

---

## 4. Deployment Menggunakan Docker Compose (PostgreSQL + Redis + Qdrant)

```bash
docker compose up --build -d
```

Layanan yang dijalankan:
- `vidya_frontend`: Port `3000`
- `vidya_backend`: Port `8000`
- `vidya_postgres`: Port `5432`
- `vidya_qdrant`: Port `6333`
- `vidya_redis`: Port `6379`

---

## 5. Tata Kelola Pengetahuan Keagamaan

VIDYA dirancang dengan prinsip tata kelola pengetahuan keagamaan yang ketat:
- Menyimpan metadata asal-usul (*provenance*) dan membedakan **Pustaka Suci Primer** (*Veda, Upanishad, Bhagavad Gita, Sarasamuccaya*), **Kajian Akademik**, **Naskah Lontar Tradisional**, serta **Pedoman/Kearifan Adat Lokal** (*Desa-Kala-Patra* seperti Subak dan Tumpek Wariga di Bali).
- Mencegah fabrikasi sloka atau nomor ayat melalui *Post-Generation Claim & Verse Validation*.
- Melakukan *abstention* transparan apabila basis pengetahuan terverifikasi tidak memuat bukti pendukung yang memadai.
- VIDYA adalah platform pendukung edukasi, bukan pengganti guru agama, sulinggih/rohaniawan, atau lembaga keagamaan berwenang.
