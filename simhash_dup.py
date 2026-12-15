#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tugas Pemrograman Akhir ForTex (IT9443) - Tugas A
Deteksi Duplikat / Hampir Duplikat dengan SimHash + Hamming Distance

Alur (mengikuti urutan soal):
  1. Normalisasi teks (huruf kecil)
  2. Segmentasi kalimat + beri ID tiap kalimat
  3. Shingle unigram (token) per kalimat
  4. Hash tiap shingle -> bilangan desimal (b bit)
  5. Hitung tf tiap shingle (bobot)
  6. Vektor V (b dimensi): bit 1 -> +tf, bit 0 -> -tf
  7. Fingerprint kalimat: V>0 -> 1, selain itu 0
  8. Jarak Hamming (XOR + popcount) tiap kalimat A vs tiap kalimat B
  9. Rotasi bit + sortir + cek tetangga (kandidat pasangan mirip)
 10. Ambang -> kalimat mirip -> keputusan duplikat / hampir duplikat
 11. BONUS: persentase kemiripan dari fingerprint dengan jarak Hamming minimal

Contoh pakai:
  python simhash_dup.py                         # bandingkan semua pasangan di folder korpus/
  python simhash_dup.py korpus/doc1_asli.txt korpus/doc3_hampir_duplikat.txt --detail
  python simhash_dup.py --demo                  # contoh hitung manual "Malam lebaran" (8 bit)
