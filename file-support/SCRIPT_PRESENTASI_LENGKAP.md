# Script Presentasi Lengkap — Deteksi Duplikat dengan SimHash (Tugas A)

**Mata Kuliah:** Forensic Text (IT9443) — Presentasi Purwarupa Pertemuan ke-15  
**Program:** `simhash_dup.py`  
**Isi Script:** Pembukaan → **1. Workflow** → **2. Korpus yang Dipakai** → **3. Penjelasan Kode** → **4. Penjelasan Output & Demo** → Penutup  
**Estimasi Waktu:** ±10–12 menit

> **Cara pakai script ini saat maju:**  
> Bagian di dalam tanda kutip (`> "..."`) ditulis dengan bahasa sehari-hari yang enak diucapkan langsung—tidak perlu dihafal kata per kata, cukup ikuti alur dan poin pentingnya.

---

## Pembukaan (±30 detik)

**Tampilkan:** Slide Judul.

> "Selamat pagi/siang Ibu Lucia dan teman-teman. Hari ini kami akan mempresentasikan purwarupa Tugas Akhir Forensic Text pilihan **Tugas A**, yaitu program **Deteksi Duplikat dan Hampir Duplikat Dokumen** menggunakan **SimHash** dan **Jarak Hamming**.
>
> Inti masalah yang ingin diselesaikan program ini sederhana: kalau ada dua teks yang sama persis, hash biasa seperti MD5 atau SHA-256 gampang mendeteksinya. Tapi kalau ada orang menyalin berita lalu cuma mengganti dua atau tiga kata pakai sinonim, hash biasa langsung gagal karena hasil hash-nya berubah total.
>
> Di sinilah **SimHash** dipakai. SimHash mengubah setiap kalimat menjadi sidik jari (*fingerprint*) berupa angka biner 64-bit, di mana **kalimat yang mirip akan punya sidik jari yang mirip juga**—cuma beda sedikit bit.
>
> Pada presentasi ini kami akan menjelaskan empat hal: **workflow sistem**, **korpus yang kami pakai**, **penjelasan kode program**, dan **hasil output beserta demonya**."

---

## Bagian 1 — Penjelasan Workflow Sistem (±2,5 menit)

**Tampilkan:** Diagram Workflow (bisa ambil dari `WORKFLOW_SISTEM.md`).

