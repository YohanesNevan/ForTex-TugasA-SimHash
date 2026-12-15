# Workflow Sistem Deteksi Duplikat & Hampir Duplikat (SimHash)

Dokumen ini berisi diagram alur kerja (*workflow*) sistem [simhash_dup.py](simhash_dup.py) untuk **Tugas Pemrograman Akhir ForTex (IT9443) — Tugas A**, diikuti penjelasan detail setiap tahap dari input dokumen sampai keputusan akhir dan ekspor CSV.

---

## 1. Diagram Workflow Utama (End-to-End)

```mermaid
flowchart TD
    A["1. Input Dokumen Teks (.txt UTF-8) dari folder korpus atau 2 file CLI"]
    B["2. Normalisasi Teks - normalisasi() : lowercase dan rapikan spasi"]
    C["3. Segmentasi Kalimat + ID - segmentasi_kalimat() : pecah di . ! ? beri ID D1-S1, D1-S2"]
    D["4. Tokenisasi & Shingle - tokenisasi() dan buat_shingle() : unigram default atau bigram"]
    E["5. Hitung Bobot TF - Counter(shingles) : frekuensi tiap shingle dalam 1 kalimat"]
    F["6. Hashing Shingle - hash_shingle() : SHA-256 dipotong b=64 bit menjadi desimal & biner"]
    G["7. Pembentukan Vektor V & Fingerprint - simhash_dari_bobot() : bit 1 tambah +tf, bit 0 kurang -tf, lalu V > 0 jadi 1 else 0"]
    H1["8A. Matriks Jarak Hamming (Brute Force) - matriks_hamming() : XOR + popcount semua pasangan kalimat A x B"]
    H2["8B. Optimasi Rotasi + Sortir - kandidat_rotasi() : gabung A & B, rotasi kiri 2 bit, sortir desimal, cek 3 tetangga"]
    I["9. Evaluasi Ambang & Hitung Bonus 5% - bandingkan() : jarak terdekat <= threshold 12 bit dan bonus <= 2 bit"]
    J{"10. Klasifikasi Dokumen"}
    K1["DUPLIKAT (identik) : semua jarak terdekat = 0"]
    K2["HAMPIR DUPLIKAT : persen kalimat mirip >= 80%"]
    K3["SEBAGIAN MIRIP : 40% <= persen mirip < 80%"]
    K4["BERBEDA : persen mirip < 40%"]
    L["Output: Ringkasan Terminal (--detail opsional) + File hasil_deteksi.csv"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H1
    G --> H2
    H1 --> I
    H2 --> I
    I --> J
    J -->|"semua d = 0"| K1
    J -->|"persen >= 80%"| K2
    J -->|"40% - 79.9%"| K3
    J -->|"< 40%"| K4
    K1 --> L
    K2 --> L
    K3 --> L
    K4 --> L
```

---

## 2. Diagram Sub-Proses Inti

### 2.1 Sub-Proses Pembentukan Fingerprint SimHash (Tahap 4–7)

```mermaid
flowchart LR
    S["1 Kalimat: D1-S3"]
    T["Token / Shingle + TF : contoh 'yang' tf=2, 'sampah' tf=1"]
    H["Hash SHA-256 (64-bit) tiap shingle unik"]
    V["Inisialisasi Vektor V = [0, 0, ..., 0] (64 dimensi)"]
    Loop{"Cek bit ke-i dari hash shingle"}
    Add["Bit = 1 : V[i] = V[i] + tf"]
    Sub["Bit = 0 : V[i] = V[i] - tf"]
    Sign{"Cek tanda akhir V[i] setelah semua shingle"}
    B1["V[i] > 0 : bit fingerprint = 1"]
    B0["V[i] <= 0 : bit fingerprint = 0"]
    FP["Fingerprint Kalimat 64-bit (biner & desimal)"]

    S --> T --> H --> V --> Loop
    Loop -->|"1"| Add --> Sign
    Loop -->|"0"| Sub --> Sign
    Sign -->|"positif"| B1 --> FP
    Sign -->|"nol / negatif"| B0 --> FP
```

### 2.2 Sub-Proses Rotasi Bit, Sortir, & Cek Tetangga (Tahap 8B)

