# Penjelasan Program Deteksi Duplikat dengan SimHash (Tugas A, ForTex IT9443)

Dokumen ini punya dua bagian: **Bagian 1** menjelaskan kode, **Bagian 2** berisi panduan apa yang dipresentasikan di pertemuan ke-15 dan di demo.

---

## Bagian 1 - Penjelasan Kode

### 1.1 Gambaran besar

Tujuan: menentukan apakah dua dokumen **duplikat** atau **hampir duplikat**.

Idenya: setiap kalimat diubah menjadi "sidik jari" (fingerprint) biner 64 bit. Kalimat yang mirip menghasilkan fingerprint yang mirip, artinya hanya sedikit bit yang berbeda. Jumlah bit berbeda ini disebut **jarak Hamming**. Hash biasa seperti MD5 tidak bisa dipakai, karena satu huruf berubah saja hasilnya berubah total. SimHash dirancang supaya **kemiripan teks terjaga** pada hasil hash (locality preserving).

```
Dokumen -> lowercase -> kalimat (+ID) -> token/shingle -> hash -> tf
        -> vektor V -> fingerprint kalimat -> jarak Hamming A vs B
        -> rotasi + sortir -> ambang -> keputusan duplikat / hampir duplikat
```

### 1.2 Pemetaan langkah soal ke fungsi

| Langkah di soal | Fungsi di `simhash_dup.py` | Penjelasan |
|---|---|---|
| 4. Normalisasi huruf kecil | `normalisasi()` | `teks.lower()` + rapikan spasi |
| 5. Segmentasi kalimat + ID | `segmentasi_kalimat()` | Pecah di `. ! ?` diikuti spasi. ID: `D1-S1`, `D1-S2`, ... (dokumen-kalimat) |
| 6. Shingle unigram | `tokenisasi()`, `buat_shingle()` | Token = huruf/angka saja. `n=1` unigram (default), `n=2` bigram |
| 7. Hash tiap token | `hash_shingle()` | SHA-256 diambil `b` bit terendah, hasilnya bilangan desimal |
| 8. Hitung tf | `Counter(shingles)` di `fingerprint_kalimat()` | tf menjadi **bobot** |
| 9. Ubah hash ke biner b bit | `ke_biner()` | `format(nilai, '064b')` |
| 10. Jumlahkan bobot ke vektor V | `simhash_dari_bobot()` | bit 1 -> `+tf`, bit 0 -> `-tf` |
| 11. Fingerprint kalimat | `simhash_dari_bobot()` | `V[i] > 0` -> 1, selain itu 0 |
| 12-13. Jarak Hamming tiap kalimat A vs B | `hamming()`, `matriks_hamming()` | XOR lalu hitung bit 1 (popcount) |
| 14-15. Rotasi/geser, sortir, hitung ulang | `rotasi_kiri()`, `kandidat_rotasi()` | Rotasi bit, sortir, cek tetangga |
| 16. Ambang -> kalimat mirip -> dokumen duplikat | `bandingkan()` | Jarak <= ambang = mirip; persen kalimat mirip menentukan label |
| 17. Bonus persentase kemiripan | `bandingkan()` | Hitung fingerprint dengan jarak <= `min-threshold` |

### 1.3 Penjelasan tiap bagian

**(a) Normalisasi dan segmentasi**

```python
teks = normalisasi(mentah)                 # "Pemerintah Kota." -> "pemerintah kota."
kalimat = segmentasi_kalimat(teks, "D1")   # [{'id':'D1-S1','teks':'...'}, ...]
```

Regex `(?<=[.!?])\s+` memotong teks setelah tanda akhir kalimat. Tiap kalimat mendapat ID supaya hasil perbandingan bisa ditelusuri ("kalimat D1-S3 mirip dengan D2-S3").

**(b) Hash yang unik dan stabil**

```python
h = int(hashlib.sha256(shingle.encode()).hexdigest(), 16) & ((1 << b) - 1)
```

- SHA-256 menghasilkan nilai yang tersebar merata. Kata berbeda hampir pasti mendapat hash berbeda, sesuai syarat "hash harus unik".
- Kita sengaja **tidak memakai `hash()` bawaan Python**, karena nilainya berganti setiap program dijalankan (hash randomization). Fingerprint jadi tidak bisa dibandingkan antar-eksekusi.
- `& ((1 << b) - 1)` memotong hasil menjadi `b` bit (default 64).

**(c) Vektor V dan fingerprint (inti SimHash)**

Untuk setiap token pada satu kalimat:
1. Ambil hash `b` bit-nya.
2. Untuk tiap posisi bit `i`: kalau bit = 1, `V[i] += tf`; kalau bit = 0, `V[i] -= tf`.