> "Pertama, kita lihat dulu **workflow** atau alur kerja programnya dari awal sampai akhir. Alurnya kami susun mengikuti 17 langkah di panduan Tugas A, dan kalau diringkas ada **5 tahap utama**:
>
> **Tahap pertama: Bersihkan dan pecah teks.**  
> Program membaca file `.txt`, lalu semua hurufnya diubah jadi huruf kecil (*lowercase*) dan spasinya dirapikan. Tujuannya supaya kata *'Pemerintah'* di awal kalimat dan *'pemerintah'* di tengah kalimat tidak dianggap dua kata berbeda. Setelah itu, dokumen dipecah per **kalimat** dan masing-masing dikasih ID, misalnya `D1-S1` artinya Dokumen 1 Kalimat 1, supaya nanti gampang melacak kalimat mana yang mirip dengan kalimat mana.
>
> **Tahap kedua: Pecah jadi kata (shingle) dan hitung frekuensinya.**  
> Tiap kalimat dibuang tanda bacanya lalu dipecah menjadi kata-kata (disebut *shingle* **unigram**, dan program kami juga mendukung **bigram** alias pasangan 2 kata). Lalu program menghitung **TF** (*term frequency*), yaitu berapa kali tiap kata muncul di kalimat itu. Kata yang muncul lebih sering otomatis punya bobot suara lebih besar.
>
> **Tahap ketiga: Bikin Sidik Jari 64-bit dengan SimHash.**  
> Setiap kata diubah dulu jadi kode biner 64-bit yang unik memakai SHA-256. Nah, bagian inti SimHash gampang dibayangkan seperti **kotak suara (voting)**:
> - Kita siapkan 64 kotak kosong bernama **Vektor V**, awalnya semua nol.
> - Setiap kata ikut voting di ke-64 kotak itu: kalau bit kata tersebut angka **`1`**, kotaknya ditambah **`+tf`**; kalau bit-nya angka **`0`**, kotaknya dikurangi **`-tf`**.
> - Setelah semua kata dalam satu kalimat selesai voting, kita lihat hasil akhirnya: kotak yang angkanya **positif** (`> 0`) jadi bit **`1`**, sedangkan yang **nol atau negatif** jadi bit **`0`**.
> - Jadilah **fingerprint 64-bit** untuk satu kalimat. Karena kalimat yang mirip isinya sebagian besar katanya sama, hasil voting-nya hampir sama, jadi bit yang berbeda cuma sedikit.
>
> **Tahap keempat: Bandingkan kalimat dengan Jarak Hamming dan Rotasi-Sortir.**  
> Untuk tahu seberapa mirip dua kalimat, kita bandingkan fingerprint-nya dengan operasi **XOR**, lalu hitung ada berapa bit yang berbeda—itulah **Jarak Hamming**.
> - Beda `0` bit = kalimat persis sama.
> - Beda `1` sampai `12` bit = kalimat hampir mirip.
> - Beda sekitar `32` bit (separuh dari 64 bit) = dua kalimat sama sekali tidak berhubungan.
>
> Selain membandingkan semua pasangan kalimat satu per satu (*brute force*), program juga menjalankan teknik **rotasi bit dan sortir**. Idenya: semua fingerprint digabung, disortir dari kecil ke besar, lalu cukup dicek tetangga terdekatnya saja. Supaya pasangan mirip yang kebetulan bedanya di bit paling kiri tidak terpisah jauh saat disortir, bit-nya **diputar melingkar 2 bit ke kiri** berulang kali lalu disortir ulang. Diputar melingkar tidak mengubah jarak Hamming, tapi bikin pasangan mirip jadi bersebelahan.
>
> **Tahap kelima: Keputusan Dokumen dan Bonus 5%.**  
> Dari jarak terdekat tiap kalimat, kalau jaraknya `<= 12` bit (artinya minimal 81% bit-nya sama), kalimat itu dianggap mirip. Lalu dihitung persentase kalimat mirip dari kedua dokumen untuk menentukan apakah dua dokumen itu **DUPLIKAT**, **HAMPIR DUPLIKAT**, **SEBAGIAN MIRIP**, atau **BERBEDA**. Sebagai **bonus 5%**, program juga menghitung persentase kalimat yang jaraknya sangat minimal (`<= 2` bit) dan menyimpan semua rekapnya ke file `hasil_deteksi.csv`."

---

## Bagian 2 — Penjelasan Korpus yang Dipakai (±1,5 menit)

**Tampilkan:** Daftar 7 file di folder `korpus/` (bisa buka sekilas isi `doc1_asli.txt` dan `doc3_hampir_duplikat.txt`).

