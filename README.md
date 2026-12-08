# TEMU.UI — Platform Lost & Found Terpusat Kampus UI

**TEMU.UI** adalah aplikasi web *Lost & Found* terpusat untuk civitas akademika Universitas Indonesia (mahasiswa, dosen/staf, dan petugas keamanan/satpam kampus). Proyek ini dikembangkan sebagai **Tugas Kelompok Dasar-Dasar Pemrograman 1 (DDP 1)** Semester Gasal 2026/2027, Fakultas Ilmu Komputer Universitas Indonesia.

- **Aplikasi Live (Mode Utama):** https://temu-ui.streamlit.app
- **Mode Demo (20 Laporan Simulasi):** https://temu-ui.streamlit.app/demo
- **Video Demo YouTube:** `[Tambahkan Link Video YouTube di sini]`

---

## Latar Belakang Masalah

Informasi barang hilang dan temuan di area UI selama ini tersebar di berbagai grup chat, akun menfess, atau hanya tertahan di pos satpam fakultas masing-masing. Pola yang terpisah tersebut menimbulkan tiga masalah utama:

1. **Sulit dilacak cepat**, terutama untuk dokumen penting seperti KTM UI yang tertinggal di halte, Bikun, atau perpustakaan sehingga yang kehilangan susah untuk mencari sumber Lost & Found yang sudah sangat tersebar untuk dicari infonya satu persatu.
2. **Rawan klaim palsu**, karena foto barang temuan sering diunggah apa adanya sehingga detail kepemilikan mudah ditiru orang lain dan diklaim sembarangan oleh orang lain.
3. **Risiko kebocoran privasi**, karena nomor HP, identitas, atau NPM lengkap pemilik barang sering ikut terekspos ke publik.

---

## Fitur Utama & Keunikan

### 1. Auto-Blur Image Vault & Blind Verification
- Setiap foto barang temuan (`FOUND`) yang diunggah otomatis disamarkan menggunakan `Pillow` (`GaussianBlur(radius=18)`) sebelum ditampilkan di **Radar Barang**.
- Pengklaim wajib menjawab **pertanyaan rahasia** dari penemu sebelum identitas penemu dibuka.
- Hanya setelah penemu menyetujui klaim, sistem membuka **E-Ticket pengambilan (`TMU-CLM-XXX`)**, foto asli tanpa blur, lokasi **Safe Drop-Off (Pos Satpam)** bila dititipkan, serta kontak penemu lengkap dengan tombol **Hubungi via WhatsApp** (`wa.me`).

### 2. KTM UI Emergency Fast-Track
- Validasi otomatis **NPM 10 digit** mahasiswa UI menggunakan *Regular Expression* dan decode tahun angkatan (`2406xxxxxx` -> `Angkatan 2024`).
- Di halaman publik, 4 digit terakhir NPM disensor otomatis (`240612****`) demi privasi, namun pemilik dapat langsung melacak KTM-nya dalam hitungan detik di menu **Cari KTM & Statistik**.

### 3. Smart Auto-Matcher
- Saat laporan `LOST` atau `FOUND` baru dikirim, sistem otomatis mencocokkannya dengan laporan berlawanan menggunakan kombinasi **kesamaan kategori**, **peta kedekatan zona kampus UI** (`ZONA_BARAT`, `ZONA_TENGAH`, `ZONA_TIMUR`, `ZONA_SAINS_KES`, `ZONA_TRANSIT`, `ZONA_BIKUN`), dan **Jaccard Similarity** kata kunci judul/deskripsi (serta kecocokan `100%` untuk NPM KTM yang persis sama).

### 4. Analitik Segitiga Bermuda UI & Makara Karma
- Menampilkan titik lokasi UI dengan laporan terbanyak (*Segitiga Bermuda UI*), kategori barang terbanyak, dan persentase pengembalian berhasil (*Recovery Rate*).
- Setiap pengembalian barang yang disetujui memberikan **+50 Makara Karma** untuk penemu dan diakumulasikan pada **Leaderboard Individu** serta **Leaderboard Fakultas / Unit** (termasuk unit Satpam & Staf UI).

