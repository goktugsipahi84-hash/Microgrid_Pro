import json
import unicodedata
from pathlib import Path


TARIFF_DATABASE_PATH = (
    Path(__file__).resolve().parent.parent
    / "database"
    / "tariffs.json"
)


def safe_float(value, default=0.0):
    try:
        if value is None:
            return default

        return float(value)

    except (TypeError, ValueError):
        return default


def normalize_text(value):
    text = str(value or "").strip().lower()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(
        character
        for character in text
        if not unicodedata.combining(character)
    )

    replacements = {
        "ı": "i",
        "ş": "s",
        "ğ": "g",
        "ü": "u",
        "ö": "o",
        "ç": "c",
        "-": " ",
        "_": " ",
        "/": " ",
    }

    for old_value, new_value in replacements.items():
        text = text.replace(
            old_value,
            new_value
        )

    return " ".join(
        text.split()
    )


def load_tariffs():
    if not TARIFF_DATABASE_PATH.exists():
        return []

    try:
        with open(
            TARIFF_DATABASE_PATH,
            "r",
            encoding="utf-8"
        ) as file:
            data = json.load(file)

        if isinstance(data, list):
            return [
                tariff
                for tariff in data
                if isinstance(tariff, dict)
            ]

        if isinstance(data, dict):
            tariffs = data.get(
                "tariffs",
                []
            )

            if isinstance(tariffs, list):
                return [
                    tariff
                    for tariff in tariffs
                    if isinstance(tariff, dict)
                ]

        return []

    except (OSError, json.JSONDecodeError):
        return []


def get_tariff_id(tariff):
    if not isinstance(tariff, dict):
        return ""

    tariff_id = (
        tariff.get("id")
        or tariff.get("tariff_id")
        or tariff.get("code")
        or ""
    )

    return str(
        tariff_id
    )


def get_tariff_subscriber_type(tariff):
    if not isinstance(tariff, dict):
        return ""

    subscriber_type = (
        tariff.get("subscriber_type")
        or tariff.get("subscriber")
        or tariff.get("customer_type")
        or tariff.get("abone_tipi")
        or ""
    )

    return str(
        subscriber_type
    ).strip()


def get_tariff_type(tariff):
    if not isinstance(tariff, dict):
        return ""

    tariff_type = (
        tariff.get("tariff")
        or tariff.get("tariff_type")
        or tariff.get("type")
        or tariff.get("tarife_tipi")
        or ""
    )

    return str(
        tariff_type
    ).strip()


def get_tariff_key(tariff):
    tariff_id = get_tariff_id(
        tariff
    )

    if tariff_id:
        return f"tariff_{tariff_id}"

    subscriber_type = normalize_text(
        get_tariff_subscriber_type(
            tariff
        )
    )

    tariff_type = normalize_text(
        get_tariff_type(
            tariff
        )
    )

    if subscriber_type or tariff_type:
        return (
            f"{subscriber_type}|"
            f"{tariff_type}"
        )

    return str(
        id(tariff)
    )


def get_tariff_name(tariff):
    if not isinstance(tariff, dict):
        return "Tarife"

    subscriber_type = (
        get_tariff_subscriber_type(
            tariff
        )
    )

    tariff_type = get_tariff_type(
        tariff
    )

    if subscriber_type and tariff_type:
        return (
            f"{subscriber_type} — "
            f"{tariff_type}"
        )

    if subscriber_type:
        return subscriber_type

    if tariff_type:
        return tariff_type

    legacy_name = (
        tariff.get("name")
        or tariff.get("tariff_name")
        or tariff.get("id")
        or "Tarife"
    )

    return str(
        legacy_name
    )


def get_day_price(tariff):
    if not isinstance(tariff, dict):
        return 0.0

    possible_keys = [
        "day_price",
        "price",
        "single_price",
        "unit_price",
        "gunduz_price"
    ]

    for key in possible_keys:
        value = safe_float(
            tariff.get(key),
            0
        )

        if value > 0:
            return value

    return 0.0


def get_peak_price(tariff):
    if not isinstance(tariff, dict):
        return 0.0

    possible_keys = [
        "peak_price",
        "puant_price",
        "evening_price"
    ]

    for key in possible_keys:
        value = safe_float(
            tariff.get(key),
            0
        )

        if value > 0:
            return value

    return get_day_price(
        tariff
    )


def get_night_price(tariff):
    if not isinstance(tariff, dict):
        return 0.0

    possible_keys = [
        "night_price",
        "gece_price"
    ]

    for key in possible_keys:
        value = safe_float(
            tariff.get(key),
            0
        )

        if value > 0:
            return value

    return get_day_price(
        tariff
    )


