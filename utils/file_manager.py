from __future__ import annotations

import copy
import json
import math
import re
from datetime import date, datetime
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from core.project_state import (
    DEFAULT_PROJECT_DATA,
    migrate_critical_load_fields,
)


PROJECT_FILE_VERSION = "2.3"
MAX_PROJECT_FILE_SIZE_BYTES = 5 * 1024 * 1024
MAX_JSON_DEPTH = 20
MAX_JSON_ITEMS = 10_000
MAX_JSON_STRING_LENGTH = 5_000
MAX_ABSOLUTE_NUMBER = 1e18


ANALYSIS_SESSION_KEYS = {
    "solar_result": "solar",
    "battery_result": "battery",
    "grid_result": "grid",
    "simulation_result": "simulation",
    "scenario_result": "scenarios",
    "economics_result": "economics",
    "validation_result": "validation",
}

ALLOWED_ANALYSIS_KEYS = set(ANALYSIS_SESSION_KEYS.values())


# Proje sözlüğüne hesap modülleri tarafından sonradan eklenen sayısal alanlar.
EXTRA_NUMERIC_FIELDS = {
    "pv_power_kwp",
    "pv_annual_production",
    "actual_pv_kwp",
    "recommended_pv_kwp",
    "recommended_inverter_kw",
    "inverter_ac_power_kw",
    "inverter_power_kw",
    "selected_inverter_power_kw",
    "panel_area_total",
    "total_panel_area",
    "pv_required_area",
    "recommended_area",
    "battery_power_kw",
    "battery_usable_capacity",
    "backup_hours",
    "estimated_backup_hours",
    "battery_reserve_percent",
    "minimum_soc",
    "maximum_soc",
    "grid_day_usage_ratio",
    "grid_peak_usage_ratio",
    "grid_night_usage_ratio",
    "grid_export_price",
    "grid_fixed_annual_fee",
    "pv_self_consumption_ratio",
    "annual_self_consumed_pv",
    "annual_grid_consumption",
    "annual_exported_energy",
    "annual_cost_before_pv",
    "annual_cost_after_pv",
    "annual_energy_savings",
    "grid_dependency_percent",
    "pv_unit_cost",
    "battery_unit_cost",
    "ems_fixed_cost",
    "contingency_percent",
    "annual_om_percent",
    "pv_degradation_percent",
    "battery_replacement_ratio_percent",
    "simple_payback_year",
    "discounted_payback_year",
    "economic_npv",
    "economic_irr_percent",
    "economic_roi_percent",
    "total_investment",
    "lifetime_net_profit",
    "simulation_self_sufficiency_percent",
    "simulation_pv_self_consumption_percent",
    "simulation_final_soc_percent",
    "simulation_grid_import_kwh",
    "simulation_grid_export_kwh",
    "simulation_unmet_load_kwh",
    "simulation_equivalent_cycle_count",
    "selected_scenario_pv_kwp",
    "selected_scenario_battery_kwh",
    "selected_scenario_self_sufficiency",
    "selected_scenario_investment",
    "selected_scenario_npv",
    "validation_readiness_score",
    "validation_success_count",
    "validation_warning_count",
    "validation_error_count",
    "system_test_module_score",
    "system_test_field_score",
    "system_test_overall_score",
    "system_test_conflict_count",
}

EXTRA_INTEGER_FIELDS = {
    "battery_replacement_year",
    "simulation_month",
}

EXTRA_TEXT_FIELDS = {
    "battery_usage_profile",
    "simulation_profile",
    "selected_scenario_name",
    "grid_tariff_name",
    "grid_tariff_subscriber_type",
    "validation_generated_at",
    "validation_overall_status",
    "system_test_generated_at",
    "system_test_status",
}

EXTRA_DICTIONARY_FIELDS = {
    "scenario_comparison",
}

OPTIONAL_NUMERIC_FIELDS = {
    "latitude",
    "longitude",
}

BOOLEAN_FIELDS = {
    "location_confirmed",
}

IDENTIFIER_FIELDS = {
    "selected_panel_id",
    "selected_inverter_id",
    "selected_battery_id",
    "selected_tariff_id",
}

