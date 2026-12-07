"""
=====================================================================
 SISTEM ANALISIS DATA CUACA
 Proyek Akhir MK Bahasa Pemrograman - Kelompok 4
=====================================================================
 Program interaktif (Terminal) untuk mengolah dan menganalisis data
 cuaca: temperatur, kelembapan udara, dan curah hujan.

 Menu:
   1. Input Data
   2. Pengolahan Data
   3. Analisis Data
   4. Visualisasi
   0. Keluar

 Library: matplotlib (pip install matplotlib)
=====================================================================
"""

import csv
import io
import math
import os
import re
import urllib.request

try:
    import matplotlib.pyplot as plt
    ADA_MATPLOTLIB = True
except ImportError:
    ADA_MATPLOTLIB = False

try:
    import openpyxl          # untuk membaca file Excel (.xlsx)
    ADA_OPENPYXL = True
except ImportError:
    ADA_OPENPYXL = False

# ---------------------------------------------------------------------
# PENYIMPANAN DATA (global)
# Setiap pengamatan berupa dictionary:
#   {"waktu": str, "suhu": float, "lembap": float, "hujan": float}
# ---------------------------------------------------------------------
data_cuaca = []

# Konfigurasi parameter: kunci, nama tampilan, satuan
PARAMETER = [
    ("suhu", "Temperatur", "°C"),
    ("lembap", "Kelembapan", "%"),
    ("hujan", "Curah Hujan", "mm"),
]


# =====================================================================
# FUNGSI BANTU
# =====================================================================
def garis(karakter="=", panjang=62):
    print(karakter * panjang)


def judul(teks):
    print()
    garis()
    print(teks.center(62))
    garis()


def baca_angka(pesan, minimum=None, maksimum=None):
    """Meminta input angka (float) sampai valid dan berada dalam rentang."""
    while True:
        teks = input(pesan).strip().replace(",", ".")
        try:
            nilai = float(teks)
        except ValueError:
            print("  [!] Input harus berupa angka. Coba lagi.")
            continue
        if minimum is not None and nilai < minimum:
            print(f"  [!] Nilai tidak boleh kurang dari {minimum}.")
            continue
        if maksimum is not None and nilai > maksimum:
            print(f"  [!] Nilai tidak boleh lebih dari {maksimum}.")
            continue
        return nilai


def baca_pilihan(pesan, pilihan_valid):
    """Meminta input menu sampai sesuai dengan salah satu pilihan valid."""
    while True:
        pilihan = input(pesan).strip()
        if pilihan in pilihan_valid:
            return pilihan
        print("  [!] Pilihan tidak valid.")


def tekan_enter():
    input("\nTekan ENTER untuk kembali ke menu...")


def data_kosong(minimal=1):
    """Cek apakah data cukup. Mengembalikan True bila data kurang."""
    if len(data_cuaca) < minimal:
        print(f"\n  [!] Data belum cukup (minimal {minimal} pengamatan).")
        print("      Silakan isi data dulu melalui menu 1 (Input Data).")
        return True
    return False


def ambil_nilai(kunci):
    """Mengambil semua nilai suatu parameter menjadi list."""
    return [d[kunci] for d in data_cuaca]


def ambil_waktu():
    return [d["waktu"] for d in data_cuaca]


def korelasi_pearson(x, y):
    """Menghitung koefisien korelasi Pearson (r) antara dua list.
    Mengembalikan None jika tidak bisa dihitung (data < 2 / variansi 0)."""
    n = len(x)
    if n < 2:
        return None
    rata_x = sum(x) / n
    rata_y = sum(y) / n
    pembilang = sum((a - rata_x) * (b - rata_y) for a, b in zip(x, y))
    penyebut_x = sum((a - rata_x) ** 2 for a in x)
    penyebut_y = sum((b - rata_y) ** 2 for b in y)
    penyebut = math.sqrt(penyebut_x * penyebut_y)
    if penyebut == 0:
        return None
    return pembilang / penyebut


def regresi_linear(x, y):
    """Menghitung garis regresi y = a + b*x. Mengembalikan (a, b) atau None."""
    n = len(x)
    rata_x = sum(x) / n
    rata_y = sum(y) / n
    penyebut = sum((a - rata_x) ** 2 for a in x)
    if penyebut == 0:
        return None
    b = sum((p - rata_x) * (q - rata_y) for p, q in zip(x, y)) / penyebut
    a = rata_y - b * rata_x
    return a, b


