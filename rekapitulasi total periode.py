"""Program utama kalkulator tagihan listrik bulanan dan rekapitulasi periode."""

from tarif_listrik import (
    hitung_rincian_tagihan,
    normalisasi_golongan,
    pecah_blok_kwh,
)


def format_rupiah(nominal):
    """Memformat bilangan bulat menjadi format Rupiah dengan pemisah ribuan titik."""
    return f"Rp {nominal:,}".replace(",", ".")


def format_angka(nilai):
    """Memformat bilangan bulat dengan pemisah ribuan titik."""
    return f"{nilai:,}".replace(",", ".")


def minta_periode():
    """Meminta input periode penagihan yang tidak kosong."""
    while True:
        periode = input("Masukkan periode penagihan (contoh: Desember 2026): ").strip()
        if periode:
            return periode
        print("Periode penagihan tidak boleh kosong. Silakan coba lagi.")


def minta_jumlah_pelanggan():
    """Meminta jumlah pelanggan berupa bilangan bulat > 0."""
    while True:
        teks_jumlah = input("Masukkan jumlah pelanggan: ").strip()
        try:
            jumlah = int(teks_jumlah)
            if jumlah > 0:
                return jumlah
            print("Jumlah pelanggan harus lebih besar dari 0.")
        except ValueError:
            print("Input tidak valid. Masukkan bilangan bulat lebih besar dari 0.")


def minta_golongan():
    """Meminta golongan daya yang valid (case-insensitive)."""
    daftar_valid = "R1-900, R1-1300, R1-2200, B1-Bisnis"
    while True:
        input_gol = input(f"Masukkan golongan daya ({daftar_valid}): ").strip()
        golongan_baku = normalisasi_golongan(input_gol)
        if golongan_baku is not None:
            return golongan_baku
        print(f"Golongan tidak valid. Pilih salah satu dari: {daftar_valid}.")


def minta_angka_meter(prompt_teks, minimal=0):
    """Meminta angka meteran bilangan bulat >= batas minimal."""
    while True:
        teks_meter = input(prompt_teks).strip()
        try:
            nilai_meter = int(teks_meter)
            if nilai_meter >= minimal:
                return nilai_meter
            print(f"Nilai meter harus lebih besar atau sama dengan {minimal}.")
        except ValueError:
            print("Input tidak valid. Masukkan angka meteran berupa bilangan bulat.")


def minta_status_bayar():
    """Meminta status keterlambatan bayar: 'Tepat Waktu' atau 'Terlambat'."""
    peta_status = {
        "tepat waktu": "Tepat Waktu",
        "terlambat": "Terlambat",
    }
    while True:
        input_status = input("Status pembayaran (Tepat Waktu / Terlambat): ").strip()
        status_baku = peta_status.get(input_status.lower())
        if status_baku is not None:
            return status_baku
        print("Status tidak valid. Masukkan 'Tepat Waktu' atau 'Terlambat'.")


def tampilkan_struk_pelanggan(
    nomor_urut,
    golongan,
    meter_lalu,
    meter_ini,
    total_kwh,
    status_bayar,
    rincian_tagihan,
):
    """Menampilkan rincian tagihan untuk satu pelanggan."""
    kwh_b1, kwh_b2, kwh_b3 = pecah_blok_kwh(total_kwh)
    (
        biaya_b1,
        biaya_b2,
        biaya_b3,
        biaya_beban,
        nominal_ppj,
        denda,
        total_tagihan,
    ) = rincian_tagihan

    biaya_pemakaian = biaya_b1 + biaya_b2 + biaya_b3
    subtotal_tagihan = biaya_pemakaian + biaya_beban

    print("\n" + "-" * 52)
    print(f"STRUK TAGIHAN PELANGGAN #{nomor_urut}")
    print("-" * 52)
    print(f"Golongan Daya      : {golongan}")
    print(f"Meter Lalu / Ini   : {format_angka(meter_lalu)} / {format_angka(meter_ini)} kWh")
    print(f"Total Pemakaian     : {format_angka(total_kwh)} kWh")
    print(
        f"  - Blok 1 (<=60)  : {kwh_b1} kWh -> {format_rupiah(biaya_b1)}"
    )
    print(
        f"  - Blok 2 (61-200): {kwh_b2} kWh -> {format_rupiah(biaya_b2)}"
    )
    print(
        f"  - Blok 3 (>200)  : {kwh_b3} kWh -> {format_rupiah(biaya_b3)}"
    )
    print(f"Biaya Pemakaian     : {format_rupiah(biaya_pemakaian)}")
    print(f"Biaya Beban        : {format_rupiah(biaya_beban)}")
    print(f"Subtotal Tagihan   : {format_rupiah(subtotal_tagihan)}")
    print(f"PPJ                : {format_rupiah(nominal_ppj)}")
    print(f"Status Pembayaran  : {status_bayar}")
    print(f"Denda Keterlambatan: {format_rupiah(denda)}")
    print("-" * 52)
    print(f"TOTAL TAGIHAN      : {format_rupiah(total_tagihan)}")
    print("-" * 52)