```mermaid
flowchart LR
    M["Gabung semua fingerprint A dan B"]
    P["Putaran p = 0 sampai (b / step) - 1 (32 putaran untuk b=64, step=2)"]
    R["Rotasi kiri melingkar sebesar step * p bit - rotasi_kiri()"]
    Sort["Sortir nilai desimal hasil rotasi dari kecil ke besar"]
    Win["Cek window = 3 tetangga berikutnya yang berbeda dokumen (A vs B)"]
    Chk{"hamming(fp_A, fp_B) <= threshold?"}
    Save["Simpan pasangan (i, j) ke himpunan kandidat"]
    Next["Lanjut ke putaran berikutnya"]
    Cov["Bandingkan himpunan kandidat vs hasil Brute Force (persentase cakupan)"]

    M --> P --> R --> Sort --> Win --> Chk
    Chk -->|"Ya"| Save --> Next
    Chk -->|"Tidak"| Next
    Next --> P
    P -->|"Selesai semua putaran"| Cov
```

---

## 3. Penjelasan Detail Setiap Tahap Workflow

### Tahap 1 — Input Dokumen & Konfigurasi Parameter
- **Fungsi terkait:** `main()` ([simhash_dup.py](simhash_dup.py) baris 296–331) dan `proses_dokumen()` (baris 118–127).
- **Input:**
  - **Mode Batch (default):** tanpa argumen file (`python simhash_dup.py`), program otomatis mengambil seluruh file `*.txt` di folder `korpus/` secara terurut alfabetis, lalu membuat semua pasangan kombinasi (`itertools.combinations`). Untuk 7 dokumen, terbentuk $\binom{7}{2} = 21$ pasangan.
  - **Mode 2 Dokumen:** menerima tepat 2 path file (`python simhash_dup.py docA.txt docB.txt --detail`) untuk analisis mendalam.
  - **Parameter CLI yang bisa diatur:** `--bits` (default `64`), `--shingle` (default `1` / unigram), `--threshold` (default `12`), `--min-threshold` (default `2`), `--doc-threshold` (default `0.8`), `--rot-step` (default `2`), dan `--window` (default `3`).
- **Output:** Teks mentah UTF-8 dari masing-masing file yang siap dinormalisasi, dengan kode dokumen `D1`, `D2`, dst.

---

### Tahap 2 — Normalisasi Teks
- **Fungsi terkait:** `normalisasi()` ([simhash_dup.py](simhash_dup.py) baris 39–43).
- **Proses:**
  1. Mengubah seluruh huruf besar menjadi huruf kecil (`teks.lower()`).
  2. Mengganti seluruh urutan spasi, tab, atau baris baru (`\s+`) menjadi satu spasi tunggal, lalu menghapus spasi di awal dan akhir (`strip()`).
- **Contoh:**
  - Input: `"Pemerintah Kota   meluncurkan\nprogram..."`
  - Output: `"pemerintah kota meluncurkan program..."`
- **Alasan desain:** Memenuhi **Langkah 4** soal dan memastikan perbedaan kapitalisasi (misalnya awal kalimat `"Program"` vs tengah kalimat `"program"`) tidak dianggap sebagai dua kata berbeda saat di-hash.

---

### Tahap 3 — Segmentasi Kalimat & Pemberian ID
- **Fungsi terkait:** `segmentasi_kalimat()` ([simhash_dup.py](simhash_dup.py) baris 49–55).
- **Proses:** Memecah teks hasil normalisasi menggunakan ekspresi reguler `(?<=[.!?])\s+` (memotong tepat setelah tanda `.`, `!`, atau `?` yang diikuti spasi). Setiap potongan kalimat yang tidak kosong diberi identitas unik berformat `<kode_dok>-S<nomor>`.
- **Contoh Output:**
  - `{"id": "D1-S1", "teks": "pemerintah kota meluncurkan program bank sampah digital untuk warga di seluruh kecamatan."}`
  - `{"id": "D1-S2", "teks": "program ini memungkinkan warga menabung sampah anorganik melalui aplikasi di ponsel."}`
- **Alasan desain:** Memenuhi **Langkah 5** soal. Pemrosesan di level kalimat memungkinkan sistem tetap mendeteksi penyalinan sebagian (*partial copy*) meskipun urutan kalimat antar dokumen diacak (seperti pada kasus `doc1` vs `doc4`).

