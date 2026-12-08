"""Program utama kalkulator tagihan listrik bulanan multi-pelanggan."""

from tarif_listrik import (
    hitung_rekap_periode,
    hitung_rincian_tagihan,
    normalisasi_golongan,
    pecah_blok_kwh,
)


def format_rupiah(nilai):
    """Memformat angka bulat menjadi format rupiah dengan pemisah ribuan titik."""
    return f"Rp {nilai:,}".replace(",", ".")


def input_periode():
    """Meminta input periode penagihan yang tidak kosong."""
    while True:
        periode = input("Masukkan periode penagihan (contoh: Desember 2026): ").strip()
        if periode:
            return periode
        print("Periode penagihan tidak boleh kosong. Silakan input ulang.")


def input_jumlah_pelanggan():
    """Meminta jumlah pelanggan berupa bilangan bulat > 0."""
    while True:
        teks_jumlah = input("Masukkan jumlah pelanggan: ").strip()
        try:
            jumlah = int(teks_jumlah)
            if jumlah > 0:
                return jumlah
            print("Jumlah pelanggan harus lebih besar dari 0.")
        except ValueError:
            print("Input tidak valid. Masukkan angka bulat lebih besar dari 0.")


def input_golongan():
    """Meminta golongan daya valid secara case-insensitive."""
    while True:
        raw_golongan = input(
            "Masukkan golongan daya (R1-900 / R1-1300 / R1-2200 / B1-Bisnis): "
        )
        golongan_valid = normalisasi_golongan(raw_golongan)
        if golongan_valid is not None:
            return golongan_valid
        print("Golongan tidak valid. Pilih R1-900, R1-1300, R1-2200, atau B1-Bisnis.")


def input_meter_lalu():
    """Meminta nilai meter bulan lalu (>= 0)."""
    while True:
        teks_meter = input("Masukkan angka meter bulan lalu (>= 0): ").strip()
        try:
            meter_lalu = int(teks_meter)
            if meter_lalu >= 0:
                return meter_lalu
            print("Meter bulan lalu tidak boleh kurang dari 0.")
        except ValueError:
            print("Input tidak valid. Masukkan angka meter bulan lalu.")


def input_meter_ini(meter_lalu):
    """Meminta nilai meter bulan ini (>= meter_lalu)."""
    while True:
        teks_meter = input("Masukkan angka meter bulan ini: ").strip()
        try:
            meter_ini = int(teks_meter)
            if meter_ini >= meter_lalu:
                return meter_ini
            print(
                f"Meter bulan ini ({meter_ini}) tidak boleh lebih kecil dari "
                f"meter bulan lalu ({meter_lalu})."
            )
        except ValueError:
            print("Input tidak valid. Masukkan angka meter bulan ini.")


def input_status_bayar():
    """Meminta status keterlambatan bayar ('Tepat Waktu' atau 'Terlambat')."""
    peta_status = {
        "tepat waktu": "Tepat Waktu",
        "terlambat": "Terlambat",
    }
    while True:
        raw_status = input("Masukkan status pembayaran (Tepat Waktu / Terlambat): ").strip()
        status_valid = peta_status.get(raw_status.lower())
        if status_valid is not None:
            return status_valid
        print("Status tidak valid. Masukkan 'Tepat Waktu' atau 'Terlambat'.")


