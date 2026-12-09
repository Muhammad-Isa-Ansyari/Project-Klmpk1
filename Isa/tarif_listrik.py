# Data tarif per golongan:
# (tarif_blok1, tarif_blok2, tarif_blok3), biaya_beban, tarif_ppj, denda_terlambat
TARIF = {
    "R1-900": ((600, 1000, 1352), 20000, 0.05, 15000),
    "R1-1300": ((1352, 1444, 1550), 30000, 0.07, 25000),
    "R1-2200": ((1444, 1550, 1699), 45000, 0.08, 40000),
    "B1-Bisnis": ((1114, 1444, 1699), 75000, 0.10, 75000),
}


def normalisasi_golongan(nama):
    """Mencocokkan nama golongan tanpa membedakan huruf besar/kecil."""
    bersih = nama.strip().lower()
    for golongan in TARIF:
        if golongan.lower() == bersih:
            return golongan
    return None


def pecah_blok_kwh(total_kwh):
    """Memecah total kWh ke 3 blok: 0-60, 61-200, dan >200."""
    if total_kwh <= 60:
        b1 = total_kwh
        b2 = 0
        b3 = 0
    elif total_kwh <= 200:
        b1 = 60
        b2 = total_kwh - 60
        b3 = 0
    else:
        b1 = 60
        b2 = 140
        b3 = total_kwh - 200

    return b1, b2, b3


def hitung_rincian_tagihan(golongan, b1, b2, b3, status_bayar):
    """Menghitung biaya tiap blok, beban, PPJ, denda, dan total tagihan."""
    golongan_resmi = normalisasi_golongan(golongan)
    tarif_blok, beban, tarif_ppj, denda_telat = TARIF[golongan_resmi]
    t1, t2, t3 = tarif_blok

    biaya_b1 = b1 * t1
    biaya_b2 = b2 * t2
    biaya_b3 = b3 * t3

    biaya_pemakaian = biaya_b1 + biaya_b2 + biaya_b3
    subtotal = biaya_pemakaian + beban
    nominal_ppj = int(round(subtotal * tarif_ppj))

    if status_bayar == "Terlambat":
        denda = denda_telat
    else:
        denda = 0

    total = subtotal + nominal_ppj + denda

    return biaya_b1, biaya_b2, biaya_b3, beban, nominal_ppj, denda, total


def ringkas_rekap_periode(data_pelanggan):
    """Menghitung total rekapitulasi seluruh pelanggan dalam satu periode."""
    jumlah = len(data_pelanggan)
    total_kwh = 0
    biaya_dan_beban = 0
    total_ppj = 0
    total_denda = 0
    grand_total = 0

    for item in data_pelanggan:
        total_kwh = total_kwh + item["kwh"]
        biaya_dan_beban = biaya_dan_beban + item["biaya_dan_beban"]
        total_ppj = total_ppj + item["ppj"]
        total_denda = total_denda + item["denda"]
        grand_total = grand_total + item["total"]

    return jumlah, total_kwh, biaya_dan_beban, total_ppj, total_denda, grand_total