"""
import argparse
import csv
import glob
import hashlib
import itertools
import os
import re
import sys
from collections import Counter


# --------------------------------------------------------------------------
# 1. NORMALISASI
# --------------------------------------------------------------------------
def normalisasi(teks):
    """Ubah semua huruf menjadi huruf kecil & rapikan spasi."""
    teks = teks.lower()
    teks = re.sub(r"\s+", " ", teks)
    return teks.strip()


# --------------------------------------------------------------------------
# 2. SEGMENTASI KALIMAT + ID
# --------------------------------------------------------------------------
def segmentasi_kalimat(teks, kode_dok):
    """Pecah teks jadi kalimat (batas: . ! ? diikuti spasi). Beri id: <kode>-S<n>."""
    potongan = re.split(r"(?<=[.!?])\s+", teks)
    hasil = []
    for n, kal in enumerate([p.strip() for p in potongan if p.strip()], start=1):
        hasil.append({"id": f"{kode_dok}-S{n}", "teks": kal})
    return hasil


# --------------------------------------------------------------------------
# 3. TOKEN & SHINGLE
# --------------------------------------------------------------------------
def tokenisasi(kalimat):
    """Ambil token berupa huruf/angka saja (tanda baca dibuang)."""
    return re.findall(r"[a-z0-9]+", kalimat)


def buat_shingle(tokens, n=1):
    """n=1 -> unigram (default soal). n=2 -> bigram, dst."""
    if n <= 1:
        return list(tokens)
    if len(tokens) < n:
        return [" ".join(tokens)] if tokens else []
    return [" ".join(tokens[i:i + n]) for i in range(len(tokens) - n + 1)]


# --------------------------------------------------------------------------
# 4. HASH SHINGLE -> DESIMAL (b bit)
# --------------------------------------------------------------------------
def hash_shingle(shingle, b):
    """
    String -> bilangan desimal b bit.
    Memakai SHA-256 (hashlib), bukan hash() bawaan Python, karena hash()
    nilainya berubah tiap program dijalankan (PYTHONHASHSEED acak).
    """
    h = int(hashlib.sha256(shingle.encode("utf-8")).hexdigest(), 16)
    return h & ((1 << b) - 1)


def ke_biner(nilai, b):
    return format(nilai, f"0{b}b")


# --------------------------------------------------------------------------
# 5-7. TF, VEKTOR V, FINGERPRINT KALIMAT
# --------------------------------------------------------------------------
def simhash_dari_bobot(bobot_hash, b):
    """
    bobot_hash: list (nilai_hash_desimal, bobot)
    Return: (fingerprint_int, vektor_V)
    """
    V = [0] * b
    for nilai, w in bobot_hash:
        bits = ke_biner(nilai, b)
        for i, ch in enumerate(bits):
            V[i] += w if ch == "1" else -w
    fp_bits = "".join("1" if x > 0 else "0" for x in V)
    return int(fp_bits, 2), V


def fingerprint_kalimat(kalimat, b, n_shingle=1):
    tokens = tokenisasi(kalimat)
    shingles = buat_shingle(tokens, n_shingle)
    tf = Counter(shingles)                                    # langkah 5: tf
    bobot_hash = [(hash_shingle(s, b), w) for s, w in tf.items()]  # langkah 4
    fp, V = simhash_dari_bobot(bobot_hash, b)                 # langkah 6-7
    return {"tokens": tokens, "tf": tf, "V": V, "fp": fp}


def proses_teks(mentah, kode, b=64, n_shingle=1):
    """Proses teks mentah string menjadi daftar kalimat beserta Vektor V dan fingerprint."""
    teks = normalisasi(mentah)
    out = []
    for k in segmentasi_kalimat(teks, kode):
        info = fingerprint_kalimat(k["teks"], b, n_shingle)
        info.update(k)
        out.append(info)
    return out


def proses_dokumen(path, kode, b, n_shingle):
    with open(path, encoding="utf-8") as f:
        mentah = f.read()
    return proses_teks(mentah, kode, b, n_shingle)


# --------------------------------------------------------------------------
# 8. JARAK HAMMING
# --------------------------------------------------------------------------
def hamming(x, y):
    """XOR lalu hitung jumlah bit 1 (popcount)."""
    return bin(x ^ y).count("1")


def matriks_hamming(A, B):
    return [[hamming(a["fp"], bk["fp"]) for bk in B] for a in A]


# --------------------------------------------------------------------------
# 9. ROTASI BIT + SORTIR + CEK TETANGGA
# --------------------------------------------------------------------------
def rotasi_kiri(x, r, b):
    """Geser kiri r bit; bit yang keluar di kiri masuk lagi di kanan (rotasi)."""
    r %= b
    mask = (1 << b) - 1
    return ((x << r) | (x >> (b - r))) & mask


def kandidat_rotasi(A, B, b, step, window, T, log=None, max_iter=3, detail_iterasi=None):
    """
    Gabungkan fingerprint A & B, lalu ulangi hingga max_iter iterasi (default 3):
    rotasi -> update desimal -> sortir kecil ke besar -> cek tetangga.
    Jarak Hamming TIDAK berubah oleh rotasi, tapi pasangan yang mirip jadi
    bersebelahan setelah disortir, sehingga tak perlu bandingkan semua pasangan.
    Return: himpunan pasangan (i, j) yang jaraknya <= T.
    """
    item = [(a["fp"], "A", i, a["id"], a["teks"]) for i, a in enumerate(A)] + \
           [(bk["fp"], "B", j, bk["id"], bk["teks"]) for j, bk in enumerate(B)]
    ditemukan = set()
    batas_penuh = max(1, b // step)
    putaran = batas_penuh if (max_iter is None or max_iter <= 0) else min(max_iter, batas_penuh)

    for p in range(putaran):
        geser = step * p
        rot = [
            (rotasi_kiri(fp, geser, b), src, idx, fp, cid, teks)
            for fp, src, idx, cid, teks in item
        ]
        rot.sort(key=lambda t: t[0])

        pasangan_baru = []
        for k in range(len(rot)):
            for m in range(1, window + 1):
                if k + m >= len(rot):
                    break
                u, v = rot[k], rot[k + m]
                if u[1] == v[1]:
                    continue
                if u[1] == "A":
                    ia, ib = u[2], v[2]
                    fp_a, fp_b = u[3], v[3]
                else:
                    ia, ib = v[2], u[2]
                    fp_a, fp_b = v[3], u[3]
                dist = hamming(fp_a, fp_b)
                if dist <= T and (ia, ib) not in ditemukan:
                    ditemukan.add((ia, ib))
                    pasangan_baru.append({
                        "ia": ia, "ib": ib,
                        "id_a": A[ia]["id"], "id_b": B[ib]["id"],
                        "teks_a": A[ia]["teks"], "teks_b": B[ib]["teks"],
                        "jarak": dist,
                    })

        baru = len(pasangan_baru)
        if log is not None:
            log.append((p, geser, baru, len(ditemukan)))

        if detail_iterasi is not None:
            daftar_urut = []
            for pos, row in enumerate(rot):
                rot_val, src, idx, fp_asli, cid, teks = row
                jarak_atas = hamming(rot[pos - 1][3], fp_asli) if pos > 0 else None
                beda_dok_atas = (rot[pos - 1][1] != src) if pos > 0 else False
                daftar_urut.append({
                    "indeks_baru": pos + 1,
                    "id": cid,
                    "sumber": src,
                    "teks": teks,
                    "fp_rot_bin": ke_biner(rot_val, b),
                    "desimal_rot": rot_val,
                    "jarak_atas": jarak_atas,
                    "beda_dok_atas": beda_dok_atas,
                })
            if p == 0:
                ket = (
                    f"Sortir awal (geser 0 bit): semua {len(rot)} fingerprint kalimat Dokumen A & B "
                    f"digabung, diurutkan dari nilai desimal terkecil ke terbesar, lalu dicek {window} tetangga terdekat."
                )
            else:
                ket = (
                    f"Rotasi melingkar kiri {geser} bit (tambah {step} bit dari iterasi sebelumnya): "
                    f"nilai desimal diperbarui tanpa mengubah jarak Hamming, disortir ulang, lalu dicek {window} tetangga terdekat."
                )
            detail_iterasi.append({
                "iterasi": p + 1,
                "putaran": p,
                "geser_bit": geser,
                "keterangan": ket,
                "daftar_urut": daftar_urut,
                "pasangan_baru": pasangan_baru,
                "jumlah_baru": baru,
                "total_kandidat": len(ditemukan),
            })
    return ditemukan


# --------------------------------------------------------------------------
# 10-11. KEPUTUSAN DOKUMEN + BONUS PERSENTASE
# --------------------------------------------------------------------------
def bandingkan(A, B, b, T, T_min, step, window, ambang_dok, max_iter=3):
    M = matriks_hamming(A, B)
    nA, nB = len(A), len(B)

    pasangan = {(i, j) for i in range(nA) for j in range(nB) if M[i][j] <= T}
    terbaik_A = [min(range(nB), key=lambda j: M[i][j]) for i in range(nA)]
    terbaik_B = [min(range(nA), key=lambda i: M[i][j]) for j in range(nB)]
    dA = [M[i][terbaik_A[i]] for i in range(nA)]
    dB = [M[terbaik_B[j]][j] for j in range(nB)]

    mirip_A = sum(1 for d in dA if d <= T)
    mirip_B = sum(1 for d in dB if d <= T)
    persen_mirip = (mirip_A + mirip_B) / (nA + nB)

    # BONUS: fingerprint dengan jarak Hamming sangat minimal (<= T_min)
    minimal_A = sum(1 for d in dA if d <= T_min)
    minimal_B = sum(1 for d in dB if d <= T_min)
    persen_minimal = (minimal_A + minimal_B) / (nA + nB)
    kemiripan_bit = 1 - (sum(dA) + sum(dB)) / (b * (nA + nB))

    identik = all(d == 0 for d in dA + dB)
    if identik:
        label = "DUPLIKAT (identik)"
    elif persen_mirip >= ambang_dok:
        label = "HAMPIR DUPLIKAT"
    elif persen_mirip >= 0.4:
        label = "SEBAGIAN MIRIP (indikasi penyalinan sebagian)"
    else:
        label = "BERBEDA"

    log = []
    detail_iterasi = []
    kand = kandidat_rotasi(A, B, b, step, window, T, log, max_iter=max_iter, detail_iterasi=detail_iterasi)
    return {
        "M": M, "pasangan": pasangan, "kand": kand, "log": log,
        "detail_iterasi": detail_iterasi, "jumlah_iterasi": len(detail_iterasi),
        "dA": dA, "dB": dB, "terbaik_A": terbaik_A, "terbaik_B": terbaik_B,
        "mirip_A": mirip_A, "mirip_B": mirip_B, "nA": nA, "nB": nB,
        "persen_mirip": persen_mirip, "persen_minimal": persen_minimal,
        "kemiripan_bit": kemiripan_bit, "label": label,
    }


# --------------------------------------------------------------------------
# TAMPILAN
# --------------------------------------------------------------------------
def cetak_detail_dokumen(nama, D, b):
    print(f"\n=== Dokumen {nama}: {len(D)} kalimat ===")
    for k in D:
        print(f"[{k['id']}] {k['teks']}")
        print(f"   token      : {k['tokens']}")
        print(f"   tf         : {dict(k['tf'])}")
        print(f"   vektor V   : {k['V']}")
        print(f"   fingerprint: {ke_biner(k['fp'], b)}  (desimal {k['fp']})")


def cetak_detail_pasangan(A, B, r, b, T):
    print("\n--- Matriks jarak Hamming (baris=A, kolom=B) ---")
    print("        " + " ".join(f"{k['id']:>8}" for k in B))
    for i, a in enumerate(A):
        print(f"{a['id']:>8}" + " ".join(f"{r['M'][i][j]:>8}" for j in range(len(B))))
    print(f"\n--- Pasangan kalimat mirip (jarak <= {T}) ---")
    if not r["pasangan"]:
        print("(tidak ada)")
    for i, j in sorted(r["pasangan"]):
        print(f"{A[i]['id']} <-> {B[j]['id']}  jarak={r['M'][i][j]}")
    print(f"\n--- Rotasi + sortir + cek tetangga ({r['jumlah_iterasi']} iterasi) ---")
    print("iterasi | geser(bit) | pasangan baru | total kandidat")
    for p, g, baru, tot in r["log"]:
        print(f"{p + 1:>7} | {g:>10} | {baru:>13} | {tot:>14}")
    cover = len(r["kand"] & r["pasangan"])
    total = len(r["pasangan"])
    pers = (cover / total * 100) if total else 100.0
    print(f"Pasangan ditemukan rotasi-sortir: {cover} dari {total} "
          f"pasangan hasil brute force ({pers:.0f}%)")


def cetak_ringkasan(nama_a, nama_b, r, b, T, T_min):
    print(f"\n{nama_a}  vs  {nama_b}")
    print(f"  kalimat A / B                      : {r['nA']} / {r['nB']}")
    print(f"  kalimat mirip (jarak <= {T:<2})         : A={r['mirip_A']}  B={r['mirip_B']}")
    print(f"  persentase kalimat mirip           : {r['persen_mirip']*100:.1f}%")
    print(f"  fingerprint jarak <= {T_min}            : {r['persen_minimal']*100:.1f}%")
    print(f"  kemiripan bit rata-rata            : {r['kemiripan_bit']*100:.1f}%")
    print(f"  KESIMPULAN                         : {r['label']}")


# --------------------------------------------------------------------------
# DEMO: contoh hitung manual di slide "Now Your Turn" (8 bit)
# --------------------------------------------------------------------------
def demo():
    b = 8
    print("DEMO 'Malam lebaran' (8 bit) - nilai hash diberikan di slide\n")
    data = [("malam", 1, 75), ("lebaran", 1, 101), ("bulan", 2, 70),
            ("kuburan", 2, 121), ("purnama", 1, 126), ("menerangi", 1, 99),
            ("dekat", 1, 67), ("hutan", 1, 73)]
    print(f"{'kata':<10}{'tf':>3}  {'hash':>4}  biner")
    for kata, w, h in data:
        print(f"{kata:<10}{w:>3}  {h:>4}  {ke_biner(h, b)}")
    fp, V = simhash_dari_bobot([(h, w) for _, w, h in data], b)
    print("\nVektor V     :", V)
    print("Fingerprint  :", ke_biner(fp, b), f"(desimal {fp})")
    print("\nRotasi kiri 2 bit (berulang):")
    cur = fp
    for p in range(4):
        print(f"  rotasi {2*p:>2} bit -> {ke_biner(cur, b)}  desimal {cur}")
        cur = rotasi_kiri(cur, 2, b)


# --------------------------------------------------------------------------
# MAIN
# --------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Deteksi duplikat/hampir duplikat dengan SimHash")
    ap.add_argument("berkas", nargs="*", help="0 berkas = semua pasangan di korpus/; 2 berkas = bandingkan keduanya")
    ap.add_argument("--korpus", default="korpus", help="folder korpus (default: korpus)")
    ap.add_argument("--bits", type=int, default=64, help="panjang fingerprint b (default 64)")
    ap.add_argument("--shingle", type=int, default=1, help="ukuran shingle: 1=unigram, 2=bigram")
    ap.add_argument("--threshold", type=int, default=12, help="ambang jarak Hamming kalimat mirip (default 12 untuk 64 bit, setara kemiripan bit >= 81%%)")
    ap.add_argument("--min-threshold", type=int, default=2, help="jarak 'sangat minimal' untuk bonus (default 2)")
    ap.add_argument("--doc-threshold", type=float, default=0.8, help="ambang persen kalimat mirip -> hampir duplikat (default 0.8)")
    ap.add_argument("--rot-step", type=int, default=2, help="geser rotasi per putaran (default 2 bit)")
    ap.add_argument("--iterations", type=int, default=3, help="jumlah iterasi rotasi-sortir (default 3)")
    ap.add_argument("--window", type=int, default=3, help="jumlah tetangga yang dicek setelah sortir")
    ap.add_argument("--detail", action="store_true", help="tampilkan tiap langkah (disarankan untuk 2 berkas)")
    ap.add_argument("--demo", action="store_true", help="contoh hitung manual 8 bit dari slide")
    ap.add_argument("--csv", default="hasil_deteksi.csv", help="nama berkas CSV hasil")
    args = ap.parse_args()

    if args.demo:
        demo()
        return

    if len(args.berkas) == 2:
        daftar = list(args.berkas)
    elif len(args.berkas) == 0:
        daftar = sorted(glob.glob(os.path.join(args.korpus, "*.txt")))
    else:
        sys.exit("Beri 0 atau tepat 2 berkas.")
    if len(daftar) < 2:
        sys.exit("Korpus butuh minimal 2 berkas .txt")

    print(f"Parameter: b={args.bits} bit | shingle={args.shingle}-gram | "
          f"ambang kalimat <= {args.threshold} bit | iterasi rotasi={args.iterations} | "
          f"ambang dokumen {args.doc_threshold*100:.0f}%")

    dok = {}
    for n, path in enumerate(daftar, start=1):
        nama = os.path.basename(path)
        dok[nama] = proses_dokumen(path, f"D{n}", args.bits, args.shingle)

    if args.detail:
        for nama, D in dok.items():
            cetak_detail_dokumen(nama, D, args.bits)

    baris_csv = []
    for na, nb in itertools.combinations(dok.keys(), 2):
        r = bandingkan(dok[na], dok[nb], args.bits, args.threshold, args.min_threshold,
                       args.rot_step, args.window, args.doc_threshold, max_iter=args.iterations)
        if args.detail:
            print("\n" + "=" * 70)
            print(f"PERBANDINGAN {na} vs {nb}")
            cetak_detail_pasangan(dok[na], dok[nb], r, args.bits, args.threshold)
        cetak_ringkasan(na, nb, r, args.bits, args.threshold, args.min_threshold)
        baris_csv.append([na, nb, r["nA"], r["nB"], r["mirip_A"], r["mirip_B"],
                          f"{r['persen_mirip']*100:.1f}", f"{r['persen_minimal']*100:.1f}",
                          f"{r['kemiripan_bit']*100:.1f}", r["label"]])

    with open(args.csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["dokumen_A", "dokumen_B", "kalimat_A", "kalimat_B", "mirip_A", "mirip_B",
                    "persen_kalimat_mirip", "persen_jarak_minimal", "kemiripan_bit_rata2", "kesimpulan"])
        w.writerows(baris_csv)
    print(f"\nRingkasan disimpan di: {args.csv}")


if __name__ == "__main__":
    main()