def tampilkan_struk_pelanggan(nomor_urut, periode, data):
    """Menampilkan rincian tagihan untuk satu pelanggan."""
    print("\n" + "-" * 52)
    print(f"STRUK TAGIHAN LISTRIK - PELANGGAN #{nomor_urut}")
    print(f"Periode          : {periode}")
    print(f"Nama / ID        : {data['nama']}")
    print(f"Golongan Daya    : {data['golongan']}")
    print(f"Status Bayar     : {data['status_bayar']}")
    print(
        f"Meter Lalu / Ini : {data['meter_lalu']:,} / {data['meter_ini']:,} kWh "
        f"(Total: {data['total_kwh']:,} kWh)".replace(",", ".")
    )
    print("-" * 52)
    print(
        f"Blok 1 (0-60 kWh)    : {data['kwh_b1']:3d} kWh -> {format_rupiah(data['biaya_b1'])}"
    )
    print(
        f"Blok 2 (61-200 kWh)  : {data['kwh_b2']:3d} kWh -> {format_rupiah(data['biaya_b2'])}"
    )
    print(
        f"Blok 3 (>200 kWh)    : {data['kwh_b3']:3d} kWh -> {format_rupiah(data['biaya_b3'])}"
    )
    print(f"Biaya Beban          : {format_rupiah(data['biaya_beban'])}")
    print(f"PPJ                  : {format_rupiah(data['nominal_ppj'])}")
    print(f"Denda Keterlambatan  : {format_rupiah(data['denda'])}")
    print("-" * 52)
    print(f"TOTAL TAGIHAN        : {format_rupiah(data['total_tagihan'])}")
    print("-" * 52)


def tampilkan_rekap_periode(periode, daftar_tagihan):
    """Menampilkan rekapitulasi akhir seluruh pelanggan dalam periode."""
    (
        jumlah_pelanggan,
        total_kwh,
        total_pemakaian_dan_beban,
        total_ppj,
        total_denda,
        grand_total,
    ) = hitung_rekap_periode(daftar_tagihan)

    print("\n" + "=" * 56)
    print(f"REKAPITULASI AKHIR PERIODE: {periode.upper()}")
    print("=" * 56)
    print(f"Jumlah Pelanggan Terlayani : {jumlah_pelanggan:,}".replace(",", "."))
    print(f"Total kWh Terpakai         : {total_kwh:,} kWh".replace(",", "."))
    print(f"Total Pemakaian & Beban     : {format_rupiah(total_pemakaian_dan_beban)}")
    print(f"Total PPJ Terkumpul        : {format_rupiah(total_ppj)}")
    print(f"Total Denda Keterlambatan  : {format_rupiah(total_denda)}")
    print("-" * 56)
    print(f"GRAND TOTAL TAGIHAN        : {format_rupiah(grand_total)}")
    print("=" * 56)


def main():
    """Menjalankan alur utama aplikasi penagihan listrik."""
    print("=== KALKULATOR TAGIHAN LISTRIK BULANAN ===")
    periode = input_periode()
    jumlah_pelanggan = input_jumlah_pelanggan()

    daftar_tagihan = []

    for indeks in range(jumlah_pelanggan):
        nomor_urut = indeks + 1
        print(f"\n--- Input Data Pelanggan ke-{nomor_urut} ---")
        nama = input("Masukkan nama/ID pelanggan: ").strip()
        if not nama:
            nama = f"Pelanggan-{nomor_urut}"

        golongan = input_golongan()
        meter_lalu = input_meter_lalu()
        meter_ini = input_meter_ini(meter_lalu)
        status_bayar = input_status_bayar()

        total_kwh = meter_ini - meter_lalu
        kwh_b1, kwh_b2, kwh_b3 = pecah_blok_kwh(total_kwh)
        (
            biaya_b1,
            biaya_b2,
            biaya_b3,
            biaya_beban,
            nominal_ppj,
            denda,
            total_tagihan,
        ) = hitung_rincian_tagihan(golongan, kwh_b1, kwh_b2, kwh_b3, status_bayar)

        data_pelanggan = {
            "nama": nama,
            "golongan": golongan,
            "status_bayar": status_bayar,
            "meter_lalu": meter_lalu,
            "meter_ini": meter_ini,
            "total_kwh": total_kwh,
            "kwh_b1": kwh_b1,
            "kwh_b2": kwh_b2,
            "kwh_b3": kwh_b3,
            "biaya_b1": biaya_b1,
            "biaya_b2": biaya_b2,
            "biaya_b3": biaya_b3,
            "biaya_beban": biaya_beban,
            "nominal_ppj": nominal_ppj,
            "denda": denda,
            "total_tagihan": total_tagihan,
        }
        daftar_tagihan.append(data_pelanggan)
        tampilkan_struk_pelanggan(nomor_urut, periode, data_pelanggan)

    tampilkan_rekap_periode(periode, daftar_tagihan)


if __name__ == "__main__":
    main()