Setelah semua token diproses: `V[i] > 0` menjadi bit `1`, selain itu `0`. Itulah fingerprint kalimat.

Mengapa ini bekerja? Kalimat yang mirip memakai sebagian besar token yang sama, sehingga sebagian besar "suara" (+/-) pada tiap posisi bit sama, dan tanda `V[i]` jarang berbalik. Kalimat yang tidak mirip menghasilkan bit yang kira-kira acak, sehingga jaraknya rata-rata sekitar `b/2`, yaitu 32 bit dari 64.

**(d) Jarak Hamming**

```python
def hamming(x, y):
    return bin(x ^ y).count("1")
```

XOR menghasilkan 1 di setiap posisi yang bitnya berbeda. Jumlah bit 1 itulah jaraknya. Soal mengizinkan fungsi bawaan, dan `bin(...).count("1")` adalah salah satunya.

**(e) Rotasi, sortir, cek tetangga (langkah 14-15)**

Membandingkan semua pasangan butuh O(n^2). Cara lebih hemat:

```python
rotasi_kiri(x, r, b)   # geser kiri r bit, bit yang terbuang kembali masuk dari kanan
```

Tiap putaran, semua fingerprint (A dan B digabung) diputar `step` bit (default 2), disortir, lalu hanya tetangga yang dicek.

- Rotasi **tidak mengubah jarak Hamming** (bit hanya pindah posisi).
- Tetapi rotasi mengubah **urutan sortir**. Dua fingerprint yang hanya beda di bit-bit paling kiri awalnya terpisah jauh setelah sortir, lalu menjadi bersebelahan setelah bit-bit itu diputar ke kanan.
- Karena itu setelah beberapa putaran, hampir semua pasangan mirip pernah bersebelahan. Ini mengikuti contoh di slide (pasangan (2,4), (3,6), (5,8) jadi bersebelahan).

Program menampilkan tabel per putaran: pasangan baru yang ditemukan dan total kandidat. Di akhir ada angka cakupan, misalnya "7 dari 7 pasangan hasil brute force (100%)".

> Catatan jujur untuk presentasi: untuk **2 dokumen kecil**, brute force sudah cepat. Rotasi-sortir baru terasa manfaatnya pada **jutaan** fingerprint. Program menjalankan keduanya. Brute force dipakai sebagai kebenaran dasar, dan rotasi-sortir dipakai untuk menunjukkan bahwa metodenya menemukan pasangan yang sama.

**(f) Keputusan dokumen**

Dari matriks jarak Hamming:

1. Untuk tiap kalimat A, cari jarak ke kalimat B terdekat (dan sebaliknya).
2. Kalimat dianggap **mirip** bila jarak terdekatnya <= `--threshold` (default **12** dari 64 bit, setara kemiripan bit >= 81%, sejalan dengan batas 80-85% pada slide).
3. `persen_mirip = (kalimat A mirip + kalimat B mirip) / (jumlah kalimat A + B)`.
4. Label:

| Kondisi | Label |
|---|---|
| Semua jarak terdekat = 0 | **DUPLIKAT (identik)** |
| persen_mirip >= 80% | **HAMPIR DUPLIKAT** |
| 40% <= persen_mirip < 80% | **SEBAGIAN MIRIP** (indikasi penyalinan sebagian) |
| < 40% | **BERBEDA** |

**(g) Bonus 5%: persentase kemiripan dari jarak minimal**

Soal meminta persentase kemiripan dengan menghitung fingerprint kalimat yang jarak Hamming-nya sangat minimal. Program menghitung dua angka:

- `persen_jarak_minimal_bonus` = persen kalimat yang jarak terdekatnya <= `--min-threshold` (default 2 bit). Ini kalimat yang hampir identik.
- `kemiripan_bit_rata2` = `1 - (total jarak terdekat) / (b x jumlah kalimat)`. Ini kemiripan bit rata-rata.

### 1.4 Contoh hasil pada korpus contoh

Korpus: 7 dokumen (lihat `korpus/`). `b = 64`, unigram, ambang 12.

| Pasangan | % kalimat mirip | Bonus: jarak <= 2 | Kesimpulan |
|---|---|---|---|
| doc1 vs doc2 (salinan persis) | 100% | 100% | DUPLIKAT |
| doc1 vs doc3 (sinonim diganti) | 100% | 28,6% | HAMPIR DUPLIKAT |
| doc1 vs doc4 (4 kalimat dipakai ulang, diacak) | 57,1% | 57,1% | SEBAGIAN MIRIP |
| doc5 vs doc7 (berita banjir ditulis ulang) | 100% | 66,7% | HAMPIR DUPLIKAT |
| doc1 vs doc5/6/7, doc5 vs doc6, dst. | 0% | 0% | BERBEDA |