> "Kedua, kami jelaskan **korpus uji** yang kami pakai di folder `korpus/`. Saat ini ada **7 dokumen teks (`.txt`)** yang sengaja kami rancang untuk menguji **semua skenario** deteksi duplikat:
>
> 1. **`doc1_asli.txt` (7 kalimat)** — Ini dokumen acuan utama, isinya berita tentang program bank sampah digital.
> 2. **`doc2_salinan_persis.txt` (7 kalimat)** — Ini salinan *copy-paste* 100% persis dari `doc1`, untuk menguji kategori **DUPLIKAT (identik)**.
> 3. **`doc3_hampir_duplikat.txt` (7 kalimat)** — Isinya sama dengan `doc1`, tapi beberapa kata kami ubah pakai sinonim atau dihapus sedikit. Misalnya kata *'untuk'* jadi *'bagi'*, *'melalui'* jadi *'lewat'*, *'dapat'* jadi *'bisa'*, lalu kata *'hari'* dan *'secara'* dihapus. Ini untuk menguji **HAMPIR DUPLIKAT**.
> 4. **`doc4_sebagian_dipakai.txt` (7 kalimat)** — Di sini kami ambil **4 kalimat** dari `doc1`, lalu **urutannya kami acak** dan kami selipkan 3 kalimat baru. Tujuannya untuk membuktikan apakah sistem tetap bisa mendeteksi penyalinan sebagian walau urutan kalimatnya dibolak-balik.
> 5. **`doc5_banjir_asli.txt` (6 kalimat)** dan **`doc7_banjir_hampir_duplikat.txt` (6 kalimat)** — Ini pasangan berita topik lain (tentang banjir dan longsor), di mana `doc7` hanya mengganti 2 kata sinonim dari `doc5` (*'wilayah' → 'kawasan'* dan *'hingga' → 'sampai'*). Jadi selain bank sampah, kita punya pasangan uji hampir duplikat yang kedua.
> 6. **`doc6_belajar_pemrograman.txt` (5 kalimat)** — Ini dokumen topik yang benar-benar beda (tentang belajar Python), untuk memastikan sistem tidak salah menuduh dokumen berbeda sebagai mirip.
>
> *(Catatan jujur untuk dosen)* Sebagai catatan, ke-7 file ini adalah korpus uji buatan untuk memastikan purwarupa kami berjalan akurat di semua skenario. Untuk pengumpulan final saat UAS nanti, kami akan menggantinya dengan minimal 5 artikel berita asli dari situs web lengkap dengan catatan URL sumbernya sesuai panduan tugas."

---

## Bagian 3 — Penjelasan Kode Program `simhash_dup.py` (±2,5 menit)

**Tampilkan:** Buka file `simhash_dup.py` di editor dan scroll santai ke fungsi-fungsi utamanya (tidak perlu baca semua baris).

> "Ketiga, mari kita lihat **kode programnya** di `simhash_dup.py`. Semua logika kami tulis dalam **satu file Python murni** tanpa perlu install library tambahan—hanya memakai modul bawaan Python seperti `re`, `hashlib`, `collections`, `csv`, dan `argparse`.
>
> Supaya mudah dipahami, kode ini kami bagi menjadi beberapa fungsi kecil sesuai urutan workflow tadi:
>
> 1. **Preprocessing (`normalisasi`, `segmentasi_kalimat`, `tokenisasi`, `buat_shingle` — baris 39–72):**
>    - `normalisasi()` hanya menjalankan `.lower()` dan merapikan spasi dengan regex.
>    - `segmentasi_kalimat()` memecah teks setelah tanda `. ! ?` yang diikuti spasi, lalu memberi ID `D1-S1`, `D1-S2`, dan seterusnya.
>    - `buat_shingle()` secara default menghasilkan unigram (`n=1`), tapi kalau kita jalankan dengan `--shingle 2`, fungsinya otomatis menggabungkan 2 kata berurutan jadi bigram.
>
> 2. **Hashing Stabil (`hash_shingle` — baris 78–85):**
>    - Di sini kami mengubah kata menjadi angka 64-bit memakai `hashlib.sha256`, lalu dipotong diambil 64 bit terakhirnya dengan operasi `& ((1 << b) - 1)`.
>    - Kenapa kami tidak pakai fungsi `hash()` bawaan Python? Karena nilai `hash()` Python selalu diacak ulang setiap kali program dijalankan, sehingga fingerprint-nya tidak konsisten. Dengan SHA-256, kata yang sama pasti selalu mendapat angka hash yang sama.
>
> 3. **Inti SimHash (`simhash_dari_bobot` — baris 95–106):**
>    - Fungsinya pendek sekali, cuma sekitar 10 baris.
>    - Pertama membuat list `V` berisi 64 angka nol.
>    - Lalu loop ke setiap kata dan setiap bit hash-nya: kalau bit `'1'` ditambah bobot `w` (`tf`), kalau `'0'` dikurangi `w`.
>    - Di baris terakhirnya, semua elemen `V` yang `> 0` diubah jadi `'1'`, sisanya jadi `'0'`, lalu dikembalikan sebagai angka fingerprint.
>
> 4. **Jarak Hamming & Rotasi-Sortir (`hamming`, `rotasi_kiri`, `kandidat_rotasi` — baris 133–180):**
>    - `hamming(x, y)` cuma satu baris: `bin(x ^ y).count("1")`. Operator `^` itu XOR, lalu `.count("1")` menghitung jumlah bit yang berbeda.
>    - `rotasi_kiri(x, r, b)` menggeser bit ke kiri sebanyak `r` bit dan memasukkan kembali bit yang keluar di kiri ke posisi paling kanan.
>    - `kandidat_rotasi()` menggabungkan semua fingerprint Dokumen A dan B, lalu mengulang 32 putaran (geser 2 bit tiap putaran untuk 64 bit): putar → sortir berdasarkan nilai desimal → cek 3 tetangga terdekatnya. Kalau beda dokumen dan jarak Hamming-nya `<= threshold`, langsung disimpan sebagai pasangan kandidat.
>
> 5. **Pengambilan Keputusan & Output (`bandingkan` & `main` — baris 186–356):**
>    - `bandingkan()` mencari jarak terdekat tiap kalimat A ke B dan sebaliknya, menghitung persentase kalimat mirip, menghitung **bonus 5%** (`persen_minimal` untuk jarak `<= 2` bit dan `kemiripan_bit` rata-rata), lalu menentukan label keputusannya.
>    - Di `main()`, semua parameter—seperti `--bits`, `--shingle`, `--threshold`, `--min-threshold`, dan `--detail`—bisa diubah langsung lewat terminal tanpa perlu mengedit kodenya."