FIELD_LABELS = {
    "annual_energy": "Yıllık tüketim",
    "daily_energy": "Günlük tüketim",
    "peak_power": "Pik güç",
    "critical_load": "Kritik yük",
    "critical_load_percent": "Kritik yük oranı",
    "latitude": "Enlem",
    "longitude": "Boylam",
    "battery_capacity": "Batarya kapasitesi",
    "battery_efficiency": "Batarya verimi",
    "battery_dod": "Batarya DoD",
    "battery_soc_min": "Minimum SOC",
    "battery_soc_max": "Maksimum SOC",
    "pv_power_kwp": "PV gücü",
    "analysis_year": "Analiz süresi",
    "power_factor": "Güç faktörü",
}

TEXT_FIELD_MAX_LENGTHS = {
    "project_name": 120,
    "company": 120,
    "customer": 120,
    "project_type": 120,
    "description": 2_000,
    "assistant_profile": 120,
    "assistant_note": 2_000,
    "country": 120,
    "city": 120,
    "district": 120,
    "neighborhood": 120,
    "postal_code": 40,
    "address": 500,
    "distribution_company": 120,
    "grid_tariff_name": 200,
    "grid_tariff_subscriber_type": 120,
    "selected_scenario_name": 200,
}

# Bu aralıklar hem hatalı kullanıcı girişlerini hem de Streamlit widget
# aralıklarının dışında kalan elle düzenlenmiş JSON değerlerini engeller.
NUMERIC_RANGES = {
    "latitude": (-90.0, 90.0),
    "longitude": (-180.0, 180.0),
    "elevation": (-500.0, 9_000.0),
    "power_factor": (0.0, 1.0),
    "critical_load_percent": (0.0, 100.0),
    "panel_tilt": (0.0, 90.0),
    "panel_azimuth": (0.0, 360.0),
    "battery_efficiency": (1.0, 100.0),
    "battery_dod": (1.0, 100.0),
    "battery_soc_min": (0.0, 99.0),
    "battery_soc_max": (1.0, 100.0),
    "minimum_soc": (0.0, 99.0),
    "maximum_soc": (1.0, 100.0),
    "analysis_year": (1.0, 50.0),
    "battery_replacement_year": (0.0, 50.0),
    "simulation_month": (1.0, 12.0),
    "inflation": (0.0, 200.0),
    "discount_rate": (0.0, 200.0),
    "electricity_increase": (0.0, 200.0),
    "pv_degradation_percent": (0.0, 10.0),
}

PERCENTAGE_FIELDS = {
    "battery_reserve_percent",
    "grid_day_usage_ratio",
    "grid_peak_usage_ratio",
    "grid_night_usage_ratio",
    "pv_self_consumption_ratio",
    "grid_dependency_percent",
    "contingency_percent",
    "annual_om_percent",
    "battery_replacement_ratio_percent",
    "simulation_self_sufficiency_percent",
    "simulation_pv_self_consumption_percent",
    "simulation_final_soc_percent",
    "selected_scenario_self_sufficiency",
    "validation_readiness_score",
    "system_test_module_score",
    "system_test_field_score",
    "system_test_overall_score",
}

NONNEGATIVE_FIELDS = {
    "contract_power",
    "daily_energy",
    "annual_energy",
    "peak_power",
    "critical_load",
    "roof_area",
    "usable_area",
    "battery_capacity",
    "manual_panel_count",
    "manual_inverter_count",
    "manual_battery_count",
} | {
    field_name
    for field_name in EXTRA_NUMERIC_FIELDS
    if field_name not in {
        "economic_npv",
        "economic_irr_percent",
        "economic_roi_percent",
        "lifetime_net_profit",
        "selected_scenario_npv",
    }
}


def make_json_safe(value: Any) -> Any:
    """Python/NumPy/Pandas değerlerini güvenli JSON değerlerine dönüştürür."""

    if value is None or isinstance(value, (bool, int, str)):
        return value

    if isinstance(value, float):
        return value if math.isfinite(value) else None

    if isinstance(value, (datetime, date)):
        return value.isoformat()

    if isinstance(value, Path):
        return str(value)

    if isinstance(value, bytes):
        return None

    if isinstance(value, dict):
        return {
            str(key): make_json_safe(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple, set)):
        return [make_json_safe(item) for item in value]

    if hasattr(value, "item"):
        try:
            return make_json_safe(value.item())
        except (TypeError, ValueError, OverflowError):
            pass

    if hasattr(value, "to_dict"):
        try:
            return make_json_safe(value.to_dict())
        except (TypeError, ValueError, OverflowError):
            pass

    return str(value)


