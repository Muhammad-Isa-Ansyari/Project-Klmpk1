TARIF_GOLONGAN = {
    "R1-900": {
        "blok1": 600,
        "blok2": 1000,
        "blok3": 1352,
        "beban": 20000,
        "ppj": 0.05,
        "denda": 15000,
    },
    "R1-1300": {
        "blok1": 1352,
        "blok2": 1444,
        "blok3": 1550,
        "beban": 30000,
        "ppj": 0.07,
        "denda": 25000,
    },
    "R1-2200": {
        "blok1": 1444,
        "blok2": 1550,
        "blok3": 1699,
        "beban": 45000,
        "ppj": 0.08,
        "denda": 40000,
    },
    "B1-BISNIS": {
        "blok1": 1114,
        "blok2": 1444,
        "blok3": 1699,
        "beban": 75000,
        "ppj": 0.10,
        "denda": 75000,
    },
}


def cek_golongan(golongan):
    kode = str(golongan).strip().upper()
    if kode not in TARIF_GOLONGAN:
        raise ValueError(f"Golongan tidak dikenal: {golongan}")
    return kode


def pecah_blok_kwh(total_kwh):
    if total_kwh < 0:
        raise ValueError("Total kWh tidak boleh minus.")

    if total_kwh <= 60:
        b1, b2, b3 = total_kwh, 0, 0
    elif total_kwh <= 200:
        b1, b2, b3 = 60, total_kwh - 60, 0
    else:
        b1, b2, b3 = 60, 140, total_kwh - 200

    return b1, b2, b3


def hitung_rincian_tagihan(golongan, kwh_b1, kwh_b2, kwh_b3, status_bayar):
    kode = cek_golongan(golongan)
    tarif = TARIF_GOLONGAN[kode]

    biaya_b1 = kwh_b1 * tarif["blok1"]
    biaya_b2 = kwh_b2 * tarif["blok2"]
    biaya_b3 = kwh_b3 * tarif["blok3"]

    biaya_beban = tarif["beban"]
    subtotal = biaya_b1 + biaya_b2 + biaya_b3 + biaya_beban
    nominal_ppj = int(round(subtotal * tarif["ppj"]))

    if str(status_bayar).strip().lower() == "terlambat":
        denda = tarif["denda"]
    else:
        denda = 0

    total_tagihan = subtotal + nominal_ppj + denda
    return biaya_b1, biaya_b2, biaya_b3, biaya_beban, nominal_ppj, denda, total_tagihan


def hitung_pelanggan(data):
    lalu = int(data["meter_lalu"])
    ini = int(data["meter_ini"])
    if lalu < 0 or ini < lalu:
        raise ValueError("Nilai meter tidak valid.")

    kode = cek_golongan(data["golongan"])
    status_raw = str(data["status_bayar"]).strip().lower()
    if status_raw not in ("tepat waktu", "terlambat"):
        raise ValueError("Status pembayaran tidak valid.")

    status = "Terlambat" if status_raw == "terlambat" else "Tepat Waktu"
    total_kwh = ini - lalu
    kwh_b1, kwh_b2, kwh_b3 = pecah_blok_kwh(total_kwh)

    biaya_b1, biaya_b2, biaya_b3, beban, ppj, denda, total = hitung_rincian_tagihan(
        kode, kwh_b1, kwh_b2, kwh_b3, status
    )
    subtotal = biaya_b1 + biaya_b2 + biaya_b3 + beban

    return {
        "nama": str(data.get("nama", "Pelanggan")).strip() or "Pelanggan",
        "golongan": "B1-Bisnis" if kode == "B1-BISNIS" else kode,
        "meter_lalu": lalu,
        "meter_ini": ini,
        "total_kwh": total_kwh,
        "status_bayar": status,
        "kwh_blok": (kwh_b1, kwh_b2, kwh_b3),
        "biaya_blok": (biaya_b1, biaya_b2, biaya_b3),
        "biaya_beban": beban,
        "subtotal": subtotal,
        "ppj": ppj,
        "denda": denda,
        "total_tagihan": total,
    }


def hitung_rekap_periode(daftar_hasil):
    total_kwh = 0
    total_dasar = 0
    total_ppj = 0
    total_denda = 0

    for item in daftar_hasil:
        total_kwh += item["total_kwh"]
        total_dasar += item["subtotal"]
        total_ppj += item["ppj"]
        total_denda += item["denda"]

    grand_total = total_dasar + total_ppj + total_denda
    return total_kwh, total_dasar, total_ppj, total_denda, grand_total