---

### Tahap 4 — Tokenisasi & Pembentukan Shingle
- **Fungsi terkait:** `tokenisasi()` (baris 61–63) dan `buat_shingle()` (baris 66–72).
- **Proses:**
  1. `tokenisasi()` mengekstrak seluruh urutan huruf dan angka dengan regex `[a-z0-9]+`, sehingga tanda baca (`.`, `,`, `-`, dll.) otomatis dibuang.
  2. `buat_shingle(tokens, n)` membentuk daftar shingle berukuran `n`:
     - Jika `n = 1` (**unigram**, default): daftar shingle sama dengan daftar token.
     - Jika `n = 2` (**bigram**): membentuk pasangan 2 kata berurutan, misalnya `["pemerintah kota", "kota meluncurkan", ...]`.
- **Alasan desain:** Memenuhi **Langkah 6** (unigram) sekaligus fleksibel terhadap **Langkah 9** yang menyebut unigram dan bigram. Bigram lebih peka terhadap perubahan urutan kata dibanding unigram.

---

### Tahap 5 — Perhitungan Bobot TF (*Term Frequency*)
- **Fungsi terkait:** `fingerprint_kalimat()` ([simhash_dup.py](simhash_dup.py) baris 112).
- **Proses:** Menggunakan `Counter(shingles)` untuk menghitung berapa kali setiap shingle unik muncul di dalam satu kalimat.
- **Contoh pada `D1-S3`:**
  - Kalimat: *"setiap kilogram sampah yang disetor akan dikonversi menjadi poin yang dapat ditukar dengan kebutuhan pokok."*
  - Hasil TF: kata `"yang"` muncul `2` kali (`tf = 2`), sementara kata lain masing-masing `tf = 1`.
- **Alasan desain:** Memenuhi **Langkah 8** soal. Kata yang lebih sering muncul di suatu kalimat mendapat bobot lebih besar saat pembentukan vektor `V`.

---

### Tahap 6 — Hashing Shingle ke Bilangan b-bit
- **Fungsi terkait:** `hash_shingle()` (baris 78–85) dan `ke_biner()` (baris 88–89).
- **Proses:**
  1. Setiap shingle unik di-encode UTF-8 dan di-hash dengan **SHA-256** (`hashlib.sha256`).
  2. Hasil heksadesimal 256-bit dikonversi ke bilangan bulat, lalu dipotong diambil `b` bit terendah (default 64 bit) memakai operasi bitwise AND: `h & ((1 << b) - 1)`.
  3. Bilangan desimal tersebut dikonversi menjadi string biner sepanjang tepat `b` karakter dengan `format(nilai, f"0{b}b")`.
- **Alasan desain:** Memenuhi **Langkah 7 & 9** soal. SHA-256 dipilih menggantikan `hash()` bawaan Python karena `hash()` Python memakai *random seed* (`PYTHONHASHSEED`) yang berubah setiap eksekusi, sedangkan SHA-256 bersifat unik, terdistribusi merata, dan **deterministik** (selalu sama setiap kali dijalankan).

---

### Tahap 7 — Pembentukan Vektor V & Fingerprint Kalimat (Inti SimHash)
- **Fungsi terkait:** `simhash_dari_bobot()` ([simhash_dup.py](simhash_dup.py) baris 95–106).
- **Proses:**
  1. Inisialisasi vektor `V` berisi `b` buah angka nol (`[0] * 64`).
  2. Untuk setiap pasangan `(nilai_hash, tf)` dalam kalimat:
     - Iterasi tiap posisi bit `i` dari `0` sampai `b - 1`.
     - Jika bit ke-`i` bernilai `'1'` → `V[i] += tf`.
     - Jika bit ke-`i` bernilai `'0'` → `V[i] -= tf`.
  3. Setelah semua shingle selesai diproses, bentuk fingerprint biner `b` bit:
     - Jika `V[i] > 0` (positif) → bit ke-`i` = `'1'`.
     - Jika `V[i] <= 0` (negatif atau nol) → bit ke-`i` = `'0'`.
  4. Simpan fingerprint sebagai integer (desimal) sekaligus representasi biner 64-bit.