---

## Bagian 4 — Demo Langsung & Penjelasan Output (±3,5 menit)

**Tampilkan:** Terminal (font dibesarkan supaya audiens bisa membaca angka-angkanya).

### Demo A — Validasi Hitung Manual 8-bit (`--demo`)

**Jalankan di terminal:**
```bash
python simhash_dup.py --demo
```

> "Sekarang kita lihat **hasil outputnya** langsung di terminal. Pertama, kami jalankan mode `--demo` untuk membuktikan perhitungan SimHash kami cocok dengan contoh manual **'Malam lebaran' 8-bit** yang ada di slide kuliah."

*(Tunjuk output di terminal)*

> "Bisa dilihat: dari 8 kata beserta nilai `tf` dan hash-nya, program menghasilkan **Vektor V** `[-10, 10, 0, -4, 0, -2, 2, 4]`.
> Perhatikan posisi yang nilainya **0**: karena aturannya positif jadi `1` dan nol/negatif jadi `0`, maka terbentuk **fingerprint** `01000011` atau desimal **67**.
> Di bawahnya juga terlihat contoh **rotasi kiri 2 bit**: dari desimal `67` berubah jadi `13`, lalu `52`, lalu `208`—nilai desimalnya berubah untuk keperluan sortir, tapi isi bit-nya tetap sama."

---

### Demo B — Penjelasan Output Detail (`doc1` vs `doc3`)

**Jalankan di terminal:**
```bash
python simhash_dup.py korpus/doc1_asli.txt korpus/doc3_hampir_duplikat.txt --detail
```

> "Kedua, kita bandingkan `doc1_asli.txt` dengan `doc3_hampir_duplikat.txt` memakai `--detail` supaya seluruh isi prosesnya kelihatan. Outputnya terbagi menjadi 4 bagian utama:"

*(Scroll pelan sambil menunjuk tiap blok output)*

