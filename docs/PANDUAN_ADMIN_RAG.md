# Panduan Lengkap Administrator VIDYA: Manajemen Konten & Knowledge Base Advanced RAG

> **VIDYA — Virtual Hindu Learning Platform**  
> *"Empowering Tri Hita Karana Through Intelligent Education."*

Panduan ini disusun khusus bagi **Administrator (`admin`)** dan **Pakar Peninjau (`expert_reviewer`)** untuk mengelola seluruh konten edukasi, pengguna, tata kelola pengetahuan keagamaan (*Religious Knowledge Governance*), konfigurasi **12-Stage Advanced RAG**, serta evaluasi kualitas sistem.

---

## 1. Akses & Peran Otorisasi (RBAC)

Login melalui halaman `/login` menggunakan akun berwenang:

| Peran | Akun Bawaan | Hak Akses Utama |
| :--- | :--- | :--- |
| **Administrator (`admin`)** | `admin@vidya.edu` | Akses penuh: Unggah/Re-index/Hapus Knowledge Base, verifikasi dokumen, ubah konfigurasi RAG, tambah materi kurikulum, monitoring percakapan anonim, manajemen peran pengguna, & jalankan evaluasi RAGAS. |
| **Pakar Peninjau (`expert_reviewer`)** | `pakar@vidya.edu` | Validasi akademik/keagamaan: Unggah pustaka baru, ubah status verifikasi sumber (`Verified` / `Expert Reviewed` / `Flagged`), uji retrieval RAG, tambah topik belajar, & jalankan evaluasi RAGAS. |
| **Pendidik (`educator`)** | *(diatur Admin)* | Penambahan materi kurikulum & pemantauan evaluasi. |
| **Pembelajar (`learner`)** | `siswa@vidya.edu` | Akses 7 modul pembelajaran utama tanpa akses ke `/admin`. |

> **Tindakan Keamanan Pertama**: Segera buka menu **Settings** di sidebar kiri bawah dan ubah kata sandi bawaan setelah sistem berhasil di-*deploy*.

Setelah login sebagai `admin` atau `expert_reviewer`, pada sidebar kiri bagian **Tata Kelola & Admin** terdapat dua menu khusus:
1. **Administrator Dashboard** (`/admin`)
2. **RAG & Edu Evaluation** (`/admin/evaluation`)

---

## 2. Membaca Panel Telemetri Sistem (Bagian Atas `/admin`)

Di bagian paling atas **Administrator Dashboard**, Anda dapat memantau kesehatan sistem secara *real-time*:
- **Dokumen Terindeks**: Rasio dokumen yang sudah berhasil masuk ke indeks RAG dibanding total dokumen (misal `9/9`).
- **Vektor Qdrant (384-dim)**: Total potongan teks semantik (*chunks*) yang tersimpan sebagai vektor *dense* di **Qdrant Cloud**.
- **Segmen Sparse BM25**: Total potongan teks yang terindeks pada mesin pencari kata kunci `BM25` (`bm25s` + stemmer Bahasa Indonesia `PySastrawi` + pelestarian istilah Sanskerta).
- **Dokumen Terverifikasi**: Jumlah sumber pustaka yang sudah menyandang status `verified` atau `expert_reviewed`.
- **Memori & Mode LLM**: Persentase pemakaian RAM server serta provider LLM aktif (`groq`, `openai`, `anthropic`, `ollama`, atau `extractive`).

---

## 3. Manajemen Knowledge Base RAG (Tab: *Basis Pengetahuan & Ingesti*)

Ini adalah pusat kendali utama kecerdasan **VIDYA AI Tutor**, **Case-Based Learning**, dan **Hindu Knowledge Library**. Setiap jawaban AI Tutor bersumber **100% dari dokumen yang Anda kelola di sini**.

### A. Mengunggah Dokumen Baru (`PDF`, `DOCX`, `TXT`)