# =====================================================================
# MENU 1 : INPUT DATA
# =====================================================================
def tambah_data_manual():
    judul("TAMBAH DATA PENGAMATAN")
    print("Ketik 'selesai' pada kolom waktu jika sudah cukup.\n")
    while True:
        waktu = input(f"Waktu/tanggal pengamatan ke-{len(data_cuaca) + 1} "
                      "(mis. 01/12 atau Senin): ").strip()
        if waktu.lower() == "selesai":
            break
        if waktu == "":
            print("  [!] Waktu pengamatan tidak boleh kosong.")
            continue
        suhu = baca_angka("  Temperatur (°C)       : ", -50, 60)
        lembap = baca_angka("  Kelembapan udara (%)  : ", 0, 100)
        hujan = baca_angka("  Curah hujan (mm)      : ", 0)
        data_cuaca.append({"waktu": waktu, "suhu": suhu,
                           "lembap": lembap, "hujan": hujan})
        print("  -> Data tersimpan.\n")


def muat_data_contoh():
    """Mengisi data contoh 10 hari agar program mudah didemokan."""
    contoh = [
        ("01 Des", 27.5, 82, 5.2),
        ("02 Des", 28.1, 80, 2.0),
        ("03 Des", 29.3, 75, 0.0),
        ("04 Des", 30.2, 70, 0.0),
        ("05 Des", 31.0, 68, 0.0),
        ("06 Des", 29.8, 74, 1.5),
        ("07 Des", 27.2, 85, 12.4),
        ("08 Des", 26.8, 88, 20.1),
        ("09 Des", 28.4, 79, 3.3),
        ("10 Des", 29.9, 72, 0.0),
    ]
    data_cuaca.clear()
    for w, s, k, h in contoh:
        data_cuaca.append({"waktu": w, "suhu": s, "lembap": k, "hujan": h})
    print(f"\n  -> {len(contoh)} data contoh berhasil dimuat.")


def lihat_data():
    judul("DATA CUACA TERSIMPAN")
    if data_kosong():
        return
    print(f"{'No':<4}{'Waktu':<14}{'Suhu (°C)':>11}"
          f"{'Lembap (%)':>13}{'Hujan (mm)':>13}")
    garis("-")
    for i, d in enumerate(data_cuaca, start=1):
        print(f"{i:<4}{d['waktu']:<14}{d['suhu']:>11.1f}"
              f"{d['lembap']:>13.1f}{d['hujan']:>13.1f}")
    garis("-")
    print(f"Total pengamatan: {len(data_cuaca)}")


def hapus_data():
    if data_kosong():
        return
    lihat_data()
    print("\n  1. Hapus satu data (berdasarkan nomor)")
    print("  2. Hapus semua data")
    print("  0. Batal")
    pilihan = baca_pilihan("Pilih: ", ["0", "1", "2"])
    if pilihan == "1":
        nomor = int(baca_angka("Nomor data yang dihapus: ", 1, len(data_cuaca)))
        dihapus = data_cuaca.pop(nomor - 1)
        print(f"  -> Data '{dihapus['waktu']}' dihapus.")
    elif pilihan == "2":
        yakin = input("Yakin hapus semua data? (y/n): ").strip().lower()
        if yakin == "y":
            data_cuaca.clear()
            print("  -> Semua data dihapus.")


# ---------------------------------------------------------------------
# IMPOR DATA DARI FILE (CSV / EXCEL) DAN GOOGLE SHEETS
# Format tabel yang diharapkan (baris pertama = judul kolom):
#   waktu | suhu | kelembapan | curah hujan
# ---------------------------------------------------------------------
# Nama kolom yang diterima (huruf besar/kecil tidak berpengaruh)
NAMA_KOLOM = {
    "waktu": ["waktu", "tanggal", "hari", "date"],
    "suhu": ["suhu", "temperatur", "temperature", "temp"],
    "lembap": ["kelembapan", "kelembaban", "lembap", "humidity"],
    "hujan": ["curah hujan", "curah_hujan", "hujan", "rainfall"],
}