### 5. Mock SSO UI, Privacy Gate & Kelola Laporan
- Autentikasi lokal bertema `sso.ui.ac.id` dengan hashing password `SHA-256` (`hashlib`) yang mendukung akun Mahasiswa, Satpam/Keamanan UI, maupun Dosen/Staf UI. Halaman ini masih berupa simulasi (*mock*) lokal dan tidak terhubung ke server SSO UI resmi, dibuat untuk menggambarkan konsep `TEMU.UI` sebagai bagian dari ekosistem web kampus Universitas Indonesia.
- **Privacy Gate:** kontak pemilik pada laporan `LOST` disembunyikan dari pengunjung yang belum masuk SSO UI.
- **Kelola Laporan Saya:** pembuat laporan dapat menandai barang hilang sudah ketemu (`RETURNED`) atau menghapus laporannya sendiri.

### 6. Rute `/demo` Terisolasi & Backend Hybrid Supabase
- Menggunakan `st.navigation(..., position="hidden")` untuk memisahkan halaman utama (`/`) dari mode demo (`/demo`) berisi 20 laporan simulasi pada folder terisolasi `data_demo/`.
- Mendukung mode **Hybrid Storage**: otomatis terhubung ke **PostgreSQL & Storage Supabase** lewat REST API standar (`urllib.request`) saat `SUPABASE_URL` dan `SUPABASE_KEY` terpasang di cloud, serta otomatis *fallback* ke JSON lokal (`data/` & `uploads/`) ketika dijalankan offline di komputer lokal.

---

## Tim Pengembang & Pembagian Tugas

| Anggota | NPM | Branch Utama | Tanggung Jawab |
| :--- | :--- | :--- | :--- |
| **Arkana Rangga Arganta** | `2606887512` | `feat/models-storage` | Desain OOP & *inheritance* (`models/`), penyimpanan JSON (`storage/json_storage.py`), data awal (`data/`), dan unit test (`tests/`). |
| **Dyandra Arhamaqila Purnomosunu** | `2606805595` | `feat/engine-twists` | Pemrosesan gambar auto-blur (`engine/image_vault.py`), layanan validasi & sensor KTM (`engine/ktm_service.py`), *Smart Auto-Matcher* (`engine/matcher.py`), dan analitik (`engine/analytics.py`). |
| **Muhammad Raya Anugerah** | `2606888130` | `feat/streamlit-ui` | Interface Streamlit & responsive CSS (`app.py`, `ui/`, `assets/`, `.streamlit/`), Mock SSO & Privacy Gate, rute `/demo` (`data_demo/`), dan integrasi *hybrid* Supabase (`storage/supabase_client.py`). |

---

## Struktur Folder

```text
temu-ui/
├── app.py                      # Entrypoint aplikasi & routing / dan /demo
├── requirements.txt            # Dependency minimal (streamlit, Pillow)
├── README.md
├── .streamlit/
│   └── config.toml             # Konfigurasi tema minimalis Streamlit
├── assets/
│   ├── logo_ui.png             # Logo Makara UI untuk halaman Mock SSO
│   └── style.css               # Custom styling & layout mobile
├── models/
│   ├── constants.py            # Konstanta kategori, lokasi UI, fakultas, status
│   ├── user.py                 # Model User & poin Makara Karma
│   ├── item.py                 # Parent class ItemReport -> LostReport & FoundReport
│   └── claim.py                # Model Claim & status verifikasi
├── storage/
│   ├── json_storage.py         # Adapter baca/tulis JSON lokal & hybrid Supabase
│   ├── supabase_client.py      # Client REST API & Storage Supabase (stdlib Python)
│   └── setup_supabase.sql      # Schema tabel Postgres & bucket Storage opsional
├── engine/
│   ├── image_vault.py          # Konversi RGB & GaussianBlur foto barang temuan
│   ├── ktm_service.py          # Validasi Regex NPM UI, decode angkatan & sensor
│   ├── matcher.py              # Pencocokan LOST <-> FOUND (zona UI + Jaccard)
│   └── analytics.py            # Analitik Segitiga Bermuda UI & leaderboard karma
├── ui/
│   ├── home_page.py            # Halaman beranda & ringkasan metrik
│   ├── feed_page.py            # Radar Barang, filter, klaim, kelola laporan, tombol WA
│   ├── report_page.py          # Form lapor kehilangan/temuan & hasil Smart Matcher
│   ├── claim_page.py           # Verifikasi masuk penemu & E-Ticket pengklaim
│   ├── analytics_page.py       # Pencarian cepat KTM UI & dashboard analitik karma
│   └── sso_page.py             # Halaman login & daftar akun Mock SSO UI
├── data/                       # Penyimpanan JSON lokal mode utama (/)
├── data_demo/                  # Dataset simulasi 20 laporan untuk rute (/demo)
├── uploads/                    # Foto asli & versi auto-blur untuk simulasi lokal
└── tests/
    └── test_models_storage.py  # Unit test pytest untuk model dan storage
```

