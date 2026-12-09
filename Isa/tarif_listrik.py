# Konstanta tarif per golongan sesuai studi kasus
# Format: blok_1 (0-60), blok_2 (61-200), blok_3 (>200), biaya_beban, tarif_ppj, denda
TARIF_GOLONGAN = {
    "R1-900": {
        "tarif_blok": (600, 1000, 1352),
        "biaya_beban": 20000,
        "tarif_ppj": 0.05,
        "denda": 15000,
    },
    "R1-1300": {
        "tarif_blok": (1352, 1444, 1550),
        "biaya_beban": 30000,
        "tarif_ppj": 0.07,
        "denda": 25000,
    },
    "R1-2200": {
        "tarif_blok": (1444, 1550, 1699),
        "biaya_beban": 45000,
        "tarif_ppj": 0.08,
        "denda": 40000,
    },
    "B1-Bisnis": {
        "tarif_blok": (1114, 1444, 1699),
        "biaya_beban": 75000,
        "tarif_ppj": 0.10,
        "denda": 75000,
    },
}

# Pemetaan huruf kecil ke nama golongan resmi (untuk input case-insensitive)
PETA_GOLONGAN = {nama.lower(): nama for nama in TARIF_GOLONGAN}


def normalisasi_golongan(input_golongan):
    """Mengubah input golongan (case-insensitive) ke format resmi atau None jika tidak valid."""
    return PETA_GOLONGAN.get(input_golongan.strip().lower())


def pecah_blok_kwh(total_kwh):
    """
    Memecah total pemakaian kWh menjadi 3 blok progresif:
    - Blok 1: 0 s.d. 60 kWh
    - Blok 2: 61 s.d. 200 kWh (maksimal 140 kWh)
    - Blok 3: > 200 kWh (sisa di atas 200 kWh)
    Multiple return: (kwh_b1, kwh_b2, kwh_b3)
    """
    if total_kwh < 0:
        raise ValueError("Total kWh tidak boleh negatif.")

    kwh_b1 = min(total_kwh, 60)
    kwh_b2 = max(0, min(total_kwh, 200) - 60)
    kwh_b3 = max(0, total_kwh - 200)

    return kwh_b1, kwh_b2, kwh_b3


def hitung_rincian_tagihan(golongan, kwh_b1, kwh_b2, kwh_b3, status_bayar):
    """
    Menghitung biaya per blok, biaya beban, PPJ (dibulatkan ke rupiah terdekat),
    denda keterlambatan, dan total tagihan pelanggan.
    Multiple return: (biaya_b1, biaya_b2, biaya_b3, biaya_beban, nominal_ppj, denda, total_tagihan)
    """
    golongan_resmi = normalisasi_golongan(golongan)
    if golongan_resmi is None:
        raise ValueError(f"Golongan '{golongan}' tidak valid.")

    aturan = TARIF_GOLONGAN[golongan_resmi]
    tarif_1, tarif_2, tarif_3 = aturan["tarif_blok"]
    biaya_beban = aturan["biaya_beban"]
    tarif_ppj = aturan["tarif_ppj"]

    biaya_b1 = kwh_b1 * tarif_1
    biaya_b2 = kwh_b2 * tarif_2
    biaya_b3 = kwh_b3 * tarif_3
    biaya_pemakaian = biaya_b1 + biaya_b2 + biaya_b3

    subtotal_tagihan = biaya_pemakaian + biaya_beban
    nominal_ppj = int(round(subtotal_tagihan * tarif_ppj))

    if status_bayar == "Terlambat":
        denda = aturan["denda"]
    elif status_bayar == "Tepat Waktu":
        denda = 0
    else:
        raise ValueError("Status bayar harus 'Tepat Waktu' atau 'Terlambat'.")

    total_tagihan = subtotal_tagihan + nominal_ppj + denda

    return biaya_b1, biaya_b2, biaya_b3, biaya_beban, nominal_ppj, denda, total_tagihan


def ringkas_rekap_periode(daftar_data_pelanggan):
    """
    Menghitung ringkasan akhir periode dari seluruh pelanggan.
    Multiple return:
    (jumlah_pelanggan, total_kwh, total_biaya_dan_beban, total_ppj, total_denda, grand_total)
    """
    jumlah_pelanggan = len(daftar_data_pelanggan)
    total_kwh = 0
    total_biaya_dan_beban = 0
    total_ppj = 0
    total_denda = 0
    grand_total = 0

    for item in daftar_data_pelanggan:
        total_kwh += item["total_kwh"]
        total_biaya_dan_beban += item["biaya_pemakaian"] + item["biaya_beban"]
        total_ppj += item["nominal_ppj"]
        total_denda += item["denda"]
        grand_total += item["total_tagihan"]

    return (
        jumlah_pelanggan,
        total_kwh,
        total_biaya_dan_beban,
        total_ppj,
        total_denda,
        grand_total,
    )
