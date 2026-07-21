import json
import math
from pathlib import Path


BATTERY_DATABASE_PATH = (
    Path(__file__).resolve().parent.parent
    / "database"
    / "batteries.json"
)


BATTERY_PROFILE_SETTINGS = {
    "Ev / Konut": {
        "critical_ratio": 0.45,
        "backup_hours": 4.0,
        "reserve_percent": 15,
        "fallback_critical_load": 3.0,
        "note": "Aydınlatma, buzdolabı, internet ve temel priz yükleri esas alındı."
    },
    "Ticari İşletme": {
        "critical_ratio": 0.35,
        "backup_hours": 3.0,
        "reserve_percent": 15,
        "fallback_critical_load": 12.0,
        "note": "Temel aydınlatma, kasa, güvenlik ve haberleşme yükleri esas alındı."
    },
    "Sanayi / Fabrika": {
        "critical_ratio": 0.25,
        "backup_hours": 2.0,
        "reserve_percent": 20,
        "fallback_critical_load": 40.0,
        "note": "Kontrol, otomasyon, güvenlik ve kritik üretim yükleri esas alındı."
    },
    "Tarımsal Arazi": {
        "critical_ratio": 0.40,
        "backup_hours": 4.0,
        "reserve_percent": 20,
        "fallback_critical_load": 10.0,
        "note": "Sulama, kontrol ve yardımcı tarımsal yükler esas alındı."
    },
    "Kampüs": {
        "critical_ratio": 0.30,
        "backup_hours": 4.0,
        "reserve_percent": 20,
        "fallback_critical_load": 35.0,
        "note": "Güvenlik, haberleşme, sunucu ve temel bina yükleri esas alındı."
    },
    "Hastane": {
        "critical_ratio": 0.60,
        "backup_hours": 6.0,
        "reserve_percent": 25,
        "fallback_critical_load": 80.0,
        "note": "Kritik sağlık, haberleşme ve acil durum yükleri esas alındı."
    },
    "Açık Arazi / Off-grid": {
        "critical_ratio": 0.55,
        "backup_hours": 8.0,
        "reserve_percent": 25,
        "fallback_critical_load": 8.0,
        "note": "Şebekeden bağımsız kullanım için daha uzun yedekleme süresi seçildi."
    },
    "Genel Kullanım": {
        "critical_ratio": 0.35,
        "backup_hours": 4.0,
        "reserve_percent": 15,
        "fallback_critical_load": 5.0,
        "note": "Genel amaçlı bir batarya kullanım profili esas alındı."
    }
}


def safe_float(value, default=0.0):
    try:
        if value is None or value == "":
            return default

        return float(value)

    except (TypeError, ValueError):
        return default


def load_batteries():
    if not BATTERY_DATABASE_PATH.exists():
        return []

    try:
        with open(
            BATTERY_DATABASE_PATH,
            "r",
            encoding="utf-8"
        ) as file:
            data = json.load(file)

        if isinstance(data, list):
            return data

        if isinstance(data, dict):
            batteries = data.get("batteries", [])

            if isinstance(batteries, list):
                return batteries

        return []

    except (OSError, json.JSONDecodeError):
        return []


def get_battery_id(battery):
    return (
        battery.get("id")
        or battery.get("battery_id")
        or battery.get("model")
        or battery.get("name")
        or ""
    )


def get_battery_brand(battery):
    return (
        battery.get("brand")
        or battery.get("manufacturer")
        or battery.get("marka")
        or ""
    )


def get_battery_model(battery):
    return (
        battery.get("model")
        or battery.get("name")
        or battery.get("model_name")
        or "Model belirtilmemiş"
    )


def get_battery_chemistry(battery):
    return (
        battery.get("chemistry")
        or battery.get("battery_chemistry")
        or battery.get("type")
        or battery.get("technology")
        or "-"
    )


def get_battery_capacity_kwh(battery):
    possible_keys = [
        "capacity_kwh",
        "nominal_capacity_kwh",
        "energy_kwh",
        "usable_capacity_kwh",
        "capacity"
    ]

    for key in possible_keys:
        value = safe_float(
            battery.get(key),
            0
        )

        if value > 0:
            return value

    return 0.0


def get_positive_power_value(
    battery,
    possible_keys
):
    for key in possible_keys:
        value = safe_float(
            battery.get(key),
            0
        )

        if value > 0:
            return value

    return 0.0


def get_battery_charge_power_kw(battery):
    return get_positive_power_value(
        battery,
        [
            "max_charge_kw",
            "charge_power_kw",
            "continuous_charge_kw",
            "rated_charge_kw",
            "power_kw",
            "continuous_power_kw",
            "rated_power_kw",
            "nominal_power_kw",
            "max_power_kw"
        ]
    )


def get_battery_discharge_power_kw(battery):
    discharge_power = get_positive_power_value(
        battery,
        [
            "max_discharge_kw",
            "discharge_power_kw",
            "continuous_discharge_kw",
            "rated_discharge_kw",
            "power_kw",
            "continuous_power_kw",
            "rated_power_kw",
            "nominal_power_kw",
            "max_power_kw"
        ]
    )

    if discharge_power > 0:
        return discharge_power

    return get_battery_charge_power_kw(
        battery
    )