- **Contoh kecil (mode `--demo`, 8-bit "Malam lebaran"):**
  - `V = [-10, 10, 0, -4, 0, -2, 2, 4]`
  - Karena indeks 2 dan 4 bernilai `0` (bukan positif), keduanya jadi `0`.
  - Fingerprint = `01000011` (desimal `67`).
- **Mengapa SimHash menjaga kemiripan?** Jika 2 kalimat berbagi 90% kata yang sama, mayoritas "suara" `+tf` / `-tf` di tiap posisi `V[i]` tetap sama, sehingga sangat sedikit posisi yang berbalik tanda. Akibatnya, dua kalimat mirip menghasilkan fingerprint dengan selisih bit kecil.

---

### Tahap 8 — Perbandingan Fingerprint: Matriks Hamming & Rotasi-Sortir

Tahap ini dijalankan melalui dua jalur paralel yang saling memverifikasi:

#### 8A. Perhitungan Matriks Jarak Hamming (*Brute Force*)
- **Fungsi terkait:** `hamming()` (baris 133–135) dan `matriks_hamming()` (baris 138–139).
- **Proses:** Menghitung jarak Hamming antara setiap kalimat `i` di Dokumen A dan setiap kalimat `j` di Dokumen B:
  ```python
  bin(x ^ y).count("1")
  ```
  Operasi **XOR (`^`)** menghasilkan `1` hanya di posisi bit yang berbeda, lalu `.count("1")` menghitung total bit yang berbeda (*popcount*).
- **Interpretasi nilai jarak pada 64-bit:**
  - `0`: kalimat identik.
  - `1 – 12`: kalimat sangat mirip / hanya diubah beberapa sinonim atau dihapus 1–2 kata.
  - `~32`: dua kalimat tidak berhubungan (secara probabilistik separuh bit berbeda).
- **Contoh nyata (`doc1` vs `doc3`):** Diagonal matriks bernilai `10, 7, 4, 0, 0, 8, 12`, sedangkan nilai di luar diagonal berkisar antara `17` hingga `37`.

#### 8B. Optimasi Rotasi Bit + Sortir Desimal + Cek Tetangga
- **Fungsi terkait:** `rotasi_kiri()` (baris 145–149) dan `kandidat_rotasi()` (baris 152–180).
- **Masalah yang diselesaikan:** Membandingkan semua pasangan kalimat (*brute force*) membutuhkan $O(n^2)$ operasi, yang tidak efisien pada jutaan dokumen web.
- **Proses:**
  1. Gabungkan seluruh fingerprint kalimat dari Dokumen A dan Dokumen B ke satu daftar.
  2. Ulangi sebanyak `b // step` putaran (untuk `b = 64` dan `step = 2` → **32 putaran**):
     - **Rotasi melingkar (`rotasi_kiri`):** Geser bit ke kiri sebesar `step * p` bit; bit yang keluar dari sisi kiri dimasukkan kembali ke sisi kanan.
     - **Sortir:** Urutkan daftar berdasarkan nilai desimal baru hasil rotasi dari kecil ke besar.
     - **Cek Tetangga:** Untuk setiap item pada indeks `k`, cek `window` (default `3`) tetangga berikutnya (`k+1`, `k+2`, `k+3`). Jika berasal dari dokumen berbeda (A vs B) dan `hamming(fp_asli_A, fp_asli_B) <= threshold`, simpan sebagai kandidat pasangan mirip.
- **Kenapa rotasi melingkar bekerja?**
  - Rotasi melingkar **tidak mengubah jarak Hamming** karena tidak ada bit yang dibuang (hanya berpindah posisi).
  - Dua fingerprint mirip yang kebetulan berbeda di bit paling kiri (bit bernilai besar) awalnya terpisah jauh saat disortir. Setelah bit-bit kiri itu diputar ke kanan, keduanya menjadi berdekatan dalam urutan sortir dan tertangkap oleh pengecekan tetangga.
- **Validasi cakupan:** Program membandingkan kandidat yang ditemukan rotasi-sortir terhadap pasangan hasil *brute force* (contoh pada `doc1` vs `doc3`: **7 dari 7 pasangan = 100%** tertangkap hanya sampai putaran ke-1).