def cari_kolom(header):
    """Mencocokkan judul kolom di file dengan kolom yang dibutuhkan.
    Mengembalikan dict {kunci: nomor_kolom}."""
    peta = {}
    for nomor, nama in enumerate(header):
        nama_bersih = str(nama).strip().lower()
        for kunci, alias in NAMA_KOLOM.items():
            if nama_bersih in alias and kunci not in peta:
                peta[kunci] = nomor
    return peta


def ke_angka(nilai):
    """Mengubah isi sel menjadi float (mendukung koma desimal)."""
    return float(str(nilai).strip().replace(",", "."))


def ke_teks_waktu(nilai):
    """Sel tanggal di Excel berupa objek datetime -> ubah ke teks."""
    if hasattr(nilai, "strftime"):
        return nilai.strftime("%d/%m/%Y")
    return str(nilai).strip()


def baca_csv_teks(teks):
    """Membaca teks CSV menjadi list baris. Pemisah , ; atau tab
    dideteksi otomatis (Excel versi Indonesia sering memakai ;)."""
    try:
        dialek = csv.Sniffer().sniff(teks[:2048], delimiters=",;\t")
    except csv.Error:
        dialek = csv.excel
    return list(csv.reader(io.StringIO(teks), dialek))


def baca_file(path):
    """Membaca file .csv atau .xlsx menjadi list baris (baris 1 = header)."""
    ekstensi = os.path.splitext(path)[1].lower()
    if ekstensi == ".csv":
        with open(path, encoding="utf-8-sig") as f:
            return baca_csv_teks(f.read())
    if ekstensi in (".xlsx", ".xlsm"):
        if not ADA_OPENPYXL:
            raise RuntimeError("Library openpyxl belum terpasang. "
                               "Jalankan: pip install openpyxl")
        buku = openpyxl.load_workbook(path, data_only=True)
        sheet = buku.active                      # sheet yang sedang aktif
        return [list(baris) for baris in sheet.iter_rows(values_only=True)]
    raise RuntimeError("Format file harus .csv atau .xlsx")


def baca_google_sheets(url):
    """Mengunduh Google Sheets sebagai CSV. Sheet harus dibagikan dengan
    akses 'Siapa saja yang memiliki link' (minimal Viewer)."""
    cocok = re.search(r"/spreadsheets/d/([a-zA-Z0-9_-]+)", url)
    if not cocok:
        raise RuntimeError("Link bukan link Google Sheets yang valid.")
    id_sheet = cocok.group(1)
    gid = re.search(r"gid=(\d+)", url)           # tab/sheet tertentu
    url_csv = (f"https://docs.google.com/spreadsheets/d/{id_sheet}"
               f"/export?format=csv&gid={gid.group(1) if gid else 0}")
    with urllib.request.urlopen(url_csv, timeout=15) as respon:
        teks = respon.read().decode("utf-8-sig")
    if teks.lstrip().lower().startswith("<!doctype html"):
        raise RuntimeError("Sheet tidak bisa diakses. Pastikan akses "
                           "dibagikan ke 'Siapa saja yang memiliki link'.")
    return baca_csv_teks(teks)


def proses_baris(baris):
    """Mengubah list baris (hasil baca file) menjadi list data cuaca.
    Baris yang tidak valid dilewati dan dilaporkan."""
    if len(baris) < 2:
        raise RuntimeError("File kosong atau hanya berisi judul kolom.")
    peta = cari_kolom(baris[0])
    kurang = [k for k in NAMA_KOLOM if k not in peta]
    if kurang:
        raise RuntimeError("Kolom tidak ditemukan: " + ", ".join(kurang) +
                           ".\n      Judul kolom yang dibaca: " +
                           ", ".join(str(x) for x in baris[0]))
    hasil, dilewati = [], []
    for nomor, isi in enumerate(baris[1:], start=2):   # nomor baris di file
        if not any(str(sel).strip() for sel in isi if sel is not None):
            continue                                    # baris kosong
        try:
            suhu = ke_angka(isi[peta["suhu"]])
            lembap = ke_angka(isi[peta["lembap"]])
            hujan = ke_angka(isi[peta["hujan"]])
            waktu = ke_teks_waktu(isi[peta["waktu"]])
            if not (-50 <= suhu <= 60 and 0 <= lembap <= 100 and hujan >= 0):
                raise ValueError("nilai di luar rentang")
            if waktu == "":
                raise ValueError("waktu kosong")
        except (ValueError, IndexError):
            dilewati.append(nomor)
            continue
        hasil.append({"waktu": waktu, "suhu": suhu,
                      "lembap": lembap, "hujan": hujan})
    return hasil, dilewati