> **1. Detail Per Kalimat:**  
> "Di bagian atas, program menampilkan setiap kalimat lengkap dengan ID (`D1-S1` sampai `D1-S7` dan `D2-S1` sampai `D2-S7`), daftar token, bobot `tf`, isi Vektor `V`, dan fingerprint 64-bit-nya dalam bentuk biner dan desimal."
>
> **2. Matriks Jarak Hamming:**  
> "Nah, yang paling gampang dibaca ada di **Matriks Jarak Hamming** ini. Baris adalah kalimat Dokumen 1, kolom adalah kalimat Dokumen 2.
> - Coba lihat **garis diagonalnya**: angkanya kecil semua, yaitu **`10, 7, 4, 0, 0, 8, 12`**.
>   - Kalimat 4 dan 5 jaraknya **0** karena memang tidak diubah sama sekali.
>   - Kalimat 3 cuma ganti satu kata (*dapat → bisa*), jaraknya hanya **4 bit** dari 64 bit.
>   - Kalimat 1, 2, 6, 7 yang mengalami ganti sinonim atau hapus 1 kata jaraknya antara **7 sampai 12 bit**.
> - Sekarang bandingkan dengan angka **di luar diagonal** (kalimat yang tidak berpasangan): jaraknya jauh semua, di kisaran **17 sampai 37 bit**.
> Dari matriks ini kelihatan jelas sekali bahwa SimHash berhasil memisahkan mana kalimat yang mirip dan mana yang bukan."
>
> **3. Tabel Rotasi + Sortir + Cek Tetangga:**  
> "Di bawah matriks ada tabel pembuktian metode **rotasi-sortir**.
> - Pada putaran ke-0 (sortir awal sebelum diputar), **6 pasangan** mirip sudah langsung bertetangga dan tertangkap.
> - Pada putaran ke-1 (baru diputar 2 bit sekali saja), **1 pasangan** sisanya langsung ketemu, jadi total **7 kandidat**.
> - Di baris bawah tertulis: **7 dari 7 pasangan hasil brute force (100%)** berhasil ditemukan. Artinya, metode rotasi-sortir menangkap hasil yang sama persis dengan *brute force*."
>
> **4. Ringkasan Keputusan & Bonus 5%:**  
> "Di bagian paling bawah adalah kesimpulannya:
> - Dengan ambang `<= 12` bit, semua 7 kalimat di A dan 7 kalimat di B punya pasangan mirip, jadi persentase kalimat mirip **100,0%**.
> - Untuk **BONUS 5%**, persentase fingerprint dengan jarak sangat minimal (`<= 2` bit) adalah **28,6%**. Angka ini masuk akal, karena memang hanya 2 dari 7 kalimat (kalimat 4 dan 5) yang benar-benar identik (jarak 0), sementara 5 kalimat lainnya sudah dimodifikasi sedikit.
> - Kemiripan bit rata-ratanya **90,8%**, sehingga program menyimpulkan: **HAMPIR DUPLIKAT**."

---

### Demo C — Penjelasan Output Detail Kasus BERBEDA (`doc6` vs `doc7`)

**Jalankan di terminal:**
```bash
python simhash_dup.py korpus/doc6_belajar_pemrograman.txt korpus/doc7_banjir_hampir_duplikat.txt --detail
```

> "Ketiga, sebagai pembanding kasus dokumen yang benar-benar **BERBEDA**, kita jalankan `--detail` untuk `doc6_belajar_pemrograman.txt` (5 kalimat tentang belajar Python) melawan `doc7_banjir_hampir_duplikat.txt` (6 kalimat tentang bencana banjir). Mari kita baca tiap blok outputnya dari atas ke bawah:"

*(Scroll pelan sambil menjelaskan blok demi blok)*