---

### Tahap 9 — Evaluasi Ambang Batas & Perhitungan Bonus 5%
- **Fungsi terkait:** `bandingkan()` ([simhash_dup.py](simhash_dup.py) baris 186–205).
- **Proses:**
  1. **Cari jarak terdekat dua arah (simetris):**
     - Untuk tiap kalimat `i` di Dokumen A, cari jarak terkecil ke seluruh kalimat di Dokumen B → `dA[i]`.
     - Untuk tiap kalimat `j` di Dokumen B, cari jarak terkecil ke seluruh kalimat di Dokumen A → `dB[j]`.
  2. **Hitung persentase kalimat mirip:**
     - Kalimat dianggap **mirip** jika jarak terdekatnya `<= T` (default `T = 12` bit dari 64 bit, setara kemiripan bit ≥ `81,25%`, sesuai standar *Web Crawling* 80%–85% di slide kuliah).
     - Rumus persentase kalimat mirip:
       $$\text{persen\_mirip} = \frac{\text{jumlah } dA \le T + \text{jumlah } dB \le T}{n_A + n_B}$$
  3. **Hitung Metrik BONUS 5% (Langkah 17 soal):**
     - **Persentase jarak sangat minimal (`persen_minimal`):** proporsi kalimat dengan jarak terdekat `<= T_min` (default `2` bit — menandakan kalimat yang nyaris/benar-benar identik):
       $$\text{persen\_minimal} = \frac{\text{jumlah } dA \le T_{\min} + \text{jumlah } dB \le T_{\min}}{n_A + n_B}$$
     - **Kemiripan bit rata-rata (`kemiripan_bit`):**
       $$\text{kemiripan\_bit} = 1 - \frac{\sum dA + \sum dB}{b \times (n_A + n_B)}$$

---

### Tahap 10 — Klasifikasi Dokumen & Generasi Output
- **Fungsi terkait:** `bandingkan()` (baris 206–215), `cetak_detail_dokumen()`, `cetak_detail_pasangan()`, `cetak_ringkasan()`, dan ekspor CSV di `main()` (baris 350–355).
- **Aturan Keputusan Label Dokumen:**

| Kondisi | Label Keputusan | Contoh di Korpus Uji |
|---|---|---|
| Semua `dA` dan `dB` bernilai `0` | **DUPLIKAT (identik)** | `doc1` vs `doc2` (100% mirip, bonus 100%) |
| `persen_mirip >= 0.8` (80%) | **HAMPIR DUPLIKAT** | `doc1` vs `doc3` (100% mirip, bonus 28,6%); `doc5` vs `doc7` (100% mirip, bonus 66,7%) |
| `0.4 <= persen_mirip < 0.8` | **SEBAGIAN MIRIP (indikasi penyalinan sebagian)** | `doc1` vs `doc4` (57,1% mirip, 4 kalimat diacak tetap terdeteksi) |
| `persen_mirip < 0.4` | **BERBEDA** | `doc1` vs `doc5`/`doc6`/`doc7` (0% mirip, kemiripan bit ~59%–63%) |

- **Format Output:**
  1. **Layar Terminal:** ringkasan tiap pasangan (jumlah kalimat, jumlah mirip, `% mirip`, `[BONUS] jarak <= 2`, `[BONUS] kemiripan bit rata-rata`, dan `KESIMPULAN`). Jika flag `--detail` aktif, seluruh token, TF, vektor `V`, fingerprint, matriks Hamming, dan tabel putaran rotasi-sortir ikut ditampilkan.
  2. **File CSV (`hasil_deteksi.csv`):** menyimpan tabel rekap semua pasangan yang dibandingkan untuk dokumentasi dan analisis lanjutan.

---

## 4. Ringkasan Pemetaan Workflow terhadap 17 Langkah Soal Tugas A