def simpan_hasil_impor(baris):
    """Memasukkan hasil impor ke data_cuaca (ganti atau tambahkan)."""
    try:
        hasil, dilewati = proses_baris(baris)
    except RuntimeError as pesan:
        print(f"\n  [!] {pesan}")
        return
    if not hasil:
        print("\n  [!] Tidak ada baris data yang valid.")
        return
    if data_cuaca:
        print(f"\n  Sudah ada {len(data_cuaca)} data di memori.")
        print("  g = ganti data lama   t = tambahkan ke data lama")
        if baca_pilihan("  Pilih (g/t): ", ["g", "t"]) == "g":
            data_cuaca.clear()
    data_cuaca.extend(hasil)
    print(f"\n  -> {len(hasil)} data berhasil diimpor.")
    if dilewati:
        print(f"  [!] {len(dilewati)} baris dilewati karena tidak valid "
              f"(baris ke-{', '.join(str(n) for n in dilewati)} di file).")


def impor_dari_file():
    judul("IMPOR DARI FILE EXCEL / CSV")
    print("Format: baris 1 = judul kolom (waktu, suhu, kelembapan, "
          "curah hujan)")
    path = input("Lokasi file (.xlsx / .csv), kosongkan untuk batal: ").strip()
    path = path.strip('"').strip("'")     # buang tanda kutip hasil copy path
    if path == "":
        return
    if not os.path.isfile(path):
        print(f"\n  [!] File '{path}' tidak ditemukan.")
        return
    try:
        baris = baca_file(path)
    except Exception as err:
        print(f"\n  [!] Gagal membaca file: {err}")
        return
    simpan_hasil_impor(baris)


def impor_dari_google_sheets():
    judul("IMPOR DARI GOOGLE SHEETS")
    print("Syarat: akses sheet = 'Siapa saja yang memiliki link' (Viewer)")
    url = input("Tempel link Google Sheets, kosongkan untuk batal: ").strip()
    if url == "":
        return
    try:
        baris = baca_google_sheets(url)
    except Exception as err:
        print(f"\n  [!] Gagal mengambil data: {err}")
        print("      Cek koneksi internet dan pengaturan berbagi sheet.")
        return
    simpan_hasil_impor(baris)


def menu_input():
    while True:
        judul("MENU 1 : INPUT DATA")
        print("  1. Tambah data manual")
        print("  2. Muat data contoh (10 hari)")
        print("  3. Impor dari file Excel / CSV")
        print("  4. Impor dari Google Sheets (link)")
        print("  5. Lihat data")
        print("  6. Hapus data")
        print("  0. Kembali ke menu utama")
        pilihan = baca_pilihan("Pilih menu: ",
                               ["0", "1", "2", "3", "4", "5", "6"])
        if pilihan == "1":
            tambah_data_manual()
        elif pilihan == "2":
            muat_data_contoh()
        elif pilihan == "3":
            impor_dari_file()
            tekan_enter()
        elif pilihan == "4":
            impor_dari_google_sheets()
            tekan_enter()
        elif pilihan == "5":
            lihat_data()
            tekan_enter()
        elif pilihan == "6":
            hapus_data()
        else:
            break


# =====================================================================
# MENU 2 : PENGOLAHAN DATA
# =====================================================================
def tampilkan_statistik():
    """Rata-rata, maksimum, minimum setiap parameter."""
    judul("STATISTIK DASAR")
    print(f"{'Parameter':<14}{'Rata-rata':>12}{'Maksimum':>12}{'Minimum':>12}")
    garis("-")
    for kunci, nama, satuan in PARAMETER:
        nilai = ambil_nilai(kunci)
        rata = sum(nilai) / len(nilai)
        print(f"{nama + ' (' + satuan + ')':<14}"
              f"{rata:>12.2f}{max(nilai):>12.2f}{min(nilai):>12.2f}")
    garis("-")
    total_hujan = sum(ambil_nilai("hujan"))
    print(f"Total curah hujan selama pengamatan : {total_hujan:.1f} mm")


