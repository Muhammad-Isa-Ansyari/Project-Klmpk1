from tarif_listrik import DATA_GOLONGAN, cetak_struk, hitung_tagihan_listrik


def minta_jumlah_pelanggan():
    """Meminta jumlah pelanggan dengan validasi input berulang (while)."""
    while True:
        teks = input("Masukkan jumlah pelanggan: ").strip()
        if not teks.isdigit():
            print("Input tidak valid. Masukkan angka bulat positif (contoh: 2).")
            continue

        jumlah = int(teks)
        if jumlah <= 0:
            print("Jumlah pelanggan harus lebih dari 0.")
            continue

        return jumlah


def minta_nama_pelanggan(urutan):
    """Meminta nama pelanggan agar tidak kosong (while)."""
    while True:
        nama = input(f"Nama pelanggan ke-{urutan}: ").strip()
        if nama:
            return nama
        print("Nama pelanggan tidak boleh kosong.")


def minta_golongan():
    """Meminta pilihan golongan pelanggan dengan validasi berulang (while)."""
    daftar_golongan = list(DATA_GOLONGAN.keys())
    while True:
        print("Golongan tersedia:", ", ".join(daftar_golongan))
        golongan = input("Pilih golongan: ").strip()
        if golongan in DATA_GOLONGAN:
            return golongan
        print("Golongan tidak dikenal. Silakan pilih sesuai daftar.")


def minta_kwh():
    """Meminta pemakaian kWh dengan validasi angka >= 0 (while)."""
    while True:
        teks = input("Masukkan pemakaian kWh: ").strip().replace(",", ".")
        try:
            kwh = float(teks)
        except ValueError:
            print("Input tidak valid. Masukkan angka (contoh: 250 atau 185.5).")
            continue

        if kwh < 0:
            print("Pemakaian kWh tidak boleh negatif.")
            continue

        return kwh


def minta_status_terlambat():
    """Meminta status keterlambatan bayar (y/n) dengan validasi berulang (while)."""
    while True:
        jawab = input("Apakah pembayaran terlambat? (y/n): ").strip().lower()
        if jawab in ("y", "ya", "true", "1"):
            return True
        if jawab in ("n", "tidak", "false", "0"):
            return False
        print("Input tidak valid. Ketik 'y' untuk ya atau 'n' untuk tidak.")


def cetak_rekap_periode(daftar_hasil):
    """Menampilkan rekapitulasi total tagihan untuk seluruh pelanggan."""
    total_pelanggan = len(daftar_hasil)
    total_kwh_periode = 0
    total_biaya_kwh_periode = 0
    total_beban_periode = 0
    total_ppj_periode = 0
    total_denda_periode = 0
    total_tagihan_periode = 0

    for item in daftar_hasil:
        total_kwh_periode += item["kwh"]
        total_biaya_kwh_periode += item["biaya_kwh"]
        total_beban_periode += item["biaya_beban"]
        total_ppj_periode += item["ppj"]
        total_denda_periode += item["denda"]
        total_tagihan_periode += item["total_tagihan"]

    print("\n" + "=" * 44)
    print("REKAPITULASI TOTAL TAGIHAN PERIODE")
    print("=" * 44)
    print(f"Jumlah Pelanggan   : {total_pelanggan}")
    print(f"Total Pemakaian kWh : {total_kwh_periode:,.2f} kWh")
    print(f"Total Biaya kWh    : Rp {total_biaya_kwh_periode:,.2f}")
    print(f"Total Biaya Beban  : Rp {total_beban_periode:,.2f}")
    print(f"Total PPJ          : Rp {total_ppj_periode:,.2f}")
    print(f"Total Denda        : Rp {total_denda_periode:,.2f}")
    print("-" * 44)
    print(f"GRAND TOTAL TAGIHAN: Rp {total_tagihan_periode:,.2f}")
    print("=" * 44)


def jalankan_tagihan_bulanan():
    """Alur utama program tagihan bulanan multi-pelanggan."""
    print("=== PROGRAM TAGIHAN LISTRIK BULANAN ===")
    jumlah_pelanggan = minta_jumlah_pelanggan()
    hasil_semua_pelanggan = []

    # Iterasi multi-pelanggan menggunakan for
    for i in range(1, jumlah_pelanggan + 1):
        print(f"\n--- Input Data Pelanggan #{i} ---")
        nama = minta_nama_pelanggan(i)
        golongan = minta_golongan()
        kwh = minta_kwh()
        terlambat = minta_status_terlambat()

        total_tagihan, biaya_kwh, ppj, denda, biaya_beban, rincian = hitung_tagihan_listrik(
            golongan=golongan,
            kwh=kwh,
            terlambat=terlambat,
        )

        # Tampilan rincian struk tagihan per pelanggan
        print(f"\nPelanggan     : {nama}")
        cetak_struk(rincian)

        # Simpan data pelanggan untuk rekapitulasi periode
        data_pelanggan = dict(rincian)
        data_pelanggan["nama"] = nama
        hasil_semua_pelanggan.append(data_pelanggan)

    # Rekapitulasi total periode
    cetak_rekap_periode(hasil_semua_pelanggan)


if __name__ == "__main__":
    jalankan_tagihan_bulanan()