1. Buka `/admin` → pastikan berada di tab **Basis Pengetahuan & Ingesti**.
2. Isi formulir **Unggah & Indeks Dokumen Pengetahuan Baru**:
   - **Berkas Dokumen**: Pilih file `.pdf`, `.docx`, atau `.txt` (maksimal **25 MB**).
     - *Tips Kualitas PDF*: Gunakan PDF berbasis teks asli (bukan hasil *scan* gambar murni tanpa OCR) agar ekstraksi halaman akurat.
     - *Tips Penanda Halaman TXT*: Jika mengunggah file `.txt`, Anda bisa menyisipkan baris `[HALAMAN 1]`, `[HALAMAN 2]`, dst. agar sistem mencatat referensi nomor halaman secara presisi.
   - **Judul Pustaka**: Nama resmi kitab, buku, lontar, pedoman, atau artikel jurnal.
   - **Kategori Pustaka** *(9 Kategori Standar)*:
     1. `Hindu scriptures` (Veda, Sarasamuccaya, Dharmasastra)
     2. `Bhagavad Gita`
     3. `Upanishads`
     4. `Hindu philosophy` (Tattwa, Panca Sraddha, Purusartha)
     5. `Tri Hita Karana literature`
     6. `Balinese cultural knowledge` (Subak, Tumpek Wariga, Nyepi)
     7. `Traditional wisdom and Lontar` (Sad Kertih, Lontar Purana)
     8. `Religious and customary guidelines` (Etika Pura, Green Yadnya)
     9. `Academic journals and research`
   - **Pilar Tri Hita Karana**: Pilih `Parahyangan`, `Pawongan`, `Palemahan`, `Umum / Integratif`, atau biarkan **`Klasifikasi Otomatis`** (sistem akan mendeteksi pilar dominan berdasarkan isi teks).
   - **Tipe Tata Kelola Sumber (*Source Provenance*)** — *Sangat Penting!*
     - `Pustaka Suci Primer (Sruti/Smrti)`: Untuk teks kitab suci universal (Veda, Upanishad, Bhagavad Gita, Sarasamuccaya).
     - `Kajian Akademik`: Buku ajar, tafsir filosofis, atau jurnal ilmiah *peer-reviewed*.
     - `Naskah Lontar Tradisional`: Teks warisan lontar Nusantara/Bali.
     - `Pedoman & Adat Kontekstual`: Pedoman tata krama lokal / awig-awig.
   - **Penulis / Penyusun & Tahun Publikasi**: Dicantumkan otomatis pada kartu sitasi AI Tutor (`[S1]`, `[S2]`).
   - **Ringkasan & Catatan Provenance**: Jelaskan edisi terjemahan atau konteks sumber (misal: *"Terjemahan akademik Bahasa Indonesia oleh..."*).
   - **Kotak Centang Kearifan Adat Lokal (*Desa-Kala-Patra*)**:
     - **Centang** apabila dokumen membahas tradisi/adat spesifik daerah (misalnya *Subak* atau *Tumpek Wariga* di Bali). Dengan penanda ini, AI Tutor tidak akan menyamakan adat lokal sebagai kewajiban dogmatis seragam bagi seluruh umat Hindu di luar konteks adat tersebut.
3. Klik **Unggah & Proses ke Basis Pengetahuan**.

### B. Apa yang Terjadi Otomatis Saat Anda Mengunggah Dokumen? (10 Tahap)
1. **Deteksi Duplikat SHA-256**: Menolak otomatis jika file identik pernah diunggah sebelumnya.
2. **Ekstraksi Multi-Format**: Membaca teks halaman demi halaman beserta struktur judul bab.
3. **Pembersihan Teks**: Merapikan spasi rusak dan tanda hubung pemenggalan baris PDF.
4. **Klasifikasi Otomatis**: Memetakan pilar Tri Hita Karana pada level dokumen maupun per segmen (*chunk*).
5. **Semantic Chunking Pelindung Konsep**: Memotong teks sesuai `Chunk Size` tanpa memisahkan pasangan *Sloka/Mantra* dari *Terjemahan* dan *Makna Filosofis*-nya.
6. **Pengayaan Metadata**: Menempelkan nomor halaman, judul bab, tipe sumber, dan status verifikasi ke tiap segmen.
7. **Dense Embedding**: Mengubah tiap segmen menjadi vektor 384-dimensi (`all-MiniLM-L6-v2`).
8. **Qdrant Cloud Indexing**: Menyimpan vektor beserta indeks kata kunci filter ke Qdrant Cloud.
9. **Sparse BM25 Indexing**: Memperbarui indeks kata kunci Bahasa Indonesia + istilah Sanskerta (`bm25s` + `PySastrawi`).
10. **Publikasi Pustaka**: Dokumen langsung tampil di modul **Hindu Knowledge Library** dan siap dikutip oleh **VIDYA AI Tutor**.