def is_multi_time_tariff(tariff):
    if not isinstance(tariff, dict):
        return False

    tariff_type = normalize_text(
        get_tariff_type(
            tariff
        )
    )

    if "cok zamanli" in tariff_type:
        return True

    if "tek zamanli" in tariff_type:
        return False

    day_price = get_day_price(
        tariff
    )

    peak_price = get_peak_price(
        tariff
    )

    night_price = get_night_price(
        tariff
    )

    prices = {
        round(day_price, 8),
        round(peak_price, 8),
        round(night_price, 8)
    }

    return len(prices) > 1


def tariff_label(tariff):
    name = get_tariff_name(
        tariff
    )

    day_price = get_day_price(
        tariff
    )

    peak_price = get_peak_price(
        tariff
    )

    night_price = get_night_price(
        tariff
    )

    if is_multi_time_tariff(
        tariff
    ):
        return (
            f"{name} | "
            f"Gündüz {day_price:.2f} · "
            f"Puant {peak_price:.2f} · "
            f"Gece {night_price:.2f} TL/kWh"
        )

    if day_price > 0:
        return (
            f"{name} | "
            f"{day_price:.2f} TL/kWh"
        )

    return name


def canonical_subscriber_type(value):
    normalized_value = normalize_text(
        value
    )

    if (
        "organize sanayi" in normalized_value
        or normalized_value == "osb"
        or " osb " in f" {normalized_value} "
    ):
        return "Organize Sanayi Bölgesi"

    if (
        "tarimsal" in normalized_value
        or "tarim" in normalized_value
    ):
        return "Tarımsal Sulama"

    if (
        "sanayi" in normalized_value
        or "fabrika" in normalized_value
    ):
        return "Sanayi"

    if (
        "ticarethane" in normalized_value
        or "ticari" in normalized_value
        or "isletme" in normalized_value
        or "kampus" in normalized_value
        or "hastane" in normalized_value
    ):
        return "Ticarethane"

    if (
        "mesken" in normalized_value
        or "konut" in normalized_value
        or normalized_value == "ev"
        or normalized_value.startswith("ev ")
    ):
        return "Mesken"

    if (
        "off grid" in normalized_value
        or "sebekesiz" in normalized_value
    ):
        return "Off-grid"

    return ""


def detect_grid_profile(project):
    subscriber_type = canonical_subscriber_type(
        project.get(
            "subscriber_type",
            ""
        )
    )

    if subscriber_type:
        return subscriber_type

    profile_text = " ".join(
        [
            str(
                project.get(
                    "assistant_profile",
                    ""
                )
            ),
            str(
                project.get(
                    "project_type",
                    ""
                )
            )
        ]
    )

    detected_profile = canonical_subscriber_type(
        profile_text
    )

    if detected_profile:
        return detected_profile

    return "Mesken"


def find_recommended_tariff(
    tariffs,
    profile_name,
    preferred_tariff_type=""
):
    if not tariffs:
        return None

    canonical_profile = canonical_subscriber_type(
        profile_name
    )

    normalized_tariff_type = normalize_text(
        preferred_tariff_type
    )

    exact_matches = []

    for tariff in tariffs:
        tariff_subscriber_type = (
            canonical_subscriber_type(
                get_tariff_subscriber_type(
                    tariff
                )
            )
        )

        if (
            canonical_profile
            and tariff_subscriber_type
            == canonical_profile
        ):
            exact_matches.append(
                tariff
            )

    if exact_matches:
        if normalized_tariff_type:
            for tariff in exact_matches:
                current_tariff_type = normalize_text(
                    get_tariff_type(
                        tariff
                    )
                )

                if (
                    current_tariff_type
                    == normalized_tariff_type
                ):
                    return tariff

        return exact_matches[0]

    fallback_profiles = {
        "Tarımsal Sulama": [
            "Ticarethane",
            "Sanayi",
            "Mesken"
        ],
        "Off-grid": [
            "Mesken"
        ]
    }

    for fallback_profile in fallback_profiles.get(
        canonical_profile,
        []
    ):
        for tariff in tariffs:
            tariff_subscriber_type = (
                canonical_subscriber_type(
                    get_tariff_subscriber_type(
                        tariff
                    )
                )
            )

            if (
                tariff_subscriber_type
                == fallback_profile
            ):
                if normalized_tariff_type:
                    current_tariff_type = normalize_text(
                        get_tariff_type(
                            tariff
                        )
                    )

                    if (
                        current_tariff_type
                        != normalized_tariff_type
                    ):
                        continue

                return tariff

    if normalized_tariff_type:
        for tariff in tariffs:
            current_tariff_type = normalize_text(
                get_tariff_type(
                    tariff
                )
            )

            if (
                current_tariff_type
                == normalized_tariff_type
            ):
                return tariff

    return tariffs[0]