def get_battery_power_kw(battery):
    """
    Mevcut modüllerle uyumluluk için korunur.
    Kritik yükü besleyen güç, deşarj gücüdür.
    """

    return get_battery_discharge_power_kw(
        battery
    )


def battery_label(battery):
    brand = get_battery_brand(
        battery
    )

    model = get_battery_model(
        battery
    )

    capacity = get_battery_capacity_kwh(
        battery
    )

    label = f"{brand} {model}".strip()

    if capacity > 0:
        label += f" — {capacity:.1f} kWh"

    return label


def get_battery_profile_names():
    return list(
        BATTERY_PROFILE_SETTINGS.keys()
    )


def detect_battery_profile(project):
    profile_text = " ".join(
        [
            str(project.get("assistant_profile", "")),
            str(project.get("project_type", ""))
        ]
    ).lower()

    if "hastane" in profile_text:
        return "Hastane"

    if "sanayi" in profile_text or "fabrika" in profile_text:
        return "Sanayi / Fabrika"

    if "ticari" in profile_text or "işletme" in profile_text:
        return "Ticari İşletme"

    if "tarım" in profile_text:
        return "Tarımsal Arazi"

    if "kampüs" in profile_text or "kampus" in profile_text:
        return "Kampüs"

    if "off-grid" in profile_text or "açık arazi" in profile_text:
        return "Açık Arazi / Off-grid"

    if "ev" in profile_text or "konut" in profile_text:
        return "Ev / Konut"

    return "Genel Kullanım"


def get_project_critical_load_percent(project):
    percent = safe_float(
        project.get("critical_load_percent"),
        0
    )

    if 0 < percent <= 100:
        return percent

    return 0.0


def suggest_battery_inputs(project, profile_name):
    profile = BATTERY_PROFILE_SETTINGS.get(
        profile_name,
        BATTERY_PROFILE_SETTINGS["Genel Kullanım"]
    )

    existing_critical_load_kw = safe_float(
        project.get("critical_load"),
        0
    )

    critical_load_percent = get_project_critical_load_percent(
        project
    )

    peak_power = safe_float(
        project.get("peak_power"),
        0
    )

    contract_power = safe_float(
        project.get("contract_power"),
        0
    )

    daily_energy = safe_float(
        project.get("daily_energy"),
        0
    )

    profile_ratio = profile["critical_ratio"]
    source_text = ""

    if existing_critical_load_kw > 0:
        critical_load_kw = existing_critical_load_kw
        source_text = (
            "Batarya sayfasında daha önce kaydedilen kesin "
            "kritik yük değeri kullanıldı."
        )

    elif peak_power > 0 and critical_load_percent > 0:
        critical_load_kw = (
            peak_power
            * critical_load_percent
            / 100
        )

        source_text = (
            f"Pik gücün Genel Bilgiler sayfasında seçilen "
            f"%{critical_load_percent:.0f}'i kritik yük kabul edildi."
        )

    elif contract_power > 0 and critical_load_percent > 0:
        critical_load_kw = (
            contract_power
            * critical_load_percent
            / 100
        )

        source_text = (
            f"Pik güç girilmediği için sözleşme gücünün "
            f"%{critical_load_percent:.0f}'i kritik yük kabul edildi."
        )

    elif peak_power > 0:
        critical_load_kw = peak_power * profile_ratio
        source_text = (
            f"Kritik yük oranı girilmediği için pik gücün "
            f"yaklaşık %{profile_ratio * 100:.0f}'i kullanıldı."
        )

    elif contract_power > 0:
        critical_load_kw = contract_power * profile_ratio
        source_text = (
            f"Kritik yük oranı ve pik güç girilmediği için "
            f"sözleşme gücünün yaklaşık "
            f"%{profile_ratio * 100:.0f}'i kullanıldı."
        )

    elif daily_energy > 0:
        average_power = daily_energy / 24
        critical_load_kw = average_power * 1.50
        source_text = (
            "Günlük tüketimden ortalama güç hesaplanarak "
            "kritik yük tahmini yapıldı."
        )

    else:
        critical_load_kw = profile["fallback_critical_load"]
        source_text = (
            "Proje güç bilgileri eksik olduğu için profilin "
            "varsayılan kritik yük değeri kullanıldı."
        )

    critical_load_kw = max(
        0.5,
        round(critical_load_kw, 2)
    )

    project_dod = safe_float(
        project.get("battery_dod"),
        80
    )

    project_efficiency = safe_float(
        project.get("battery_efficiency"),
        95
    )

    if project_dod <= 0 or project_dod > 100:
        project_dod = 80

    if project_efficiency <= 0 or project_efficiency > 100:
        project_efficiency = 95

    return {
        "profile_name": profile_name,
        "critical_load_kw": critical_load_kw,
        "critical_load_percent": critical_load_percent,
        "backup_hours": profile["backup_hours"],
        "dod_percent": project_dod,
        "efficiency_percent": project_efficiency,
        "reserve_percent": profile["reserve_percent"],
        "note": f"{source_text} {profile['note']}"
    }