Contoh matriks jarak Hamming doc1 (baris) vs doc3 (kolom): diagonalnya kecil (0 sampai 12), sedangkan sel di luar diagonal besar (sekitar 17 sampai 37). Pemisahan inilah yang membuat SimHash bekerja.

```
        D2-S1  D2-S2  D2-S3  D2-S4  D2-S5  D2-S6  D2-S7
D1-S1     10     28     19     30     27     17     34
D1-S2     21      7     26     29     28     28     25
D1-S3     21     29      4     27     26     32     23
D1-S4     30     34     27      0     29     33     34
...
```

Pada doc1 vs doc4, kalimat dipakai ulang secara **tidak berurutan**. Perbandingan kalimat-ke-kalimat tetap menemukannya, karena matriks membandingkan semua pasangan kalimat dan tidak bergantung pada urutan.

### 1.5 Contoh hitung manual (mode `--demo`, soal "Now Your Turn")

Teks: *"Malam lebaran. Bulan di atas kuburan. Bulan purnama menerangi kuburan yang di dekat hutan."* Bobot dan hash 8-bit yang diberikan di slide:

| kata | tf | hash | biner |
|---|---|---|---|
| malam | 1 | 75 | 01001011 |
| lebaran | 1 | 101 | 01100101 |
| bulan | 2 | 70 | 01000110 |
| kuburan | 2 | 121 | 01111001 |
| purnama | 1 | 126 | 01111110 |
| menerangi | 1 | 99 | 01100011 |
| dekat | 1 | 67 | 01000011 |
| hutan | 1 | 73 | 01001001 |

Contoh cara menghitung **bit paling kiri** (posisi 0): semua hash di atas bernilai kurang dari 128, sehingga bit paling kiri = 0 untuk semua kata, jadi V[0] = -(1+1+2+2+1+1+1+1) = **-10** -> bit 0.
Hasil lengkap (dari `python simhash_dup.py --demo`):

- Vektor V = `[-10, 10, 0, -4, 0, -2, 2, 4]`
- Fingerprint = `01000011` (desimal 67). Perhatikan V[2] = 0 dan V[4] = 0, sehingga menjadi bit **0** karena aturan "positif -> 1, selain itu 0".
- Rotasi kiri 2 bit: `01000011` -> `00001101` (13) -> `00110100` (52) -> `11010000` (208)

---

## Bagian 2 - Apa yang Dipresentasikan

Bagian ini adalah usulan alur presentasi sekitar 10-15 menit. Sesuaikan dengan waktu yang diberikan dosen.

### 2.1 Alur slide yang disarankan

1. **Masalah dan tujuan (1 menit)**
   Banyak dokumen web mirip atau salinan. Kita perlu mendeteksinya dengan cepat. Hash biasa (MD5/SHA) gagal untuk "hampir sama" karena sangat sensitif.
2. **Korpus mini (1 menit)**
   Tunjukkan 7 dokumen: 1 asli, 1 salinan persis, 1 sinonim diganti, 1 penyalinan sebagian, 1 pasangan berita lain (asli dan ditulis ulang), 1 dokumen tidak berhubungan. Sebutkan sumber URL bila korpus Anda ambil dari web.
3. **Alur SimHash (3 menit)**
   Tampilkan diagram alur di 1.1. Jelaskan satu contoh kecil memakai `--demo` (8 bit) agar penonton melihat "bit 1 tambah bobot, bit 0 kurangi bobot".
4. **Implementasi kode (2 menit)**
   Tunjukkan tabel pemetaan langkah ke fungsi (1.2). Cukup 3 fungsi inti: `simhash_dari_bobot`, `hamming`, `kandidat_rotasi`.
5. **Demo langsung (3-4 menit)**
   Lihat 2.2.
6. **Hasil dan analisis (2 menit)**
   Tabel hasil (1.4), pengaruh ambang, kelebihan dan keterbatasan.
7. **Bonus (1 menit)**
   Jelaskan persentase kemiripan dari fingerprint berjarak minimal.
8. **Kesimpulan**

### 2.2 Skrip demo

```
# 1. contoh hitung manual kecil
python simhash_dup.py --demo

# 2. duplikat persis: semua jarak = 0
python simhash_dup.py korpus/doc1_asli.txt korpus/doc2_salinan_persis.txt

# 3. hampir duplikat, tunjukkan matriks Hamming + rotasi-sortir
python simhash_dup.py korpus/doc1_asli.txt korpus/doc3_hampir_duplikat.txt --detail

# 4. beda topik: semua jarak jauh (sekitar 32)
python simhash_dup.py korpus/doc1_asli.txt korpus/doc5_banjir_asli.txt

# 5. semua pasangan sekaligus
python simhash_dup.py
```

