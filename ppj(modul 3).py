"""Modul perhitungan tarif listrik progresif, PPJ, dan denda keterlambatan."""

TARIF_GOLONGAN = {
    "R1-900": {
        "blok_1": 600,
        "blok_2": 1000,
        "blok_3": 1352,
        "beban": 20000,
        "ppj": 0.05,
        "denda": 15000,
    },
    "R1-1300": {
        "blok_1": 1352,
        "blok_2": 1444,
        "blok_3": 1550,
        "beban": 30000,
        "ppj": 0.07,
        "denda": 25000,
    },
    "R1-2200": {
        "blok_1": 1444,
        "blok_2": 1550,
        "blok_3": 1699,
        "beban": 45000,
        "ppj": 0.08,
        "denda": 40000,
    },
    "B1-Bisnis": {
        "blok_1": 1114,
        "blok_2": 1444,
        "blok_3": 1699,
        "beban": 75000,
        "ppj": 0.10,
        "denda": 75000,
    },
}

GOLONGAN_KANONIK = {kode.lower(): kode for kode in TARIF_GOLONGAN}


def normalisasi_golongan(input_golongan):
    """Mengembalikan nama golongan baku jika valid, atau None jika tidak valid."""
    return GOLONGAN_KANONIK.get(input_golongan.strip().lower())


def pecah_blok_kwh(total_kwh):
    """Memecah total kWh menjadi (kwh_b1, kwh_b2, kwh_b3)."""
    kwh_b1 = min(total_kwh, 60)
    kwh_b2 = max(0, min(total_kwh - 60, 140))
    kwh_b3 = max(0, total_kwh - 200)
    return kwh_b1, kwh_b2, kwh_b3


def hitung_ppj_dan_denda(subtotal_tagihan, golongan, status_bayar):
    """Menghitung (nominal_ppj, denda) berdasarkan golongan dan status bayar."""
    data_golongan = TARIF_GOLONGAN[golongan]
    nominal_ppj = int(round(subtotal_tagihan * data_golongan["ppj"]))
    denda = data_golongan["denda"] if status_bayar == "Terlambat" else 0
    return nominal_ppj, denda


def hitung_rincian_tagihan(total_kwh, golongan, status_bayar):
    """
    Menghitung rincian tagihan pelanggan dan mengembalikan tuple:
    (biaya_b1, biaya_b2, biaya_b3, biaya_beban, nominal_ppj, denda, total_tagihan)
    """
    data_golongan = TARIF_GOLONGAN[golongan]
    kwh_b1, kwh_b2, kwh_b3 = pecah_blok_kwh(total_kwh)

    biaya_b1 = kwh_b1 * data_golongan["blok_1"]
    biaya_b2 = kwh_b2 * data_golongan["blok_2"]
    biaya_b3 = kwh_b3 * data_golongan["blok_3"]
    biaya_beban = data_golongan["beban"]

    subtotal_tagihan = biaya_b1 + biaya_b2 + biaya_b3 + biaya_beban
    nominal_ppj, denda = hitung_ppj_dan_denda(
        subtotal_tagihan, golongan, status_bayar
    )
    total_tagihan = subtotal_tagihan + nominal_ppj + denda

    return (
        biaya_b1,
        biaya_b2,
        biaya_b3,
        biaya_beban,
        nominal_ppj,
        denda,
        total_tagihan,
    )