---

## Local Run

**Prasyarat:** Python 3.11 atau lebih baru.

1. Clone repository dan masuk ke folder proyek:
   ```bash
   git clone https://github.com/raer4y/temu-ui.git
   cd temu-ui
   ```

2. Install dependency:
   ```bash
   pip install -r requirements.txt
   ```

3. Jalankan aplikasi Streamlit:
   ```bash
   streamlit run app.py
   ```
   - Mode Utama (penyimpanan lokal `data/`): `http://localhost:8501`
   - Mode Demo (20 laporan simulasi `data_demo/`): `http://localhost:8501/demo`

4. Jalankan unit test:
   ```bash
   python -m pytest
   ```
   Unit test pada `tests/test_models_storage.py` mencakup 4 skenario pengujian:
   - `test_user_model_and_karma`: menguji penambahan poin Makara Karma, penolakan nilai karma negatif (`ValueError`), serta serialisasi `to_dict()` / `from_dict()`.
   - `test_item_inheritance_and_polymorphism`: menguji *inheritance* `ItemReport` ke `LostReport` & `FoundReport`, validasi perubahan status (`OPEN`, `CLAIM_PENDING`, `RETURNED`), serta rekonstruksi objek via `item_from_dict()`.
   - `test_claim_model_validation`: menguji status awal `PENDING`, validasi method `decide()` (`APPROVED` / `REJECTED`), dan penolakan keputusan yang tidak valid (`ValueError`).
   - `test_json_storage_roundtrip`: menguji proses simpan dan muat ulang (`save_*` / `load_*`) untuk `User`, `ItemReport`, dan `Claim` secara terisolasi menggunakan folder sementara (`tmp_path`).

---

## Akun & Data Uji Cepat (Mode `/demo`)

Saat membuka rute `/demo` (atau menggunakan data simulasi di `data_demo/`), akun dan NPM berikut siap langsung diuji:

| Jenis Uji | Kredensial / Input | Skenario yang Tersedia |
| :--- | :--- | :--- |
| **Akun Mahasiswa** | Username: `budi_fasilkom` <br> Password: `123456` | Melihat 1 E-Ticket disetujui lengkap dengan foto asli terbuka (`ITM-003`) dan 1 klaim masuk siap diverifikasi (`ITM-004`). |
| **Akun Satpam UI** | Username: `pak_herman_satpam` <br> Password: `123456` | Peringkat #1 Leaderboard Karma (`250`), plus 1 klaim masuk berstatus `PENDING` (`CLM-008`) pada barang temuan dompet (`ITM-006`). |
| **Akun Mahasiswa (Penemu)** | Username: `siti_feb` <br> Password: `123456` | Melihat klaim KTM masuk (`ITM-002`) dan laporan temuan aktif lainnya. |
| **Cari KTM UI (10 Digit)** | `2406123456` atau `2506789012` | Menguji pencarian instan KTM UI dengan sensor privasi NPM pada menu **Cari KTM & Statistik**. |