| Tahap Workflow | Langkah di PDF Tugas A | Fungsi Utama di `simhash_dup.py` |
|---|---|---|
| 1. Input korpus `.txt` | Langkah 1–3 | `main()`, `proses_dokumen()` |
| 2. Normalisasi huruf kecil | Langkah 4 | `normalisasi()` |
| 3. Segmentasi kalimat + ID | Langkah 5 | `segmentasi_kalimat()` |
| 4. Shingle unigram / bigram | Langkah 6 & 9 | `tokenisasi()`, `buat_shingle()` |
| 5. Hitung bobot TF | Langkah 8 | `Counter(shingles)` di `fingerprint_kalimat()` |
| 6. Hash unik b-bit (desimal & biner) | Langkah 7 & 9 | `hash_shingle()`, `ke_biner()` |
| 7. Vektor `V` & fingerprint kalimat | Langkah 10–11 | `simhash_dari_bobot()` |
| 8A. Jarak Hamming (XOR + popcount) | Langkah 12–13 | `hamming()`, `matriks_hamming()` |
| 8B. Rotasi bit, sortir desimal, cek tetangga | Langkah 14–15 | `rotasi_kiri()`, `kandidat_rotasi()` |
| 9–10. Ambang keputusan + Bonus 5% + CSV | Langkah 16–17 | `bandingkan()`, `main()` |

---

## 5. Script Presentasi untuk Menjelaskan Diagram Workflow

Bagian ini adalah **naskah bicara siap pakai** saat kamu menampilkan diagram-diagram di atas pada slide presentasi (total ±3–4 menit jika dijelaskan semua, atau 1 menit untuk versi ringkas).

### 5.1 Script Menjelaskan Diagram Workflow Utama (End-to-End) (~2 menit)

*(Tampilkan **Diagram 1: Workflow Utama**, arahkan kursor/pointer dari kotak 1 turun ke kotak 10)*

> "Pada slide ini terlihat **workflow menyeluruh** dari program `simhash_dup.py`, mulai dari input dokumen mentah hingga keluar keputusan akhir dan file CSV. Alurnya terbagi menjadi empat fase besar:
>
> **Fase pertama adalah Preprocessing (kotak 1 sampai 5).**
> Program membaca file `.txt` dari folder `korpus/`—atau dua file spesifik dari terminal. Teks lalu dinormalisasi menjadi huruf kecil semua supaya perbedaan kapitalisasi tidak mengganggu, kemudian dipecah menjadi **kalimat-kalimat** yang masing-masing diberi ID seperti `D1-S1`, `D1-S2`. Dari setiap kalimat, tanda baca dibuang untuk membentuk **shingle**—default-nya unigram, tapi bisa diubah ke bigram—lalu dihitung bobot **TF** atau frekuensi kemunculan tiap katanya.
>
> **Fase kedua adalah Pembentukan Sidik Jari SimHash (kotak 6 dan 7).**
> Setiap kata unik di-hash dengan **SHA-256** dan dipotong menjadi **64 bit**. Hash tiap kata lalu digabungkan lewat penjumlahan bobot ke **Vektor V** 64 dimensi, lalu dikonversi menjadi **fingerprint 64-bit** per kalimat.
>
> **Fase ketiga adalah Perbandingan Dua Jalur (kotak 8A dan 8B).**
> Setelah semua kalimat di Dokumen A dan B punya fingerprint, kita ukur kemiripannya dengan **jarak Hamming**—yaitu operasi XOR lalu menghitung jumlah bit `1`. Program menjalankan dua jalur sekaligus:
> - **Jalur 8A (Brute Force):** menghitung matriks jarak lengkap semua pasangan kalimat A terhadap B sebagai acuan kebenaran (*ground truth*).
> - **Jalur 8B (Rotasi + Sortir):** metode optimasi SimHash untuk menyaring pasangan mirip tanpa harus membandingkan semua pasangan satu per satu.
>
> **Fase terakhir adalah Pengambilan Keputusan dan Output (kotak 9 dan 10).**
> Dari jarak terdekat tiap kalimat, kita cek terhadap **ambang batas 12 bit** (setara kemiripan bit ≥ 81,25%). Program lalu menghitung persentase kalimat mirip dan **metrik Bonus 5%** berupa persentase kalimat berjarak sangat minimal (`<= 2` bit). Akhirnya dokumen diklasifikasikan ke salah satu dari empat label—**DUPLIKAT**, **HAMPIR DUPLIKAT**, **SEBAGIAN MIRIP**, atau **BERBEDA**—lalu ditampilkan di terminal dan otomatis diekspor ke `hasil_deteksi.csv`."