def get_profile_defaults(profile_name):
    canonical_profile = canonical_subscriber_type(
        profile_name
    )

    if canonical_profile == "Organize Sanayi Bölgesi":
        return {
            "self_consumption_ratio": 92,
            "day_usage_ratio": 45,
            "peak_usage_ratio": 35,
            "night_usage_ratio": 20,
            "note": (
                "OSB tüketimi için sürekli ve yüksek öz tüketimli "
                "bir profil kullanıldı."
            )
        }

    if canonical_profile == "Sanayi":
        return {
            "self_consumption_ratio": 90,
            "day_usage_ratio": 45,
            "peak_usage_ratio": 35,
            "night_usage_ratio": 20,
            "note": (
                "Sanayi tesislerinde gündüz ve puant tüketiminin "
                "yüksek olduğu kabul edildi."
            )
        }

    if canonical_profile == "Ticarethane":
        return {
            "self_consumption_ratio": 85,
            "day_usage_ratio": 65,
            "peak_usage_ratio": 25,
            "night_usage_ratio": 10,
            "note": (
                "Ticari işletmelerde tüketimin büyük kısmının "
                "gündüz saatlerinde gerçekleştiği kabul edildi."
            )
        }

    if canonical_profile == "Tarımsal Sulama":
        return {
            "self_consumption_ratio": 88,
            "day_usage_ratio": 70,
            "peak_usage_ratio": 20,
            "night_usage_ratio": 10,
            "note": (
                "Tarımsal sulama için gündüz ağırlıklı bir tüketim "
                "profili kullanıldı. Veri tabanında özel tarımsal "
                "tarife yoksa en yakın örnek tarife seçilir."
            )
        }

    if canonical_profile == "Off-grid":
        return {
            "self_consumption_ratio": 100,
            "day_usage_ratio": 40,
            "peak_usage_ratio": 30,
            "night_usage_ratio": 30,
            "note": (
                "Proje şebekesiz olarak işaretlendi. Bu sayfadaki "
                "tarife hesabı yalnızca karşılaştırma amacıyla kullanılır."
            )
        }

    return {
        "self_consumption_ratio": 70,
        "day_usage_ratio": 35,
        "peak_usage_ratio": 20,
        "night_usage_ratio": 45,
        "note": (
            "Mesken tüketiminde akşam ve gece kullanımının "
            "daha yüksek olduğu kabul edildi."
        )
    }


def suggest_grid_inputs(
    project,
    tariffs
):
    profile_name = detect_grid_profile(
        project
    )

    recommended_tariff = find_recommended_tariff(
        tariffs=tariffs,
        profile_name=profile_name,
        preferred_tariff_type=project.get(
            "tariff_type",
            ""
        )
    )

    profile_defaults = get_profile_defaults(
        profile_name
    )

    if recommended_tariff:
        tariff_key = get_tariff_key(
            recommended_tariff
        )

        tariff_name = get_tariff_name(
            recommended_tariff
        )

        day_price = get_day_price(
            recommended_tariff
        )

        peak_price = get_peak_price(
            recommended_tariff
        )

        night_price = get_night_price(
            recommended_tariff
        )

    else:
        tariff_key = ""
        tariff_name = ""

        day_price = safe_float(
            project.get("day_price"),
            0
        )

        peak_price = safe_float(
            project.get("peak_price"),
            0
        )

        night_price = safe_float(
            project.get("night_price"),
            0
        )

    annual_consumption = safe_float(
        project.get("annual_energy"),
        0
    )

    return {
        "profile_name": profile_name,
        "tariff_key": tariff_key,
        "tariff_name": tariff_name,
        "annual_consumption_kwh": annual_consumption,
        "day_price": day_price,
        "peak_price": peak_price,
        "night_price": night_price,
        "export_price": safe_float(
            project.get("grid_export_price"),
            0
        ),
        "fixed_annual_fee": safe_float(
            project.get("grid_fixed_annual_fee"),
            0
        ),
        **profile_defaults
    }