def tampilkan_perubahan():
    """Perubahan nilai setiap parameter dibanding pengamatan sebelumnya."""
    judul("PERUBAHAN ANTAR PENGAMATAN")
    if len(data_cuaca) < 2:
        print("  [!] Perubahan butuh minimal 2 pengamatan.")
        return
    print(f"{'Waktu':<14}{'Δ Suhu':>12}{'Δ Lembap':>12}{'Δ Hujan':>12}")
    garis("-")
    for i in range(1, len(data_cuaca)):
        sekarang, sebelum = data_cuaca[i], data_cuaca[i - 1]
        print(f"{sekarang['waktu']:<14}"
              f"{sekarang['suhu'] - sebelum['suhu']:>+12.1f}"
              f"{sekarang['lembap'] - sebelum['lembap']:>+12.1f}"
              f"{sekarang['hujan'] - sebelum['hujan']:>+12.1f}")
    garis("-")
    awal, akhir = data_cuaca[0], data_cuaca[-1]
    print("Perubahan total (pengamatan terakhir - pertama):")
    print(f"  Temperatur  : {akhir['suhu'] - awal['suhu']:+.1f} °C")
    print(f"  Kelembapan  : {akhir['lembap'] - awal['lembap']:+.1f} %")
    print(f"  Curah hujan : {akhir['hujan'] - awal['hujan']:+.1f} mm")


def menu_pengolahan():
    judul("MENU 2 : PENGOLAHAN DATA")
    if data_kosong():
        tekan_enter()
        return
    tampilkan_statistik()
    tampilkan_perubahan()
    tekan_enter()


# =====================================================================
# MENU 3 : ANALISIS DATA
# =====================================================================
def interpretasi_korelasi(r):
    kekuatan = abs(r)
    if kekuatan >= 0.7:
        tingkat = "KUAT"
    elif kekuatan >= 0.4:
        tingkat = "SEDANG"
    else:
        tingkat = "LEMAH"
    if r > 0:
        arah = "positif (suhu naik -> kelembapan cenderung naik)"
    elif r < 0:
        arah = "negatif (suhu naik -> kelembapan cenderung turun)"
    else:
        arah = "tidak ada arah"
    return tingkat, arah


def menu_analisis():
    judul("MENU 3 : ANALISIS DATA")
    if data_kosong():
        tekan_enter()
        return

    # --- Mencari hari dengan nilai tertinggi ---
    print("\n[A] Pengamatan dengan nilai ekstrem")
    garis("-")
    for kunci, nama, satuan in PARAMETER:
        nilai = ambil_nilai(kunci)
        tertinggi = max(nilai)
        # bisa saja ada lebih dari satu hari dengan nilai yang sama
        hari = [d["waktu"] for d in data_cuaca if d[kunci] == tertinggi]
        print(f"  {nama} tertinggi : {tertinggi:.1f} {satuan} "
              f"pada {', '.join(hari)}")

    suhu_min = min(ambil_nilai("suhu"))
    hari_dingin = [d["waktu"] for d in data_cuaca if d["suhu"] == suhu_min]
    print(f"  Temperatur terendah  : {suhu_min:.1f} °C pada {', '.join(hari_dingin)}")

    # --- Hari hujan ---
    jumlah_hujan = sum(1 for d in data_cuaca if d["hujan"] > 0)
    print("\n[B] Kondisi hujan")
    garis("-")
    print(f"  Hari hujan       : {jumlah_hujan} dari {len(data_cuaca)} pengamatan")
    print(f"  Hari tidak hujan : {len(data_cuaca) - jumlah_hujan}")

    # --- Hubungan suhu & kelembapan ---
    print("\n[C] Hubungan temperatur dan kelembapan")
    garis("-")
    suhu = ambil_nilai("suhu")
    lembap = ambil_nilai("lembap")
    r = korelasi_pearson(suhu, lembap)
    if r is None:
        print("  Korelasi tidak dapat dihitung (data < 2 atau nilai konstan).")
    else:
        tingkat, arah = interpretasi_korelasi(r)
        print(f"  Koefisien korelasi (r) : {r:.3f}")
        print(f"  Kesimpulan             : hubungan {tingkat}, {arah}")
        print(f"  Koefisien determinasi  : r² = {r * r:.3f}")
        reg = regresi_linear(suhu, lembap)
        if reg:
            a, b = reg
            print(f"  Persamaan regresi      : Kelembapan = {a:.2f} {b:+.2f} x Suhu")
    tekan_enter()