def clean_filename(value: str) -> str:
    value = str(value or "").strip().lower()[:80]

    value = value.translate(
        str.maketrans(
            {
                "ç": "c",
                "ğ": "g",
                "ı": "i",
                "ö": "o",
                "ş": "s",
                "ü": "u",
            }
        )
    )
    value = re.sub(r"[^a-z0-9]+", "_", value).strip("_")

    return value or "microgrid_pro_projesi"


def create_project_filename(project: Dict[str, Any]) -> str:
    project_name = clean_filename(
        project.get("project_name", "microgrid_pro_projesi")
    )
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    return f"{project_name}_{timestamp}.json"


def collect_analysis_results(session_state) -> Dict[str, Any]:
    return {
        package_key: make_json_safe(session_state.get(session_key) or {})
        for session_key, package_key in ANALYSIS_SESSION_KEYS.items()
    }


def create_project_package(
    project: Dict[str, Any],
    session_state,
) -> Dict[str, Any]:
    return {
        "file_type": "Microgrid Pro Project",
        "file_version": PROJECT_FILE_VERSION,
        "saved_at": datetime.now().isoformat(timespec="seconds"),
        "project": make_json_safe(project),
        "analysis_results": collect_analysis_results(session_state),
    }


def project_package_to_bytes(package: Dict[str, Any]) -> bytes:
    json_text = json.dumps(
        make_json_safe(package),
        ensure_ascii=False,
        indent=4,
        allow_nan=False,
    )
    file_bytes = json_text.encode("utf-8")

    if len(file_bytes) > MAX_PROJECT_FILE_SIZE_BYTES:
        raise ValueError(
            "Proje dosyası 5 MB sınırını aşıyor. Gereksiz veya aşırı "
            "büyük analiz verilerini temizleyip tekrar deneyin."
        )

    return file_bytes


def create_project_download(
    project: Dict[str, Any],
    session_state,
) -> Tuple[bytes, str]:
    package = create_project_package(
        project=project,
        session_state=session_state,
    )
    return project_package_to_bytes(package), create_project_filename(project)


def _field_label(field_name: str) -> str:
    return FIELD_LABELS.get(field_name, field_name)


def _coerce_number(
    value: Any,
    field_name: str,
    *,
    integer: bool = False,
    allow_none: bool = False,
) -> Tuple[Optional[Any], Optional[str]]:
    if value is None or value == "":
        if allow_none:
            return None, None
        return None, f"'{_field_label(field_name)}' alanı boş veya geçersiz."

    if isinstance(value, bool):
        return None, f"'{_field_label(field_name)}' alanı sayısal olmalıdır."

    if isinstance(value, str):
        cleaned_value = value.strip()
        if not cleaned_value:
            if allow_none:
                return None, None
            return None, f"'{_field_label(field_name)}' alanı boş bırakılamaz."

        if "," in cleaned_value and "." not in cleaned_value:
            cleaned_value = cleaned_value.replace(",", ".")

        try:
            numeric_value = float(cleaned_value)
        except ValueError:
            return None, (
                f"'{_field_label(field_name)}' alanındaki '{value}' "
                "değeri sayıya dönüştürülemedi."
            )
    elif isinstance(value, (int, float)):
        numeric_value = float(value)
    else:
        return None, f"'{_field_label(field_name)}' alanı sayısal olmalıdır."

    if not math.isfinite(numeric_value):
        return None, (
            f"'{_field_label(field_name)}' alanında NaN veya sonsuz "
            "değer kullanılamaz."
        )

    if abs(numeric_value) > MAX_ABSOLUTE_NUMBER:
        return None, f"'{_field_label(field_name)}' alanı güvenli sınırı aşıyor."

    if integer:
        if not numeric_value.is_integer():
            return None, f"'{_field_label(field_name)}' alanı tam sayı olmalıdır."
        return int(numeric_value), None

    return float(numeric_value), None


def _coerce_boolean(
    value: Any,
    field_name: str,
) -> Tuple[Optional[bool], Optional[str]]:
    if isinstance(value, bool):
        return value, None

    if isinstance(value, int) and value in (0, 1):
        return bool(value), None

    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in {"true", "1", "evet", "yes"}:
            return True, None
        if normalized in {"false", "0", "hayır", "hayir", "no"}:
            return False, None

    return None, f"'{_field_label(field_name)}' alanı doğru/yanlış olmalıdır."