### C. Verifikasi Pakar, Re-Index, dan Penghapusan Tersinkronisasi
Pada tabel **Daftar Dokumen & Status Indeks Pengetahuan**:
- **Dropdown Status Verifikasi**:
  - `Pending`: Baru diunggah, menunggu tinjauan.
  - `Verified`: Terverifikasi valid.
  - `Expert Reviewed`: Telah ditinjau pakar pendidikan/filsafat Hindu (standar tertinggi).
  - `Flagged`: Ditandai bermasalah (akan otomatis dikecualikan dari AI Tutor jika opsi *Hanya Gunakan Dokumen Terverifikasi* diaktifkan).
- **Tombol `Re-Index`**: Gunakan tombol ini setelah Anda mengubah parameter `Ukuran Chunk` atau `Overlap Chunk` di konfigurasi RAG, atau untuk menyegarkan vektor dokumen di Qdrant Cloud.
- **Tombol `Hapus`**: Menghapus dokumen secara bersih dan tersinkronisasi dari **4 tempat sekaligus**: koleksi vektor Qdrant Cloud, indeks `BM25`, database PostgreSQL, dan penyimpanan berkas.

---

## 4. Pengujian Retrieval & Penyetelan Parameter RAG (Tab: *Uji Retrieval & Konfigurasi RAG*)

### A. Menguji Kualitas Pencarian Sebelum Digunakan Siswa (*Live Retrieval Tester*)
Gunakan panel kiri **Pengujian Langsung Hybrid Retrieval**:
1. Ketik pertanyaan uji (misal: *"Apa makna Tat Twam Asi dalam Chandogya Upanishad?"*) → klik **Uji Retrieval**.
2. Sistem menampilkan:
   - **Analisis Kueri**: *Intent*, *Pilar*, *Topik*, serta kata kunci hasil **Ekspansi Terminologi Filosofis Hindu**.
   - **Jumlah Kandidat**: Berapa segmen ditemukan oleh *Dense Vector*, *Sparse BM25*, dan hasil penggabungan *Reciprocal Rank Fusion (RRF)*.
   - **Daftar Segmen Teratas**: Lengkap dengan nomor halaman, skor `Rerank` (*Cross-Encoder*), skor `Dense`, skor `RRF`, serta hasil kompresi teks.
3. *Cara Mendiagnosis*: Jika dokumen yang baru Anda unggah belum muncul di peringkat atas untuk pertanyaan yang relevan, periksa apakah istilah kunci ada di dalam dokumen atau kurangi sedikit nilai `Ambang Relevansi`.

### B. Panduan Penyetelan Parameter Konfigurasi Advanced RAG (Panel Kanan)

| Parameter | Nilai Rekomendasi | Fungsi & Dampak Perubahan |
| :--- | :--- | :--- |
| **Top-K Dense** | `8` (rentang `4–15`) | Jumlah kandidat pencocokan makna semantik dari Qdrant Cloud. Naikkan ke `10–12` jika korpus dokumen sudah lebih dari 50 buku. |
| **Top-K Sparse (BM25)** | `8` (rentang `4–15`) | Jumlah kandidat pencocokan istilah eksak Sanskerta/nama sloka dari BM25. |
| **Top-K Reranker** | `5` (rentang `3–7`) | Jumlah kutipan terbaik yang dikirim ke LLM sebagai konteks jawaban `[S1]..[Sn]`. Terlalu kecil membuat konteks kurang lengkap; terlalu besar memperlambat generasi LLM. |
| **Ambang Relevansi** | `0.15 – 0.25` | Batas skor minimum agar dokumen dianggap relevan. Jika dinaikkan terlalu tinggi (misal `> 0.55`), AI Tutor akan lebih sering menolak menjawab (*abstain*). |
| **Ukuran Chunk (Char)** | `650` (`500–900`) | Panjang karakter tiap potongan dokumen. `650` karakter ideal untuk menjaga keutuhan 1 sloka + terjemahan + penjelasan. *(Klik Re-Index dokumen jika diubah)*. |
| **Overlap Chunk** | `110` (`80–150`) | Irisan kalimat antar-potongan agar konteks di perbatasan paragraf tidak terputus. |
| **Provider LLM** | `Auto-Detect` / `Groq` | Memilih mesin pembuat narasi jawaban (`groq`, `openai`/Gemini, `anthropic`, `ollama`, atau `extractive` murni tanpa LLM eksternal). |
| **Temperatur Generasi** | `0.2` (`0.0–0.3`) | **Pertahankan rendah (`0.1–0.25`)** untuk pendidikan keagamaan agar jawaban konsisten, faktual, dan tidak spekulatif. |
| **Hanya Dokumen Terverifikasi** | Aktifkan di Produksi | Jika dicentang, dokumen berstatus `Pending` atau `Flagged` tidak akan pernah dikutip oleh AI Tutor sampai disetujui Pakar/Admin. |