---

## Konfigurasi Opsional Supabase (Deployment Cloud)

Langkah ini **opsional**, tanpa konfigurasi Supabase sekalipun, seluruh fitur aplikasi berjalan penuh menggunakan penyimpanan file lokal. Langkah ini Untuk menyimpan data pengguna dan foto secara permanen di cloud (seperti pada deployment Streamlit Community Cloud):

1. Buat project baru di [supabase.com](https://supabase.com) dan jalankan seluruh isi script [storage/setup_supabase.sql](storage/setup_supabase.sql) di **SQL Editor** untuk membuat tabel `users`, `items`, `claims` (dengan RLS aktif) beserta bucket `uploads`.
2. Ambil **Project URL** dan **Secret Key** (`sb_secret_...` atau `service_role`) dari **Project Settings -> API Keys**.
3. Tambahkan ke **Settings -> Secrets** pada Streamlit Cloud (atau `.streamlit/secrets.toml` lokal):
   ```toml
   SUPABASE_URL = "https://your-project-ref.supabase.co"
   SUPABASE_KEY = "your-supabase-secret-key"
   ```

---

## Penerapan Materi Kelas DDP 1

- **OOP, Inheritance, Polymorphism & `@classmethod`:** abstraksi `ItemReport` menjadi `LostReport` dan `FoundReport`, *method overriding* `to_dict()` / `from_dict()`, serta encapsulation validasi status.
- **Struktur Data & *Higher-Order Functions*:** pemanfaatan `set`, `dict`, `Counter`, serta fungsi `sorted(..., key=lambda ...)` untuk *matching* dan pengurutan *leaderboard*.
- **Exception Handling & Validasi Input:** penanganan `ValueError` dan `JSONDecodeError` agar program tetap aman terhadap input tidak valid.
- **Binary File & Hashing (`hashlib.sha256`):** hashing password akun pada Mock SSO UI serta manipulasi *cursor* file (`seek(0)`).
- **Unit Testing:** verifikasi *happy path* dan *unhappy path* (termasuk pengujian *exception*) untuk seluruh model dan penyimpanan.

## Konsep & Teknologi di Luar Materi Kelas

- **Web App Framework (`Streamlit`), Multipage Routing & Responsive CSS:** menggantikan GUI desktop `Tkinter` dengan aplikasi web interaktif berbasis `st.navigation`, manajemen *session state*, serta custom HTML/CSS responsive (desktop & mobile) yang dideploy online.
- **Image Processing (`Pillow` & `io.BytesIO`):** pengolahan gambar langsung di memori — konversi color channel `RGBA/P` ke `RGB` dan filter `ImageFilter.GaussianBlur(radius=18)` untuk *Auto-Blur Image Vault*.
- **Regular Expression (`re`):** validasi pola ketat NPM UI 10 digit (`re.fullmatch`) dan tokenisasi kata kunci deskripsi (`re.findall`).
- **Serialisasi Data Terstruktur (`json`):** penyimpanan dan pembacaan objek terstruktur dalam format JSON UTF-8 (melampaui *plain text* dan `pickle` yang dibahas di kelas).
- **Text Similarity (`Jaccard Similarity`):** perhitungan kemiripan antar himpunan kata kunci tanpa *stopwords* yang digabungkan dengan bobot kedekatan zona kampus UI pada *Smart Auto-Matcher*.
- **REST API & Cloud Database/Storage (Supabase):** komunikasi HTTP (`GET`, `POST`, `DELETE`) menggunakan `urllib.request` ke PostgreSQL (`JSONB` + Row Level Security) dan Supabase Storage Bucket dengan mekanisme *hybrid fallback* ke penyimpanan lokal.
- **Framework Pengujian `pytest` (`tmp_path` fixture):** pengujian otomatis berbasis `pytest` dengan isolasi folder sementara (`tmp_path`) sebagai alternatif modern dari `unittest`.