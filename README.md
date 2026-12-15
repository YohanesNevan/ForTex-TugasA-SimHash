# Deteksi Duplikat & Hampir Duplikat Dokumen dengan SimHash

Proyek **Tugas Pemrograman Akhir — Pilihan A** mata kuliah **Forensic Text (IT9443)**, Program Studi Informatika, Fakultas Teknologi Informasi, Universitas Kristen Duta Wacana (UKDW).

- **Dosen Pengampu:** Dr. phil. Lucia D. Krisnawati
- **Repository:** [YohanesNevan/ForTex-TugasA-SimHash](https://github.com/YohanesNevan/ForTex-TugasA-SimHash)

---

## Anggota Kelompok

| NIM | Nama |
|---|---|
| `71230973` | Efrant Emmanuel Gunawan |
| `71230989` | Yohanes Nevan Adventus Wibawa |

---

## Penjelasan Proyek

Program ini mendeteksi apakah dua dokumen teks bersifat **duplikat (identik)**, **hampir duplikat**, **sebagian mirip**, atau **berbeda** menggunakan algoritma **SimHash** dan **Hamming Distance** di level kalimat.

Berbeda dengan hash kriptografi biasa (MD5/SHA-256) yang berubah total jika satu huruf saja diubah, SimHash bersifat *locality-preserving*: kalimat yang mirip menghasilkan sidik jari (*fingerprint*) biner 64-bit dengan selisih bit (jarak Hamming) yang sangat kecil.

### Alur Kerja (Mengikuti 17 Langkah Tugas A)
1. **Normalisasi:** mengubah teks ke huruf kecil (*lowercase*) dan merapikan spasi.
2. **Segmentasi Kalimat + ID:** memecah teks menjadi kalimat (`. ! ?`) dan memberi ID unik (`D1-S1`, `D1-S2`, dst.).
3. **Tokenisasi, Shingle, & Bobot TF:** membuang tanda baca, membentuk *shingle* **unigram** (default) atau **bigram**, dan menghitung frekuensi kemunculan kata (`tf`) sebagai bobot.
4. **Hashing Deterministik:** setiap *shingle* di-hash menggunakan **SHA-256** dan dipotong menjadi `b` bit (default **64 bit**).
5. **Pembentukan Vektor `V` & Fingerprint:**
   - Untuk tiap bit hash: bit `1` menambah `+tf`, bit `0` mengurangi `-tf` pada Vektor `V`.
   - Konversi akhir: `V[i] > 0` menjadi bit `1`, sedangkan `V[i] ≤ 0` (negatif dan nol) menjadi bit `0`.
6. **Jarak Hamming & Optimasi 3 Iterasi Rotasi-Sortir:**
   - Menghitung matriks jarak Hamming antar semua pasangan kalimat Dokumen A vs B dengan operasi `XOR` (`bin(x ^ y).count("1")`).
   - Menjalankan **3 iterasi rotasi-sortir** (default: Iterasi 1 sortir awal geser `0` bit, Iterasi 2 rotasi kiri `2` bit, Iterasi 3 rotasi kiri `4` bit), memperbarui nilai desimal, menyortir kecil ke besar, dan mengecek 3 tetangga terdekat.
7. **Klasifikasi Dokumen & Metrik Kemiripan:**
   - **DUPLIKAT (identik):** seluruh kalimat memiliki jarak terdekat `= 0` bit.
   - **HAMPIR DUPLIKAT:** persentase kalimat mirip (`jarak ≤ 12` bit) `≥ 80%`.
   - **SEBAGIAN MIRIP:** `40% ≤` persentase kalimat mirip `< 80%`.
   - **BERBEDA:** persentase kalimat mirip `< 40%`.
   - Dilengkapi perhitungan **Persentase Fingerprint Jarak Sangat Minimal (`≤ 2` bit)** dan **Kemiripan Bit Rata-rata**.

---

## Fitur Utama

### 1. Antarmuka Web Interaktif (Flask — `app.py`)
- **3 Mode Input Dokumen:**
  - **Upload 2 Dokumen (`.txt`):** unggah langsung Dokumen A dan Dokumen B (*click* atau *drag-and-drop*).
  - **Upload Banyak Dokumen (Batch):** unggah ≥ 2 file `.txt` sekaligus untuk membandingkan seluruh kombinasi pasangannya.
  - **Pilih dari Folder `korpus/`:** pilih dokumen yang tersedia beserta tombol **Preset** cepat untuk uji kasus berita web.
- **Pengaturan Parameter Fleksibel:** ubah jumlah iterasi rotasi (default `3`), geser bit (`2`), panjang bit (`64`/`32`/`16`), ukuran shingle (`1` unigram / `2` bigram), ambang kalimat (`12`), ambang jarak minimal (`2`), ambang dokumen (`0.8`), dan *window* tetangga (`3`).
- **Hasil Langsung & Ekspor CSV:** kartu ringkasan langsung tampil beserta tombol **Unduh Rekap CSV**.
- **Modal Detail 4 Tab** *(klik tombol "Lihat Detail & Proses Iterasi →" pada setiap hasil)*:
  1. **Proses Iterasi & Sortir:** rekap 3 iterasi, pasangan baru per iterasi, serta tabel lengkap indeks baru, fingerprint rotasi, nilai desimal baru yang terurut, dan jarak ke baris atas.
  2. **Matriks Hamming & Pasangan:** matriks jarak berwarna + daftar teks kalimat Dokumen A ↔ Dokumen B yang cocok.
  3. **Preprocessing, Vektor `V`, & Fingerprint:** rincian token, bobot `tf`, Vektor `V`, dan fingerprint biner/desimal setiap kalimat.
  4. **Rumus Keputusan & Metrik Kemiripan:** transparansi rumus perhitungan beserta alasan klasifikasinya.

### 2. Mode Terminal / CLI (`simhash_dup.py`)
- Berjalan menggunakan **pustaka standar Python murni** (tanpa dependensi eksternal).
- Mendukung perbandingan massal seluruh folder `korpus/`, analisis rinci 2 berkas (`--detail`), validasi contoh manual 8-bit *"Malam lebaran"* dari slide kuliah (`--demo`), serta ekspor otomatis ke CSV.

---

## Korpus Berita Web & Ringkasan Hasil Uji

Folder `korpus/` berisi **7 artikel berita asli** dari 5 portal berita Indonesia (*ANTARA News*, *Dinamika Sultra*, *MetroTV News*, *NTVNews.id*, dan *CNN Indonesia*). Daftar lengkap judul dan URL sumber tercatat di [file-support/SUMBER_KORPUS.md](file-support/SUMBER_KORPUS.md).

Hasil uji pada 21 kombinasi pasangan (`b=64 bit`, unigram, ambang `≤ 12 bit`, `3 iterasi`):

| Pasangan Berita | Kalimat Mirip | Jarak ≤ 2 bit | Bit Rata-rata | Kesimpulan |
|---|---:|---:|---:|---|
| `berita1_bumn_antara` vs `berita2_bumn_dinamikasultra` | **100,0%** (19/19) | **94,7%** | **99,7%** | **HAMPIR DUPLIKAT** |
| `berita1_bumn_antara` vs `berita3_bumn_metrotv` | **68,4%** (13/19) | **36,8%** | **85,2%** | **SEBAGIAN MIRIP** |
| `berita2_bumn_dinamikasultra` vs `berita3_bumn_metrotv` | **68,4%** (13/19) | **36,8%** | **85,2%** | **SEBAGIAN MIRIP** |
| `berita4_heli_antara` vs `berita5_heli_ntvnews` | **53,3%** (8/13 & 8/17) | **40,0%** | **84,4%** | **SEBAGIAN MIRIP** |
| Seluruh 17 pasangan berbeda topik | **0,0%** | **0,0%** | 59,6%–63,5% | **BERBEDA** *(0 false positive)* |

---

## Struktur Direktori

```text
TugasA_SimHash/
├── app.py                   # Server web Flask (antarmuka utama)
├── simhash_dup.py           # Core engine algoritma SimHash & mode CLI
├── templates/
│   ├── index.html           # Tampilan antarmuka web utama (app.py)
│   └── index_v2.html        # Alternatif tema antarmuka (Warm Paper & Ink)
├── korpus/                  # 7 artikel berita web asli (.txt UTF-8)
├── file-support/            # Sumber URL korpus, workflow, panduan demo, & arsip
├── ReadMe.txt               # Panduan ringkas pengumpulan tugas
└── README.md                # Dokumentasi utama repository
```

---

## Cara Menjalankan

### Kebutuhan
- Python 3.8 atau lebih baru.
- Untuk antarmuka web Flask, pasang Flask terlebih dahulu:
  ```bash
  pip install flask
  ```
- Untuk mode CLI (`simhash_dup.py`), tidak perlu instalasi pustaka tambahan.

### 1. Menjalankan Antarmuka Web (Flask)
```bash
python app.py
```
Buka browser dan kunjungi:
```text
http://127.0.0.1:5000
```

### 2. Menjalankan Mode Terminal (CLI)
```bash
# Bandingkan seluruh pasangan di folder korpus/ dan simpan ke hasil_deteksi.csv
python simhash_dup.py

# Bandingkan 2 dokumen tertentu dengan detail lengkap (matriks Hamming + 3 iterasi rotasi)
python simhash_dup.py korpus/berita1_bumn_antara.txt korpus/berita2_bumn_dinamikasultra.txt --detail

# Validasi contoh hitung manual 8-bit ("Malam lebaran") dari slide kuliah
python simhash_dup.py --demo
```

### Opsi Parameter CLI
| Flag | Keterangan | Default |
|---|---|---|
| `--bits N` | Panjang fingerprint `b` bit | `64` |
| `--shingle N` | Ukuran shingle (`1` = unigram, `2` = bigram) | `1` |
| `--threshold N` | Ambang jarak Hamming kalimat mirip (bit) | `12` |
| `--min-threshold N` | Ambang jarak Hamming sangat minimal (bit) | `2` |
| `--doc-threshold X` | Ambang persentase kalimat mirip untuk hampir duplikat | `0.8` |
| `--rot-step N` | Besar geser rotasi kiri per iterasi (bit) | `2` |
| `--iterations N` | Jumlah iterasi rotasi-sortir | `3` |
| `--window N` | Jumlah tetangga yang dicek setelah sortir | `3` |
| `--detail` | Tampilkan proses lengkap per kalimat, matriks, dan iterasi | `False` |
| `--csv NAMA` | Nama berkas CSV keluaran | `hasil_deteksi.csv` |