def _coerce_text(
    value: Any,
    field_name: str,
) -> Tuple[Optional[str], Optional[str]]:
    if value is None:
        return "", None

    if isinstance(value, (dict, list, tuple, set)):
        return None, f"'{_field_label(field_name)}' alanı metin olmalıdır."

    text_value = str(value)
    max_length = TEXT_FIELD_MAX_LENGTHS.get(field_name, 300)

    if len(text_value) > max_length:
        return None, (
            f"'{_field_label(field_name)}' alanı en fazla {max_length} "
            "karakter olabilir."
        )

    return text_value, None


def _default_numeric_fields() -> Tuple[set[str], set[str]]:
    float_fields: set[str] = set()
    integer_fields: set[str] = set()

    for field_name, default_value in DEFAULT_PROJECT_DATA.items():
        if isinstance(default_value, bool):
            continue
        if isinstance(default_value, int):
            integer_fields.add(field_name)
        elif isinstance(default_value, float):
            float_fields.add(field_name)

    integer_fields.update(EXTRA_INTEGER_FIELDS)
    float_fields.update(EXTRA_NUMERIC_FIELDS)
    float_fields.update(OPTIONAL_NUMERIC_FIELDS)

    # Mühendislik alanları JSON'da ondalıklı olabilir.
    float_fields.update(
        {
            "contract_power",
            "daily_energy",
            "annual_energy",
            "peak_power",
            "critical_load_percent",
            "critical_load",
            "elevation",
            "roof_area",
            "usable_area",
            "panel_tilt",
            "panel_azimuth",
            "battery_capacity",
            "battery_efficiency",
            "battery_dod",
            "battery_soc_min",
            "battery_soc_max",
            "inflation",
            "discount_rate",
            "electricity_increase",
            "day_price",
            "peak_price",
            "night_price",
            "power_factor",
        }
    )
    integer_fields.difference_update(float_fields)
    return float_fields, integer_fields


def _known_project_fields() -> set[str]:
    return (
        set(DEFAULT_PROJECT_DATA.keys())
        | EXTRA_NUMERIC_FIELDS
        | EXTRA_INTEGER_FIELDS
        | EXTRA_TEXT_FIELDS
        | EXTRA_DICTIONARY_FIELDS
        | IDENTIFIER_FIELDS
    )


def _has_project_signature(project_data: Dict[str, Any]) -> bool:
    if not project_data:
        return False
    recognized_fields = set(project_data.keys()) & _known_project_fields()
    return len(recognized_fields) >= 3


def _validate_json_complexity(value: Any) -> Optional[str]:
    item_count = 0
    stack = [(value, 0)]

    while stack:
        current, depth = stack.pop()
        item_count += 1

        if item_count > MAX_JSON_ITEMS:
            return "JSON dosyası izin verilen veri öğesi sınırını aşıyor."

        if depth > MAX_JSON_DEPTH:
            return "JSON dosyası izin verilen iç içe veri derinliğini aşıyor."

        if isinstance(current, str):
            if len(current) > MAX_JSON_STRING_LENGTH:
                return (
                    "JSON dosyasında izin verilenden uzun bir metin alanı var."
                )
        elif isinstance(current, dict):
            for key, item in current.items():
                if len(str(key)) > 200:
                    return "JSON dosyasında izin verilenden uzun bir alan adı var."
                stack.append((item, depth + 1))
        elif isinstance(current, list):
            for item in current:
                stack.append((item, depth + 1))

    return None


