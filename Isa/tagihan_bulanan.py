from tarif_listrik import (
    TARIF_GOLONGAN,
    hitung_rincian_tagihan,
    normalisasi_golongan,
    pecah_blok_kwh,
    ringkas_rekap_periode,
)


def minta_periode():
    """Meminta periode penagihan agar tidak kosong."""
    while True:
        periode = input("Masukkan periode penagihan (contoh: Desember 2026): ").strip()
        if periode:
            return periode
        print("Periode penagihan tidak boleh kosong.")


def minta_jumlah_pelanggan():
    """Meminta jumlah pelanggan berupa bilangan bulat > 0."""
    while True:
        teks = input("Masukkan jumlah pelanggan: ").strip()
        if not teks.isdigit():
            print("Input tidak valid. Masukkan angka bulat lebih dari 0.")
            continue

        jumlah = int(teks)
        if jumlah <= 0:
            print("Jumlah pelanggan harus lebih dari 0.")
            continue

        return jumlah


def minta_golongan():
    """Meminta golongan daya (case-insensitive) sesuai daftar."""
    daftar_tampil = ", ".join(TARIF_GOLONGAN.keys())
    while True:
        teks = input(f"Masukkan golongan ({daftar_tampil}): ").strip()
        golongan_valid = normalisasi_golongan(teks)
        if golongan_valid is not None:
            return golongan_valid
        print("Golongan tidak valid. Silakan pilih salah satu dari daftar.")


def minta_angka_meter(pesan, batas_minimal=0):
    """Meminta angka meteran (>= batas_minimal) menggunakan perulangan while."""
    while True:
        teks = input(pesan).strip().replace(",", ".")
        try:
            nilai = float(teks)
        except ValueError:
            print("Input tidak valid. Masukkan angka yang benar.")
            continue

        if nilai < batas_minimal:
            print(f"Nilai meter harus >= {batas_minimal}.")
            continue

        return nilai


def minta_status_bayar():
    """Meminta status keterlambatan bayar: 'Tepat Waktu' atau 'Terlambat'."""
    while True:
        teks = input("Status pembayaran (Tepat Waktu / Terlambat): ").strip().lower()
        if teks == "tepat waktu":
            return "Tepat Waktu"
        if teks == "terlambat":
            return "Terlambat"
        print("Input tidak valid. Ketik 'Tepat Waktu' atau 'Terlambat'.")


def format_angka(nilai):
    """Memformat angka agar mudah dibaca (tanpa desimal berlebih jika bulat)."""
    if float(nilai).is_integer():
        return f"{int(nilai):,}"
    return f"{nilai:,.2f}"


def cetak_struk_pelanggan(periode, nomor, golongan, meter_lalu, meter_ini, total_kwh, blok_kwh, rincian, status_bayar):
    """Menampilkan rincian struk tagihan per pelanggan."""
    kwh_b1, kwh_b2, kwh_b3 = blok_kwh
    biaya_b1, biaya_b2, biaya_b3, biaya_beban, nominal_ppj, denda, total_tagihan = rincian

    print("\n" + "-" * 48)
    print(f"STRUK TAGIHAN PELANGGAN #{nomor} - {periode}")
    print("-" * 48)
    print(f"Golongan          : {golongan}")
    print(f"Meter Bulan Lalu  : {format_angka(meter_lalu)} kWh")
    print(f"Meter Bulan Ini   : {format_angka(meter_ini)} kWh")
    print(f"Total Pemakaian   : {format_angka(total_kwh)} kWh")
    print(f"  - Blok 1 (0-60) : {format_angka(kwh_b1)} kWh -> Rp {format_angka(biaya_b1)}")
    print(f"  - Blok 2 (61-200): {format_angka(kwh_b2)} kWh -> Rp {format_angka(biaya_b2)}")
    print(f"  - Blok 3 (>200) : {format_angka(kwh_b3)} kWh -> Rp {format_angka(biaya_b3)}")
    print(f"Biaya Beban       : Rp {format_angka(biaya_beban)}")
    print(f"PPJ               : Rp {format_angka(nominal_ppj)}")
    print(f"Status Bayar      : {status_bayar}")
    print(f"Denda             : Rp {format_angka(denda)}")
    print("-" * 48)
    print(f"TOTAL TAGIHAN     : Rp {format_angka(total_tagihan)}")
    print("-" * 48)


def cetak_rekap_akhir(periode, ringkasan):
    """Menampilkan rekapitulasi akhir periode."""
    (
        jumlah_pelanggan,
        total_kwh,
        total_biaya_dan_beban,
        total_ppj,
        total_denda,
        grand_total,
    ) = ringkasan

    print("\n" + "=" * 48)
    print(f"REKAPITULASI AKHIR PERIODE: {periode}")
    print("=" * 48)
    print(f"Jumlah Pelanggan Terlayani : {jumlah_pelanggan}")
    print(f"Total kWh Terpakai         : {format_angka(total_kwh)} kWh")
    print(f"Total Biaya Pemakaian&Beban: Rp {format_angka(total_biaya_dan_beban)}")
    print(f"Total PPJ Terkumpul        : Rp {format_angka(total_ppj)}")
    print(f"Total Denda Keterlambatan  : Rp {format_angka(total_denda)}")
    print("=" * 48)
    print(f"GRAND TOTAL TAGIHAN        : Rp {format_angka(grand_total)}")
    print("=" * 48)


def main():
    print("=== KALKULATOR TAGIHAN LISTRIK BULANAN ===")
    periode = minta_periode()
    jumlah_pelanggan = minta_jumlah_pelanggan()
    data_periode = []

    for nomor in range(1, jumlah_pelanggan + 1):
        print(f"\n--- Input Data Pelanggan ke-{nomor} ---")
        golongan = minta_golongan()
        meter_lalu = minta_angka_meter("Masukkan nilai meter bulan lalu (>= 0): ", batas_minimal=0)
        meter_ini = minta_angka_meter(
            f"Masukkan nilai meter bulan ini (>= {format_angka(meter_lalu)}): ",
            batas_minimal=meter_lalu,
        )
        status_bayar = minta_status_bayar()

        total_kwh = meter_ini - meter_lalu
        kwh_b1, kwh_b2, kwh_b3 = pecah_blok_kwh(total_kwh)
        biaya_b1, biaya_b2, biaya_b3, biaya_beban, nominal_ppj, denda, total_tagihan = hitung_rincian_tagihan(
            golongan=golongan,
            kwh_b1=kwh_b1,
            kwh_b2=kwh_b2,
            kwh_b3=kwh_b3,
            status_bayar=status_bayar,
        )

        rincian_tuple = (biaya_b1, biaya_b2, biaya_b3, biaya_beban, nominal_ppj, denda, total_tagihan)
        cetak_struk_pelanggan(
            periode=periode,
            nomor=nomor,
            golongan=golongan,
            meter_lalu=meter_lalu,
            meter_ini=meter_ini,
            total_kwh=total_kwh,
            blok_kwh=(kwh_b1, kwh_b2, kwh_b3),
            rincian=rincian_tuple,
            status_bayar=status_bayar,
        )

        data_periode.append(
            {
                "total_kwh": total_kwh,
                "biaya_pemakaian": biaya_b1 + biaya_b2 + biaya_b3,
                "biaya_beban": biaya_beban,
                "nominal_ppj": nominal_ppj,
                "denda": denda,
                "total_tagihan": total_tagihan,
            }
        )

    ringkasan = ringkas_rekap_periode(data_periode)
    cetak_rekap_akhir(periode, ringkasan)


if __name__ == "__main__":
    main()
