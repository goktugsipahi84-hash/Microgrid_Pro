import math

import requests


PVGIS_PVCALC_URL = "https://re.jrc.ec.europa.eu/api/v5_3/PVcalc"
REQUEST_TIMEOUT_SECONDS = 30


def _finite_float(value, field_name):
    try:
        number = float(value)
    except (TypeError, ValueError) as error:
        raise ValueError(f"{field_name} sayısal olmalıdır.") from error

    if not math.isfinite(number):
        raise ValueError(f"{field_name} sonlu bir sayı olmalıdır.")

    return number


def compass_azimuth_to_pvgis_aspect(compass_azimuth):
    """
    Uygulama yön açısı:
    0 = Kuzey, 90 = Doğu, 180 = Güney, 270 = Batı

    PVGIS yön açısı:
    0 = Güney, -90 = Doğu, 90 = Batı
    """

    return float(compass_azimuth) - 180


def get_pvgis_pvcalc(
    latitude,
    longitude,
    pv_power_kwp,
    tilt_angle=30,
    azimuth=180,
    system_losses=14,
):
    if latitude is None or longitude is None:
        return None, "Enlem-boylam bilgisi eksik. Önce Harita sayfasından konum seç."

    try:
        latitude = _finite_float(latitude, "Enlem")
        longitude = _finite_float(longitude, "Boylam")
        pv_power_kwp = _finite_float(pv_power_kwp, "PV gücü")
        tilt_angle = _finite_float(tilt_angle, "Panel eğimi")
        azimuth = _finite_float(azimuth, "Azimut")
        system_losses = _finite_float(system_losses, "Sistem kaybı")
    except ValueError as error:
        return None, str(error)

    if not -90 <= latitude <= 90:
        return None, "Enlem -90 ile 90 derece arasında olmalıdır."

    if not -180 <= longitude <= 180:
        return None, "Boylam -180 ile 180 derece arasında olmalıdır."

    if pv_power_kwp <= 0:
        return None, "PV gücü 0'dan büyük olmalıdır."

    if not 0 <= tilt_angle <= 90:
        return None, "Panel eğimi 0 ile 90 derece arasında olmalıdır."

    if not 0 <= azimuth <= 360:
        return None, "Azimut 0 ile 360 derece arasında olmalıdır."

    if not 0 <= system_losses < 100:
        return None, "Sistem kaybı %0 ile %100 arasında olmalıdır."

    pvgis_aspect = compass_azimuth_to_pvgis_aspect(azimuth)

    params = {
        "lat": latitude,
        "lon": longitude,
        "peakpower": pv_power_kwp,
        "loss": system_losses,
        "angle": tilt_angle,
        "aspect": pvgis_aspect,
        "outputformat": "json",
    }

    try:
        response = requests.get(
            PVGIS_PVCALC_URL,
            params=params,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )

        if response.status_code != 200:
            return None, (
                "PVGIS servisi isteği tamamlayamadı "
                f"(HTTP {response.status_code}). Daha sonra tekrar dene."
            )

        data = response.json()
        if not isinstance(data, dict):
            return None, "PVGIS servisi beklenmeyen bir veri biçimi döndürdü."

        outputs = data.get("outputs", {})
        totals = outputs.get("totals", {}).get("fixed", {})
        monthly_raw = outputs.get("monthly", {}).get("fixed", [])

        if not isinstance(monthly_raw, list):
            return None, "PVGIS aylık üretim verisi okunamadı."

        monthly_data = []
        for item in monthly_raw:
            if not isinstance(item, dict):
                continue

            month = int(item.get("month", 0))
            energy = float(item.get("E_m", 0))
            irradiation = float(item.get("H(i)_m", 0))

            if 1 <= month <= 12 and math.isfinite(energy) and energy >= 0:
                monthly_data.append(
                    {
                        "month": month,
                        "energy_kwh": energy,
                        "irradiation_kwh_m2": (
                            irradiation if math.isfinite(irradiation) else 0.0
                        ),
                    }
                )

        annual_energy = float(
            totals.get(
                "E_y",
                sum(month["energy_kwh"] for month in monthly_data),
            )
        )

        if not math.isfinite(annual_energy) or annual_energy < 0:
            return None, "PVGIS yıllık üretim sonucu geçerli değil."

        specific_yield = annual_energy / pv_power_kwp

        result = {
            "latitude": latitude,
            "longitude": longitude,
            "pv_power_kwp": pv_power_kwp,
            "tilt_angle": tilt_angle,
            "azimuth": azimuth,
            "pvgis_aspect": pvgis_aspect,
            "system_losses": system_losses,
            "annual_energy_kwh": annual_energy,
            "specific_yield_kwh_kwp": specific_yield,
            "monthly_data": monthly_data,
            "source": "PVGIS 5.3",
        }

        return result, None

    except requests.exceptions.Timeout:
        return None, "PVGIS isteği zaman aşımına uğradı. Tekrar dene."
    except requests.exceptions.ConnectionError:
        return None, "PVGIS bağlantısı kurulamadı. İnternet bağlantını kontrol et."
    except requests.exceptions.RequestException:
        return None, "PVGIS isteği tamamlanamadı. Daha sonra tekrar dene."
    except (ValueError, TypeError, KeyError, requests.exceptions.JSONDecodeError):
        return None, "PVGIS yanıtı güvenli biçimde işlenemedi. Daha sonra tekrar dene."


def get_simple_local_estimate(pv_power_kwp, production_factor=1500):
    """PVGIS kullanılamadığında kaba bir ön fizibilite tahmini üretir."""

    pv_power_kwp = max(0.0, float(pv_power_kwp))
    production_factor = max(0.0, float(production_factor))
    annual_energy = pv_power_kwp * production_factor
    monthly_equal = annual_energy / 12

    monthly_data = [
        {
            "month": month,
            "energy_kwh": monthly_equal,
            "irradiation_kwh_m2": 0,
        }
        for month in range(1, 13)
    ]

    return {
        "latitude": None,
        "longitude": None,
        "pv_power_kwp": pv_power_kwp,
        "tilt_angle": 30,
        "azimuth": 180,
        "pvgis_aspect": 0,
        "system_losses": 14,
        "annual_energy_kwh": annual_energy,
        "specific_yield_kwh_kwp": production_factor,
        "monthly_data": monthly_data,
        "source": "Kaba Yerel Tahmin",
    }