---

## 5. Manajemen Kurikulum & Monitoring Privasi (Tab: *Kurikulum & Monitoring*)

1. **Tambah Topik Pembelajaran Tri Hita Karana**:
   - Pilih pilar (`Parahyangan`, `Pawongan`, atau `Palemahan`) dan tingkat kesulitan (`Beginner`, `Intermediate`, `Advanced`).
   - Isi *Judul*, *Subjudul*, *Pengantar Pembelajaran*, dan *Penjelasan Konsep Lengkap*, lalu klik **Publikasikan Topik Baru**.
   - Materi baru langsung tampil sebagai kartu pembelajaran interaktif di modul **Tri Hita Karana Learning** bagi seluruh siswa.
   - *(Untuk menambahkan butir soal asesmen baru secara terprogram, endpoint `POST /api/v1/admin/content/questions` juga tersedia melalui Swagger UI `/docs`).*

2. **Monitoring Topik Percakapan Terkontrol Privasi**:
   - Hanya menampilkan ringkasan topik, pilar yang ditanyakan, jumlah giliran pesan, dan latensi jawaban (`ms`).
   - Identitas siswa disamarkan dengan *hash* kriptografis (`LRN-XXXXXXXXXX`), dan percakapan dari siswa yang mematikan persetujuan analitik di menu *Settings* dikecualikan secara otomatis.

---

## 6. Manajemen Pengguna & Peran (Tab: *Manajemen Pengguna*)

Khusus peran `admin`:
- Mengubah peran akun terdaftar menjadi:
  - `learner` (Siswa/Mahasiswa)
  - `educator` (Dosen/Guru Agama Hindu)
  - `expert_reviewer` (Dewan Pakar Peninjau Pustaka)
  - `admin` (Administrator Sistem)
- Mengaktifkan atau menonaktifkan akun pengguna (`Aktif` / `Nonaktif`) dengan proteksi anti-*lockout* (Admin tidak dapat menonaktifkan akunnya sendiri secara tidak sengaja).

---

## 7. Evaluasi Kualitas RAG & Dampak Edukasi (Menu: *RAG & Edu Evaluation*)

Buka menu **`RAG & Edu Evaluation`** (`/admin/evaluation`):
1. Klik tombol **Jalankan Evaluasi RAG Baru** setiap kali Anda selesai menambahkan banyak dokumen baru atau mengubah konfigurasi parameter RAG.
2. Sistem akan menguji pipeline 12-tahap secara langsung terhadap *benchmark* Tri Hita Karana dan mencatat **6 Metrik Teknis RAGAS**:
   - **Faithfulness**: Kesetiaan klaim jawaban terhadap teks sumber (anti-halusinasi).
   - **Answer Relevancy**: Relevansi jawaban terhadap pertanyaan pengguna.
   - **Context Precision**: Ketepatan urutan dokumen teratas hasil *Reranker*.
   - **Context Recall**: Kelengkapan konsep kunci yang berhasil diambil.
   - **Retrieval Recall@K**: Keberhasilan menemukan dokumen rujukan yang diharapkan.
   - **Citation Accuracy**: Keabsahan penanda sitasi `[S1..Sn]`.
3. Di bagian bawah halaman yang sama, pantau **Metrik Dampak Edukasi**: rata-rata skor *Pre-Test* vs *Post-Test* (*Learning Gain*), tingkat penguasaan per pilar (*Parahyangan, Pawongan, Palemahan*), akurasi analisis *Case-Based Learning*, serta statistik partisipasi refleksi *Dharma Action*.