def _validate_numeric_ranges(project: Dict[str, Any]) -> Optional[str]:
    for field_name, (minimum, maximum) in NUMERIC_RANGES.items():
        value = project.get(field_name)
        if value is None:
            continue
        if not minimum <= float(value) <= maximum:
            return (
                f"'{_field_label(field_name)}' alanı {minimum:g} ile "
                f"{maximum:g} arasında olmalıdır."
            )

    for field_name in PERCENTAGE_FIELDS:
        value = project.get(field_name)
        if value is not None and not 0 <= float(value) <= 100:
            return f"'{_field_label(field_name)}' alanı %0 ile %100 arasında olmalıdır."

    for field_name in NONNEGATIVE_FIELDS:
        value = project.get(field_name)
        if value is not None and float(value) < 0:
            return f"'{_field_label(field_name)}' alanı negatif olamaz."

    for field_name in {
        "manual_panel_count",
        "manual_inverter_count",
        "manual_battery_count",
    }:
        value = project.get(field_name)
        if value is not None and int(value) > 10_000_000:
            return f"'{_field_label(field_name)}' alanı güvenli adet sınırını aşıyor."

    soc_min = float(project.get("battery_soc_min", 0))
    soc_max = float(project.get("battery_soc_max", 100))
    if soc_min >= soc_max:
        return "Minimum SOC, maksimum SOC değerinden küçük olmalıdır."

    minimum_soc = project.get("minimum_soc")
    maximum_soc = project.get("maximum_soc")
    if minimum_soc is not None and maximum_soc is not None:
        if float(minimum_soc) >= float(maximum_soc):
            return "Simülasyon minimum SOC değeri maksimum SOC'den küçük olmalıdır."

    if project.get("location_confirmed") and (
        project.get("latitude") is None or project.get("longitude") is None
    ):
        return "Konum onaylı görünüyorsa enlem ve boylam boş olamaz."

    return None


def _normalize_project_data(
    project_data: Dict[str, Any],
) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    if not isinstance(project_data, dict):
        return None, "Dosyadaki proje bilgileri bir JSON nesnesi olmalıdır."

    if not _has_project_signature(project_data):
        return None, (
            "Dosya geçerli bir Microgrid Pro projesine benzemiyor. "
            "En az üç tanınan proje alanı bulunmalıdır."
        )

    # Tanınmayan alanlar aktif session_state'e taşınmaz.
    known_fields = _known_project_fields()
    normalized_project = {
        key: copy.deepcopy(value)
        for key, value in project_data.items()
        if key in known_fields
    }

    migrate_critical_load_fields(normalized_project)
    float_fields, integer_fields = _default_numeric_fields()

    for field_name in float_fields:
        if field_name not in normalized_project:
            continue
        value, error = _coerce_number(
            normalized_project.get(field_name),
            field_name,
            allow_none=(field_name in OPTIONAL_NUMERIC_FIELDS),
        )
        if error:
            return None, error
        normalized_project[field_name] = value

    for field_name in integer_fields:
        if field_name not in normalized_project:
            continue
        value, error = _coerce_number(
            normalized_project.get(field_name),
            field_name,
            integer=True,
        )
        if error:
            return None, error
        normalized_project[field_name] = value

    for field_name in BOOLEAN_FIELDS:
        if field_name not in normalized_project:
            continue
        value, error = _coerce_boolean(
            normalized_project.get(field_name),
            field_name,
        )
        if error:
            return None, error
        normalized_project[field_name] = value

    text_fields = {
        field_name
        for field_name, default_value in DEFAULT_PROJECT_DATA.items()
        if isinstance(default_value, str)
    } | EXTRA_TEXT_FIELDS

    for field_name in text_fields:
        if field_name not in normalized_project:
            continue
        value, error = _coerce_text(
            normalized_project.get(field_name),
            field_name,
        )
        if error:
            return None, error
        normalized_project[field_name] = value

    for field_name in IDENTIFIER_FIELDS:
        if field_name not in normalized_project:
            continue
        value = normalized_project.get(field_name)
        if value is not None and not isinstance(value, (str, int)):
            return None, f"'{_field_label(field_name)}' kimlik değeri geçersiz."
        if isinstance(value, str) and len(value) > 200:
            return None, f"'{_field_label(field_name)}' kimlik değeri çok uzun."

    for field_name in EXTRA_DICTIONARY_FIELDS:
        if field_name not in normalized_project:
            continue
        value = normalized_project.get(field_name)
        if value is None:
            normalized_project[field_name] = {}
        elif not isinstance(value, dict):
            return None, f"'{_field_label(field_name)}' bir JSON nesnesi olmalıdır."

    complete_project = copy.deepcopy(DEFAULT_PROJECT_DATA)
    complete_project.update(normalized_project)

    range_error = _validate_numeric_ranges(complete_project)
    if range_error:
        return None, range_error

    return make_json_safe(complete_project), None