def ringkas_periode(
    jumlah_pelanggan,
    total_kwh_periode,
    total_pemakaian_dan_beban,
    total_ppj,
    total_denda,
    grand_total,
):
    """Mengembalikan ringkasan rekapitulasi akhir periode dalam bentuk tuple."""
    return (
        jumlah_pelanggan,
        total_kwh_periode,
        total_pemakaian_dan_beban,
        total_ppj,
        total_denda,
        grand_total,
    )


def tampilkan_rekapitulasi_periode(periode, ringkasan):
    """Menampilkan rekapitulasi total tagihan seluruh pelanggan dalam satu periode."""
    (
        jumlah_pelanggan,
        total_kwh_periode,
        total_pemakaian_dan_beban,
        total_ppj,
        total_denda,
        grand_total,
    ) = ringkasan

    print("\n" + "=" * 56)
    print(f"REKAPITULASI AKHIR PERIODE: {periode.upper()}")
    print("=" * 56)
    print(f"Periode Tagihan            : {periode}")
    print(f"Jumlah Pelanggan Terlayani : {format_angka(jumlah_pelanggan)} pelanggan")
    print(f"Total kWh Terpakai         : {format_angka(total_kwh_periode)} kWh")
    print(f"Total Pemakaian & Beban    : {format_rupiah(total_pemakaian_dan_beban)}")
    print(f"Total PPJ Terkumpul        : {format_rupiah(total_ppj)}")
    print(f"Total Denda Keterlambatan  : {format_rupiah(total_denda)}")
    print("-" * 56)
    print(f"GRAND TOTAL TAGIHAN        : {format_rupiah(grand_total)}")
    print("=" * 56)


def main():
    """Menjalankan alur utama input, perhitungan, dan rekapitulasi periode."""
    print("=== KALKULATOR TAGIHAN LISTRIK BULANAN ===")
    periode = minta_periode()
    jumlah_pelanggan = minta_jumlah_pelanggan()

    total_kwh_periode = 0
    total_pemakaian_dan_beban = 0
    total_ppj = 0
    total_denda = 0
    grand_total = 0

    for indeks in range(jumlah_pelanggan):
        nomor_urut = indeks + 1
        print(f"\n--- Input Data Pelanggan #{nomor_urut} ---")

        golongan = minta_golongan()
        meter_lalu = minta_angka_meter("Masukkan nilai meter bulan lalu: ", minimal=0)

        while True:
            meter_ini = minta_angka_meter(
                "Masukkan nilai meter bulan ini: ", minimal=0
            )
            if meter_ini >= meter_lalu:
                break
            print(
                f"Meter bulan ini ({meter_ini}) tidak boleh lebih kecil dari "
                f"meter bulan lalu ({meter_lalu}). Silakan input ulang."
            )

        status_bayar = minta_status_bayar()
        total_kwh = meter_ini - meter_lalu

        rincian = hitung_rincian_tagihan(total_kwh, golongan, status_bayar)
        (
            biaya_b1,
            biaya_b2,
            biaya_b3,
            biaya_beban,
            nominal_ppj,
            denda,
            total_tagihan,
        ) = rincian

        tampilkan_struk_pelanggan(
            nomor_urut=nomor_urut,
            golongan=golongan,
            meter_lalu=meter_lalu,
            meter_ini=meter_ini,
            total_kwh=total_kwh,
            status_bayar=status_bayar,
            rincian_tagihan=rincian,
        )

        subtotal_pelanggan = biaya_b1 + biaya_b2 + biaya_b3 + biaya_beban
        total_kwh_periode += total_kwh
        total_pemakaian_dan_beban += subtotal_pelanggan
        total_ppj += nominal_ppj
        total_denda += denda
        grand_total += total_tagihan

    ringkasan = ringkas_periode(
        jumlah_pelanggan=jumlah_pelanggan,
        total_kwh_periode=total_kwh_periode,
        total_pemakaian_dan_beban=total_pemakaian_dan_beban,
        total_ppj=total_ppj,
        total_denda=total_denda,
        grand_total=grand_total,
    )
    tampilkan_rekapitulasi_periode(periode, ringkasan)


if __name__ == "__main__":
    main()