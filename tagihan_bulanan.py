from src.tarif_listrik import TARIF_GOLONGAN, hitung_pelanggan, hitung_rekap_periode

NAMA_GOLONGAN = {
    "R1-900": "R1-900",
    "R1-1300": "R1-1300",
    "R1-2200": "R1-2200",
    "B1-BISNIS": "B1-Bisnis",
}


def format_rp(angka):
    return f"Rp {angka:,.0f}".replace(",", ".")


def input_periode():
    while True:
        periode = input("Periode Penagihan: ").strip()
        if periode:
            return periode
        print("Periode tidak boleh kosong.")


def input_jumlah_pelanggan():
    while True:
        teks = input("Jumlah Pelanggan: ").strip()
        if teks.isdigit() and int(teks) > 0:
            return int(teks)
        print("Masukkan angka bulat lebih dari 0.")


def input_golongan():
    while True:
        kode = input("Golongan (R1-900 / R1-1300 / R1-2200 / B1-Bisnis): ").strip().upper()
        if kode in TARIF_GOLONGAN:
            return kode
        print("Golongan tidak valid.")


def input_meter():
    while True:
        lalu_teks = input("Meter Bulan Lalu: ").strip()
        if lalu_teks.isdigit() and int(lalu_teks) >= 0:
            lalu = int(lalu_teks)
            break
        print("Meter bulan lalu harus angka >= 0.")

    while True:
        ini_teks = input("Meter Bulan Ini : ").strip()
        if ini_teks.isdigit() and int(ini_teks) >= lalu:
            ini = int(ini_teks)
            break
        print(f"Meter bulan ini harus angka >= {lalu}.")

    return lalu, ini


def input_status():
    while True:
        status = input("Status (Tepat Waktu / Terlambat): ").strip().lower()
        if status in ("tepat waktu", "terlambat"):
            return status
        print('Pilih "Tepat Waktu" atau "Terlambat".')


def tampilkan_struk(no, periode, data):
    b1_kwh, b2_kwh, b3_kwh = data["kwh_blok"]
    b1_rp, b2_rp, b3_rp = data["biaya_blok"]

    print(f"\n--- Struk #{no} | Periode: {periode} ---")
    print(f"Pelanggan : {data['nama']} ({NAMA_GOLONGAN[data['golongan'].upper()]})")
    print(f"Meter     : {data['meter_lalu']} -> {data['meter_ini']} ({data['total_kwh']} kWh)")
    print(f"Status    : {data['status_bayar']}")
    print(f"Blok 1 ({b1_kwh} kWh): {format_rp(b1_rp)}")
    print(f"Blok 2 ({b2_kwh} kWh): {format_rp(b2_rp)}")
    print(f"Blok 3 ({b3_kwh} kWh): {format_rp(b3_rp)}")
    print(f"Beban     : {format_rp(data['biaya_beban'])}")
    print(f"Subtotal  : {format_rp(data['subtotal'])}")
    print(f"PPJ       : {format_rp(data['ppj'])}")
    print(f"Denda     : {format_rp(data['denda'])}")
    print(f"Total     : {format_rp(data['total_tagihan'])}")


def jalankan():
    print("=== KALKULATOR TAGIHAN LISTRIK ===")
    periode = input_periode()
    jumlah = input_jumlah_pelanggan()

    daftar_hasil = []
    for i in range(1, jumlah + 1):
        print(f"\nData Pelanggan ke-{i}")
        nama = input("Nama / ID Pelanggan: ").strip() or f"Pelanggan-{i}"
        golongan = input_golongan()
        meter_lalu, meter_ini = input_meter()
        status = input_status()

        hasil = hitung_pelanggan({
            "nama": nama,
            "golongan": golongan,
            "meter_lalu": meter_lalu,
            "meter_ini": meter_ini,
            "status_bayar": status,
        })
        daftar_hasil.append(hasil)
        tampilkan_struk(i, periode, hasil)

    total_kwh, total_dasar, total_ppj, total_denda, grand_total = hitung_rekap_periode(daftar_hasil)

    print(f"\n=== REKAP PERIODE: {periode.upper()} ===")
    print(f"Jumlah Pelanggan : {jumlah}")
    print(f"Total kWh        : {total_kwh:,}".replace(",", "."))
    print(f"Pemakaian & Beban: {format_rp(total_dasar)}")
    print(f"Total PPJ        : {format_rp(total_ppj)}")
    print(f"Total Denda      : {format_rp(total_denda)}")
    print(f"Grand Total      : {format_rp(grand_total)}")


if __name__ == "__main__":
    jalankan()