> **1. Baris Parameter (paling atas):**  
> "Baris pertama menampilkan pengaturan yang aktif: `b=64 bit`, `shingle=1-gram` (unigram), `ambang kalimat <= 12 bit`, dan `ambang dokumen 80%`."
>
> **2. Detail Per Kalimat (`doc6` = `D1-S1..S5`, `doc7` = `D2-S1..S6`):**  
> "Untuk setiap kalimat, program menampilkan `token`, `tf`, `vektor V`, dan `fingerprint`. Misalnya pada kalimat pertama `[D1-S1]` (*'belajar pemrograman membutuhkan latihan yang konsisten setiap hari'*):
> - Lihat 7 angka awal di `vektor V`: **`-2, 0, -2, 0, 2, 2, 2`**.
> - Karena aturannya angka **positif (`> 0`) menjadi `1`** dan **nol atau negatif (`<= 0`) menjadi `0`**, maka 7 bit awal `fingerprint`-nya langsung terbentuk **`0000111...`**.
> - Di sebelahnya ada angka **desimal** (`1067442204344060064`), yaitu nilai biner 64-bit tersebut yang nanti dipakai saat proses sortir."
>
> **3. Matriks Jarak Hamming:**  
> "Pada tabel matriks jarak Hamming, baris adalah 5 kalimat `doc6` dan kolom adalah 6 kalimat `doc7`. Angka di tiap sel adalah jumlah bit yang berbeda dari 64 bit—contohnya `D1-S1` vs `D2-S1` bedanya **36 bit**.
> Kalau kita lihat seluruh isi tabel, jarak terkecil saja **25 bit** dan terbesar **42 bit**. Semuanya jauh di atas ambang `12` bit, sehingga pada bagian *Pasangan kalimat mirip (jarak <= 12)* tertulis **`(tidak ada)`**."
>
> **4. Tabel Rotasi + Sortir + Cek Tetangga:**  
> "Di tabel rotasi-sortir dari putaran 0 sampai 31, semua baris menunjukkan `0` pasangan baru dan `0` kandidat. Di bawahnya tertulis **`0 dari 0 pasangan hasil brute force (100%)`**—artinya metode rotasi-sortir **100% sepakat** dengan *brute force* bahwa memang tidak ada kalimat mirip, tidak ada *false positive* (salah tuduh)."
>
> **5. Ringkasan Akhir & Penjelasan Angka `58.9%`:**  
> "Di bagian paling bawah terlihat:
> - `kalimat A / B : 5 / 6`, jumlah kalimat mirip `A=0 B=0` → **`persentase kalimat mirip : 0.0%`**.
> - `[BONUS] fingerprint jarak <= 2` juga **`0.0%`**.
> - Nah, mungkin ada yang bertanya: **kenapa `[BONUS] kemiripan bit rata-rata` tetap `58.9%`, bukan `0%`, padahal topiknya beda total?**
>   Jawabannya mudah: karena bit hanya punya dua nilai (`0` atau `1`), dua rangkaian bit acak secara probabilitas pasti **sekitar 50% bit-nya sama secara kebetulan** (beda ~32 dari 64 bit). Lalu karena rumus mengambil **jarak paling kecil** tiap kalimat terhadap 5–6 kalimat lawannya (di sini rata-rata 26,3 bit beda), maka bit yang cocok menjadi sekitar **58,9%**. Jadi kisaran **50%–63%** adalah hal yang sangat wajar untuk dua dokumen yang berbeda total, berbeda jauh dengan dokumen hampir duplikat yang di atas **90%**.
> - Karena `persentase kalimat mirip = 0.0%` (`< 40%`), program menyimpulkan: **`BERBEDA`**."

*(Ringkasan singkat siap ucap untuk `doc6` vs `doc7`)*:
> "Singkatnya, untuk `doc6` (belajar pemrograman) dan `doc7` (banjir), jarak Hamming seluruh pasangan kalimatnya jauh di angka 25–42 bit sehingga tidak ada satu pun yang lolos ambang 12 bit. Baik *brute force* maupun rotasi-sortir sama-sama menemukan 0 pasangan mirip (100% konsisten), dan kemiripan bit rata-rata 58,9% adalah batas wajar kecocokan bit acak—sehingga sistem menyimpulkan kedua dokumen **BERBEDA**."

---

### Demo D — Output Semua Pasangan Korpus & File CSV

**Jalankan di terminal:**
```bash
python simhash_dup.py
```

