from tarif_listrik import (
    TARIF,
    hitung_rincian_tagihan,
    normalisasi_golongan,
    pecah_blok_kwh,
    ringkas_rekap_periode,
)


def minta_periode():
    while True:
        periode = input("Periode penagihan: ").strip()
        if periode != "":
            return periode
        print("Periode tidak boleh kosong.")


def minta_jumlah():
    while True:
        teks = input("Jumlah pelanggan: ").strip()
        if teks.isdigit():
            jumlah = int(teks)
            if jumlah > 0:
                return jumlah
        print("Masukkan angka bulat lebih dari 0.")


def minta_golongan():
    daftar = ", ".join(TARIF.keys())
    while True:
        input_user = input(f"Golongan ({daftar}): ")
        resmi = normalisasi_golongan(input_user)
        if resmi is not None:
            return resmi
        print("Golongan tidak valid.")


def minta_angka(pesan, minimal):
    while True:
        teks = input(pesan).strip().replace(",", ".")
        try:
            angka = float(teks)
            if angka >= minimal:
                return angka
        except ValueError:
            pass
        print(f"Masukkan angka >= {minimal}.")


def minta_status():
    while True:
        status = input("Status bayar (Tepat Waktu / Terlambat): ").strip().lower()
        if status == "tepat waktu":
            return "Tepat Waktu"
        if status == "terlambat":
            return "Terlambat"
        print("Ketik 'Tepat Waktu' atau 'Terlambat'.")


def cetak_struk(no, periode, golongan, lalu, ini, kwh, b1, b2, b3, bb1, bb2, bb3, beban, ppj, denda, total, status):
    print("\n--- STRUK TAGIHAN ---")
    print(f"Periode       : {periode}")
    print(f"Pelanggan ke- : {no}")
    print(f"Golongan      : {golongan}")
    print(f"Meter Lalu    : {lalu}")
    print(f"Meter Ini     : {ini}")
    print(f"Total kWh     : {kwh}")
    print(f"Blok 1 (0-60) : {b1} kWh -> Rp {bb1:,.0f}")
    print(f"Blok 2 (61-200): {b2} kWh -> Rp {bb2:,.0f}")
    print(f"Blok 3 (>200) : {b3} kWh -> Rp {bb3:,.0f}")
    print(f"Biaya Beban   : Rp {beban:,.0f}")
    print(f"PPJ           : Rp {ppj:,.0f}")
    print(f"Status        : {status}")
    print(f"Denda         : Rp {denda:,.0f}")
    print(f"Total Tagihan : Rp {total:,.0f}")


def cetak_rekap(periode, jumlah, total_kwh, biaya_dan_beban, total_ppj, total_denda, grand_total):
    print("\n=== REKAPITULASI PERIODE ===")
    print(f"Periode Tagihan      : {periode}")
    print(f"Jumlah Pelanggan     : {jumlah}")
    print(f"Total kWh Terpakai   : {total_kwh}")
    print(f"Biaya & Beban Total  : Rp {biaya_dan_beban:,.0f}")
    print(f"Total PPJ            : Rp {total_ppj:,.0f}")
    print(f"Total Denda          : Rp {total_denda:,.0f}")
    print(f"Total Tagihan Pelanggan : Rp {grand_total:,.0f}")


def main():
    periode = minta_periode()
    jumlah = minta_jumlah()
    rekap_list = []

    for no in range(1, jumlah + 1):
        print(f"\nInput Pelanggan ke-{no}")
        golongan = minta_golongan()
        lalu = minta_angka("Meter bulan lalu: ", 0)
        ini = minta_angka("Meter bulan ini: ", lalu)
        status = minta_status()

        kwh = ini - lalu
        b1, b2, b3 = pecah_blok_kwh(kwh)
        bb1, bb2, bb3, beban, ppj, denda, total = hitung_rincian_tagihan(
            golongan, b1, b2, b3, status
        )

        cetak_struk(
            no, periode, golongan, lalu, ini, kwh,
            b1, b2, b3, bb1, bb2, bb3, beban, ppj, denda, total, status
        )

        rekap_list.append({
            "kwh": kwh,
            "biaya_dan_beban": bb1 + bb2 + bb3 + beban,
            "ppj": ppj,
            "denda": denda,
            "total": total,
        })

    jumlah_plg, tot_kwh, tot_biaya_beban, tot_ppj, tot_denda, grand_tot = ringkas_rekap_periode(rekap_list)
    cetak_rekap(periode, jumlah_plg, tot_kwh, tot_biaya_beban, tot_ppj, tot_denda, grand_tot)


if __name__ == "__main__":
    main()