def calculate_grid_analysis(
    annual_consumption_kwh,
    annual_pv_production_kwh,
    self_consumption_ratio_percent,
    day_price,
    peak_price,
    night_price,
    day_usage_ratio,
    peak_usage_ratio,
    night_usage_ratio,
    export_price=0,
    fixed_annual_fee=0
):
    annual_consumption_kwh = safe_float(
        annual_consumption_kwh
    )

    annual_pv_production_kwh = safe_float(
        annual_pv_production_kwh
    )

    self_consumption_ratio_percent = safe_float(
        self_consumption_ratio_percent
    )

    day_price = safe_float(day_price)
    peak_price = safe_float(peak_price)
    night_price = safe_float(night_price)

    day_usage_ratio = safe_float(
        day_usage_ratio
    )

    peak_usage_ratio = safe_float(
        peak_usage_ratio
    )

    night_usage_ratio = safe_float(
        night_usage_ratio
    )

    export_price = safe_float(
        export_price
    )

    fixed_annual_fee = safe_float(
        fixed_annual_fee
    )

    if annual_consumption_kwh <= 0:
        return None, (
            "Yıllık tüketim 0 kWh'tan büyük olmalıdır."
        )

    if annual_pv_production_kwh < 0:
        return None, (
            "Yıllık PV üretimi negatif olamaz."
        )

    if (
        day_price < 0
        or peak_price < 0
        or night_price < 0
    ):
        return None, (
            "Elektrik birim fiyatları negatif olamaz."
        )

    if export_price < 0:
        return None, (
            "Enerji satış fiyatı negatif olamaz."
        )

    if fixed_annual_fee < 0:
        return None, (
            "Yıllık sabit şebeke gideri negatif olamaz."
        )

    if self_consumption_ratio_percent < 0:
        return None, (
            "Öz tüketim oranı negatif olamaz."
        )

    if self_consumption_ratio_percent > 100:
        return None, (
            "Öz tüketim oranı %100'den büyük olamaz."
        )

    total_usage_ratio = (
        day_usage_ratio
        + peak_usage_ratio
        + night_usage_ratio
    )

    if total_usage_ratio <= 0:
        return None, (
            "Tüketim dağılım oranlarının toplamı 0 olamaz."
        )

    normalized_day_ratio = (
        day_usage_ratio
        / total_usage_ratio
    )

    normalized_peak_ratio = (
        peak_usage_ratio
        / total_usage_ratio
    )

    normalized_night_ratio = (
        night_usage_ratio
        / total_usage_ratio
    )

    weighted_energy_price = (
        day_price * normalized_day_ratio
        + peak_price * normalized_peak_ratio
        + night_price * normalized_night_ratio
    )

    self_consumption_ratio = (
        self_consumption_ratio_percent
        / 100
    )

    potential_self_consumed_pv = (
        annual_pv_production_kwh
        * self_consumption_ratio
    )

    self_consumed_pv_kwh = min(
        annual_consumption_kwh,
        potential_self_consumed_pv
    )

    grid_consumption_kwh = max(
        0,
        annual_consumption_kwh
        - self_consumed_pv_kwh
    )

    exported_energy_kwh = max(
        0,
        annual_pv_production_kwh
        - self_consumed_pv_kwh
    )

    annual_cost_before_pv = (
        annual_consumption_kwh
        * weighted_energy_price
        + fixed_annual_fee
    )

    grid_energy_cost_after_pv = (
        grid_consumption_kwh
        * weighted_energy_price
    )

    export_revenue = (
        exported_energy_kwh
        * export_price
    )

    annual_net_cost_after_pv = (
        grid_energy_cost_after_pv
        + fixed_annual_fee
        - export_revenue
    )

    annual_savings = (
        annual_cost_before_pv
        - annual_net_cost_after_pv
    )

    consumption_coverage_percent = (
        self_consumed_pv_kwh
        / annual_consumption_kwh
    ) * 100

    grid_dependency_percent = (
        grid_consumption_kwh
        / annual_consumption_kwh
    ) * 100

    result = {
        "annual_consumption_kwh": annual_consumption_kwh,
        "annual_pv_production_kwh": annual_pv_production_kwh,
        "self_consumption_ratio_percent": (
            self_consumption_ratio_percent
        ),
        "self_consumed_pv_kwh": self_consumed_pv_kwh,
        "grid_consumption_kwh": grid_consumption_kwh,
        "exported_energy_kwh": exported_energy_kwh,
        "weighted_energy_price": weighted_energy_price,
        "annual_cost_before_pv": annual_cost_before_pv,
        "grid_energy_cost_after_pv": grid_energy_cost_after_pv,
        "export_revenue": export_revenue,
        "annual_net_cost_after_pv": annual_net_cost_after_pv,
        "annual_savings": annual_savings,
        "consumption_coverage_percent": (
            consumption_coverage_percent
        ),
        "grid_dependency_percent": grid_dependency_percent,
        "monthly_cost_before_pv": (
            annual_cost_before_pv
            / 12
        ),
        "monthly_cost_after_pv": (
            annual_net_cost_after_pv
            / 12
        )
    }

    return result, None