---

### 5.2 Script Menjelaskan Diagram Sub-Proses 2.1 (Vektor V → Fingerprint) (~1 menit)

*(Tampilkan **Diagram 2.1**, fokus pada cabang bit 1 / bit 0 dan penentuan tanda positif / nol-negatif)*

> "Kalau kita perbesar bagian inti SimHash di kotak 6 dan 7, cara kerjanya sebenarnya seperti **voting berbobot** pada 64 kotak suara yang awalnya bernilai nol:
> - Untuk setiap kata dalam satu kalimat, kita cek 64 bit hash-nya. Kalau bit ke-`i` bernilai **`1`**, nilai vektor `V[i]` ditambah **`+tf`**; kalau bit-nya **`0`**, dikurangi **`-tf`**.
> - Jadi kata yang muncul 2 kali seperti kata *'yang'* pada `D1-S3` punya kekuatan suara 2 kali lipat dibanding kata yang muncul sekali.
> - Setelah semua kata selesai dijumlahkan, kita cukup melihat tandanya: jika `V[i]` **positif**, bit fingerprint menjadi **`1`**; jika **negatif atau 0**, menjadi **`0`**.
> - Karena dua kalimat yang mirip memiliki sebagian besar kata yang sama, mayoritas arah voting `+` dan `-` tetap sama, sehingga fingerprint yang terbentuk hanya berbeda sedikit bit saja."

---

### 5.3 Script Menjelaskan Diagram Sub-Proses 2.2 (Rotasi Bit + Sortir) (~1 menit)

*(Tampilkan **Diagram 2.2**, tunjuk loop putaran → rotasi kiri → sortir → cek 3 tetangga)*

> "Sedangkan untuk jalur optimasi **8B**, tujuannya menghindari kompleksitas $O(n^2)$ pada data berskala besar. Alurnya seperti pada diagram ini:
> - Semua fingerprint kalimat A dan B digabung jadi satu daftar, lalu kita lakukan **rotasi bit melingkar ke kiri** sebesar 2 bit per putaran—artinya bit yang keluar di sisi kiri dimasukkan kembali ke sisi kanan. Total ada 32 putaran untuk 64 bit.
> - Di setiap putaran, nilai desimal baru hasil rotasi **disortir dari kecil ke besar**, lalu kita cukup mengecek **3 tetangga berikutnya** yang berasal dari dokumen berbeda.
> - Kenapa ini ampuh? Pertama, rotasi melingkar **tidak mengubah jarak Hamming** karena tidak ada bit yang hilang. Kedua, pasangan kalimat mirip yang awalnya terpisah jauh karena berbeda di bit paling kiri, akan tergeser ke kanan dan menjadi **bersebelahan** setelah disortir ulang.
> - Pada pengujian `doc1` vs `doc3`, metode ini langsung menangkap **7 dari 7 pasangan (100%)** hanya pada putaran ke-0 dan ke-1."

---

### 5.4 Versi Super Ringkas — 60 Detik (Jika Waktu Presentasi Mepet)

> "Secara ringkas, alur sistem kami berjalan dalam 4 langkah utama: **pertama**, teks dari `.txt` dinormalisasi ke huruf kecil, dipecah menjadi kalimat ber-ID, lalu diekstrak token dan bobot `tf`-nya. **Kedua**, tiap token di-hash dengan SHA-256 64-bit dan dijumlahkan bobotnya ke vektor `V` (`+tf` untuk bit 1, `-tf` untuk bit 0) untuk menghasilkan fingerprint 64-bit per kalimat. **Ketiga**, jarak Hamming antar kalimat A dan B dihitung lewat XOR—baik secara matriks lengkap maupun lewat optimasi rotasi 2-bit, sortir desimal, dan cek tetangga. **Keempat**, kalimat dengan jarak `<= 12` bit dihitung persentasenya beserta bonus jarak sangat minimal (`<= 2` bit) untuk menentukan apakah dokumen **DUPLIKAT**, **HAMPIR DUPLIKAT**, **SEBAGIAN MIRIP**, atau **BERBEDA**, lalu hasilnya disimpan ke `hasil_deteksi.csv`."