def _normalize_analysis_results(
    analysis_results: Any,
) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    if analysis_results is None:
        return {}, None

    if not isinstance(analysis_results, dict):
        return None, "Dosyadaki analiz sonuçları bir JSON nesnesi olmalıdır."

    normalized_results: Dict[str, Any] = {}

    for analysis_name in ALLOWED_ANALYSIS_KEYS:
        result = analysis_results.get(analysis_name, {})
        if result in (None, {}):
            normalized_results[analysis_name] = {}
            continue
        if not isinstance(result, dict):
            return None, (
                f"'{analysis_name}' analiz sonucu geçerli bir JSON nesnesi değil."
            )
        normalized_results[analysis_name] = make_json_safe(result)

    return normalized_results, None


def read_project_file(
    file_bytes: bytes,
) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    if not isinstance(file_bytes, (bytes, bytearray)):
        return None, "Proje dosyası ikili veri olarak okunamadı."

    if not file_bytes:
        return None, "Seçilen proje dosyası boş."

    if len(file_bytes) > MAX_PROJECT_FILE_SIZE_BYTES:
        return None, "Proje dosyası en fazla 5 MB olabilir."

    try:
        text = bytes(file_bytes).decode("utf-8-sig")
    except UnicodeDecodeError:
        return None, (
            "Dosya UTF-8 biçiminde okunamadı. Geçerli bir "
            "Microgrid Pro JSON dosyası seçmelisin."
        )

    if not text.strip():
        return None, "Seçilen proje dosyası boş."

    try:
        loaded_data = json.loads(text)
    except json.JSONDecodeError as error:
        return None, (
            "JSON dosyası okunamadı. "
            f"Hata konumu: satır {error.lineno}, sütun {error.colno}."
        )
    except (RecursionError, MemoryError):
        return None, "JSON dosyası güvenli biçimde işlenemeyecek kadar karmaşık."

    complexity_error = _validate_json_complexity(loaded_data)
    if complexity_error:
        return None, complexity_error

    if not isinstance(loaded_data, dict):
        return None, "Proje dosyasının ana içeriği bir JSON nesnesi olmalıdır."

    if "project" in loaded_data:
        project_data = loaded_data.get("project")
        normalized_project, project_error = _normalize_project_data(project_data)
        if project_error:
            return None, project_error

        normalized_analyses, analysis_error = _normalize_analysis_results(
            loaded_data.get("analysis_results", {})
        )
        if analysis_error:
            return None, analysis_error

        file_type = str(
            loaded_data.get("file_type", "Microgrid Pro Project")
        )[:200]
        file_version = str(loaded_data.get("file_version", "1.0"))[:40]
        saved_at_value = loaded_data.get("saved_at")
        saved_at = None if saved_at_value is None else str(saved_at_value)[:100]

        return {
            "file_type": file_type,
            "file_version": file_version,
            "saved_at": saved_at,
            "project": normalized_project,
            "analysis_results": normalized_analyses,
        }, None

    # Eski düz proje JSON biçimiyle geriye uyumluluk.
    normalized_project, project_error = _normalize_project_data(loaded_data)
    if project_error:
        return None, project_error

    return {
        "file_type": "Microgrid Pro Legacy Project",
        "file_version": "1.0",
        "saved_at": None,
        "project": normalized_project,
        "analysis_results": {},
    }, None


def get_package_summary(package: Dict[str, Any]) -> Dict[str, Any]:
    project = package.get("project", {})
    analysis_results = package.get("analysis_results", {})

    analysis_names = {
        "solar": "PV Analizi",
        "battery": "Batarya Analizi",
        "grid": "Şebeke Analizi",
        "simulation": "Simülasyon",
        "scenarios": "Senaryo Karşılaştırması",
        "economics": "Ekonomik Analiz",
        "validation": "Proje Kontrolü",
    }
    available_analyses = [
        display_name
        for key, display_name in analysis_names.items()
        if analysis_results.get(key)
    ]

    return {
        "project_name": project.get("project_name") or "İsimsiz Proje",
        "project_type": project.get("project_type") or "-",
        "city": project.get("city") or "-",
        "customer": project.get("customer") or "-",
        "file_version": package.get("file_version", "-"),
        "saved_at": package.get("saved_at") or "-",
        "available_analyses": available_analyses,
    }