> "Terakhir, kalau kita jalankan `python simhash_dup.py` tanpa menyebut nama file, program otomatis membandingkan **semua pasangan** di folder `korpus/`—dari 7 dokumen menghasilkan 21 pasangan—dan mengekspor ringkasannya ke **`hasil_deteksi.csv`**."

*(Tunjuk ringkasan di terminal atau buka `hasil_deteksi.csv`)*

> "Dari 21 pasangan itu, hasilnya akurat di semua kategori:
> - **`doc1` vs `doc2`** (salinan persis): kalimat mirip **100%**, bonus jarak `<= 2` juga **100%** → **DUPLIKAT (identik)**.
> - **`doc1` vs `doc3`** dan **`doc5` vs `doc7`** (ganti sinonim ringan): kalimat mirip **100%**, kemiripan bit **90,8%** dan **96,9%** → **HAMPIR DUPLIKAT**.
> - **`doc1` vs `doc4`** (4 kalimat disalin lalu diacak urutannya): tepat 4 kalimat terdeteksi mirip (**57,1%**, bonus **57,1%**) → **SEBAGIAN MIRIP (indikasi penyalinan sebagian)**. Ini membuktikan sistem tidak tertipu oleh pengacakan urutan kalimat.
> - **Pasangan beda topik** (misal bank sampah vs banjir vs belajar pemrograman): kalimat mirip **0%**, bonus **0%**, kemiripan bit sekitar **59%–63%** → **BERBEDA**."

*(Opsional jika waktu cukup atau ditanya dosen soal parameter)*
```bash
python simhash_dup.py korpus/doc1_asli.txt korpus/doc3_hampir_duplikat.txt --threshold 8
```
> "Dan kalau ambang batas kita perketat lewat terminal—misalnya `--threshold 8`—hasil `doc1` vs `doc3` langsung berubah jadi **71,4% (SEBAGIAN MIRIP)** karena kalimat yang jaraknya 10 dan 12 tidak lagi lolos. Ini menunjukkan pemilihan ambang sangat memengaruhi sensitivitas deteksi."

---

## Penutup (±30 detik)

> "Sebagai penutup, kami juga mencatat beberapa keterbatasan purwarupa saat ini: pemecahan kalimat masih berbasis tanda baca sederhana (sehingga singkatan seperti *'dr.'* bisa ikut terpecah), belum ada *stopword removal* atau *stemming*, dan SimHash bekerja pada kesamaan kata sehingga belum menangkap parafrase total yang mengganti seluruh kosakata.
>
> Menuju pengumpulan akhir di UAS, kami akan mengganti korpus uji dengan minimal 5 artikel berita asli dari web lengkap dengan URL sumbernya serta melengkapi data kelompok di `ReadMe.txt`.
>
> Demikian presentasi dari kelompok kami. Terima kasih atas perhatiannya, silakan jika ada pertanyaan atau masukan dari Ibu Lucia dan teman-teman."

---

## Cheat Sheet Perintah Terminal (Siap Copy-Paste Saat Demo)

```bash
# 1. Validasi manual 8-bit ("Malam lebaran" dari slide kuliah)
python simhash_dup.py --demo

# 2. Detail lengkap perbandingan Hampir Duplikat (matriks Hamming + rotasi-sortir + bonus)
python simhash_dup.py korpus/doc1_asli.txt korpus/doc3_hampir_duplikat.txt --detail

# 3. Detail lengkap perbandingan kasus BERBEDA (doc6 belajar pemrograman vs doc7 banjir)
python simhash_dup.py korpus/doc6_belajar_pemrograman.txt korpus/doc7_banjir_hampir_duplikat.txt --detail

# 4. Bandingkan semua 7 dokumen di korpus/ (21 pasangan) + simpan hasil_deteksi.csv
python simhash_dup.py

# 5. (Opsional jika diminta dosen) Uji ganti parameter ambang atau bigram
python simhash_dup.py korpus/doc1_asli.txt korpus/doc3_hampir_duplikat.txt --threshold 8
python simhash_dup.py korpus/doc1_asli.txt korpus/doc3_hampir_duplikat.txt --shingle 2
```