# =====================================================================
# MENU 4 : VISUALISASI
# =====================================================================
def grafik_garis(kunci, nama, satuan, warna):
    plt.figure(figsize=(8, 4.5))
    plt.plot(ambil_waktu(), ambil_nilai(kunci), marker="o", color=warna)
    plt.title(f"{nama} terhadap Waktu")
    plt.xlabel("Waktu pengamatan")
    plt.ylabel(f"{nama} ({satuan})")
    plt.xticks(rotation=45)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.show()


def grafik_hubungan():
    suhu = ambil_nilai("suhu")
    lembap = ambil_nilai("lembap")
    plt.figure(figsize=(7, 5))
    plt.scatter(suhu, lembap, color="tab:green", label="Data pengamatan")
    # garis regresi (jika bisa dihitung)
    reg = regresi_linear(suhu, lembap) if len(suhu) >= 2 else None
    if reg:
        a, b = reg
        x_garis = [min(suhu), max(suhu)]
        y_garis = [a + b * x for x in x_garis]
        r = korelasi_pearson(suhu, lembap)
        plt.plot(x_garis, y_garis, color="tab:red",
                 label=f"Regresi (r = {r:.2f})")
    plt.title("Hubungan Temperatur dengan Kelembapan")
    plt.xlabel("Temperatur (°C)")
    plt.ylabel("Kelembapan (%)")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.show()


def menu_visualisasi():
    if not ADA_MATPLOTLIB:
        print("\n  [!] Library matplotlib belum terpasang.")
        print("      Jalankan: pip install matplotlib")
        tekan_enter()
        return
    while True:
        judul("MENU 4 : VISUALISASI")
        if data_kosong():
            tekan_enter()
            return
        print("  1. Grafik temperatur terhadap waktu")
        print("  2. Grafik kelembapan terhadap waktu")
        print("  3. Grafik hubungan temperatur dengan kelembapan")
        print("  4. Tampilkan semua grafik")
        print("  0. Kembali ke menu utama")
        pilihan = baca_pilihan("Pilih grafik: ", ["0", "1", "2", "3", "4"])
        if pilihan == "1":
            grafik_garis("suhu", "Temperatur", "°C", "tab:red")
        elif pilihan == "2":
            grafik_garis("lembap", "Kelembapan", "%", "tab:blue")
        elif pilihan == "3":
            if len(data_cuaca) < 2:
                print("  [!] Butuh minimal 2 pengamatan.")
            else:
                grafik_hubungan()
        elif pilihan == "4":
            grafik_garis("suhu", "Temperatur", "°C", "tab:red")
            grafik_garis("lembap", "Kelembapan", "%", "tab:blue")
            if len(data_cuaca) >= 2:
                grafik_hubungan()
        else:
            break
        print("  (Tutup jendela grafik untuk melanjutkan)")


# =====================================================================
# PROGRAM UTAMA
# =====================================================================
def main():
    while True:
        judul("SISTEM ANALISIS DATA CUACA")
        print(f"  Jumlah data tersimpan : {len(data_cuaca)} pengamatan\n")
        print("  1. Input Data")
        print("  2. Pengolahan Data")
        print("  3. Analisis Data")
        print("  4. Visualisasi")
        print("  0. Keluar")
        garis("-")
        pilihan = baca_pilihan("Pilih menu: ", ["0", "1", "2", "3", "4"])

        if pilihan == "1":
            menu_input()
        elif pilihan == "2":
            menu_pengolahan()
        elif pilihan == "3":
            menu_analisis()
        elif pilihan == "4":
            menu_visualisasi()
        else:
            print("\nTerima kasih telah menggunakan program ini. Sampai jumpa!")
            break


if __name__ == "__main__":
    main()