def calculate_battery_requirement(
    critical_load_kw,
    backup_hours,
    dod_percent,
    efficiency_percent,
    reserve_percent,
    selected_battery
):
    critical_load_kw = safe_float(
        critical_load_kw
    )

    backup_hours = safe_float(
        backup_hours
    )

    dod_percent = safe_float(
        dod_percent
    )

    efficiency_percent = safe_float(
        efficiency_percent
    )

    reserve_percent = safe_float(
        reserve_percent
    )

    if critical_load_kw <= 0:
        return None, "Kritik yük 0 kW'tan büyük olmalıdır."

    if backup_hours <= 0:
        return None, "Yedekleme süresi 0 saatten büyük olmalıdır."

    if dod_percent <= 0 or dod_percent > 100:
        return None, "Deşarj derinliği %1 ile %100 arasında olmalıdır."

    if efficiency_percent <= 0 or efficiency_percent > 100:
        return None, "Batarya verimi %1 ile %100 arasında olmalıdır."

    battery_capacity_kwh = get_battery_capacity_kwh(
        selected_battery
    )

    battery_charge_power_kw = get_battery_charge_power_kw(
        selected_battery
    )

    battery_discharge_power_kw = get_battery_discharge_power_kw(
        selected_battery
    )

    battery_power_kw = battery_discharge_power_kw

    if battery_capacity_kwh <= 0:
        return None, "Seçilen bataryanın kapasite bilgisi bulunamadı."

    usable_energy_required_kwh = (
        critical_load_kw
        * backup_hours
    )

    dod_ratio = dod_percent / 100
    efficiency_ratio = efficiency_percent / 100
    reserve_ratio = 1 + (reserve_percent / 100)

    nominal_capacity_required_kwh = (
        usable_energy_required_kwh
        / (dod_ratio * efficiency_ratio)
    ) * reserve_ratio

    energy_module_count = math.ceil(
        nominal_capacity_required_kwh
        / battery_capacity_kwh
    )

    if battery_discharge_power_kw > 0:
        power_module_count = math.ceil(
            critical_load_kw
            / battery_discharge_power_kw
        )

    else:
        power_module_count = 0

    recommended_module_count = max(
        1,
        energy_module_count,
        power_module_count
    )

    installed_capacity_kwh = (
        recommended_module_count
        * battery_capacity_kwh
    )

    installed_usable_energy_kwh = (
        installed_capacity_kwh
        * dod_ratio
        * efficiency_ratio
    )

    estimated_backup_hours = (
        installed_usable_energy_kwh
        / critical_load_kw
    )

    if battery_discharge_power_kw > 0:
        installed_power_kw = (
            recommended_module_count
            * battery_discharge_power_kw
        )

    else:
        installed_power_kw = 0

    if battery_charge_power_kw > 0:
        installed_charge_power_kw = (
            recommended_module_count
            * battery_charge_power_kw
        )

    else:
        installed_charge_power_kw = 0

    result = {
        "critical_load_kw": critical_load_kw,
        "backup_hours_requested": backup_hours,
        "usable_energy_required_kwh": usable_energy_required_kwh,
        "nominal_capacity_required_kwh": nominal_capacity_required_kwh,
        "battery_capacity_kwh": battery_capacity_kwh,
        "battery_power_kw": battery_power_kw,
        "battery_charge_power_kw": battery_charge_power_kw,
        "battery_discharge_power_kw": battery_discharge_power_kw,
        "energy_module_count": energy_module_count,
        "power_module_count": power_module_count,
        "recommended_module_count": recommended_module_count,
        "installed_capacity_kwh": installed_capacity_kwh,
        "installed_usable_energy_kwh": installed_usable_energy_kwh,
        "installed_power_kw": installed_power_kw,
        "installed_charge_power_kw": installed_charge_power_kw,
        "estimated_backup_hours": estimated_backup_hours,
        "dod_percent": dod_percent,
        "efficiency_percent": efficiency_percent,
        "reserve_percent": reserve_percent
    }

    return result, None


def recommend_battery_model(
    batteries,
    critical_load_kw,
    backup_hours,
    dod_percent,
    efficiency_percent,
    reserve_percent
):
    best_battery = None
    best_score = None

    for battery in batteries:
        result, error = calculate_battery_requirement(
            critical_load_kw=critical_load_kw,
            backup_hours=backup_hours,
            dod_percent=dod_percent,
            efficiency_percent=efficiency_percent,
            reserve_percent=reserve_percent,
            selected_battery=battery
        )

        if error or result is None:
            continue

        excess_capacity = (
            result["installed_capacity_kwh"]
            - result["nominal_capacity_required_kwh"]
        )

        score = (
            excess_capacity,
            result["recommended_module_count"]
        )

        if best_score is None or score < best_score:
            best_score = score
            best_battery = battery

    return best_battery