Poin yang ditunjukkan: duplikat jaraknya 0; hampir duplikat jaraknya kecil (0 sampai 12); topik berbeda jaraknya sekitar 32 (setengah dari 64 bit).

### 2.3 Hal yang menarik untuk dijelaskan

- **Mengapa jarak dokumen berbeda sekitar 32?** Bit fingerprint dua teks yang tidak berhubungan bersifat acak, jadi rata-rata separuh bit berbeda.
- **Pengaruh ambang.** Ambang kecil ketat dan melewatkan kalimat yang sedikit diubah. Ambang besar longgar dan bisa menyebabkan salah deteksi. Kalimat pendek lebih sensitif: penggantian satu kata pada kalimat 14 token dapat menghasilkan jarak 13 bit, sehingga di korpus ini ambang diatur ke 12 sesuai batas 80-85% pada slide. Contoh: pada doc1 vs doc3, ambang 12 menghasilkan 100% kalimat mirip (HAMPIR DUPLIKAT), sedangkan ambang 8 turun menjadi 71,4% (SEBAGIAN MIRIP). Coba `--threshold 8` dan `--threshold 20` saat demo.
- **Unigram vs bigram.** `--shingle 2` memakai urutan kata, jadi lebih sensitif terhadap perubahan susunan kalimat.
- **Skalabilitas.** Dengan rotasi-sortir kompleksitas lebih kecil dari O(n^2). Inilah cara Google menyaring miliaran halaman (Google, 2007 pada slide).

### 2.4 Keterbatasan (disebutkan agar presentasi jujur)

- Segmentasi kalimat berbasis tanda baca sederhana dan bisa keliru pada singkatan.
- Tidak ada stopword removal atau stemming. Kata umum seperti "yang" dan "di" ikut menambah kemiripan. Pengembangan: tambahkan stopword removal.
- Parafrase berat (kalimat disusun ulang total) tidak tertangkap oleh SimHash berbasis token, karena itu wilayah pendekatan semantik (embedding).
- Perbandingan per kalimat tidak mengukur panjang dokumen. Satu kalimat dalam dokumen sepanjang 100 kalimat bisa tampak kecil pengaruhnya.

### 2.5 Pertanyaan yang mungkin diajukan dan jawabannya

| Pertanyaan | Jawaban singkat |
|---|---|
| Mengapa tidak pakai MD5? | MD5 sensitif: satu karakter berubah, hash berubah total, jadi tidak bisa mengukur "hampir sama". |
| Mengapa bobot memakai tf? | Kata yang sering muncul lebih mewakili isi kalimat, jadi pengaruhnya pada tanda tiap bit lebih besar. |
| Mengapa bit dengan V = 0 jadi 0? | Aturan soal: bilangan positif -> 1, negatif dan 0 -> 0. |
| Mengapa jarak Hamming tidak berubah saat rotasi? | Semua fingerprint diputar sama, dan bit yang sama hanya berpindah posisi, sehingga jumlah bit berbeda tetap. |
| Mengapa perlu rotasi jika sudah ada brute force? | Brute force O(n^2). Rotasi-sortir hanya membandingkan tetangga, jadi jauh lebih cepat pada data besar. |
| Mengapa b = 64? | Ukuran umum (slide: 32 atau 64 bit). 64 bit memberi resolusi lebih halus dibanding 32. |
| Bagaimana menentukan ambang? | Empiris, bergantung tugas dan data (slide: tidak ada ambang tunggal). Di sini 12 bit (sekitar 81% kemiripan bit), sesuai kisaran 80-85% untuk web crawling. |

### 2.6 Pembagian tugas presentasi (usulan untuk kelompok)

1. Pembuka, masalah, dan korpus
2. Teori SimHash dan jarak Hamming (diagram dan `--demo`)
3. Penjelasan kode dan rotasi-sortir
4. Demo, hasil, bonus, dan kesimpulan

---

## Catatan Integritas Akademik

Korpus pada folder `korpus/` adalah **teks contoh buatan** untuk menguji program. Soal meminta korpus dari situs web, jadi:

1. Ambil minimal 5 dokumen yang benar-benar hampir mirip atau duplikat dari web (misalnya satu berita yang dimuat ulang beberapa media), simpan sebagai `.txt` UTF-8.
2. Taruh di folder `korpus/` (hapus atau ganti dokumen contoh), dan catat URL sumbernya.
3. Pastikan seluruh anggota kelompok **memahami kodenya**. Saat demo, Anda bisa diminta mengubah parameter atau menjelaskan satu fungsi. Pelajari bagian 1 sampai paham, jangan hanya dihafal.
