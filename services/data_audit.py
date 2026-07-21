from __future__ import annotations

import importlib.util
import json
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from utils.file_manager import make_json_safe


FIELD_RULES = [
    {
        "key": "annual_consumption_kwh",
        "label": "Yıllık Tüketim",
        "unit": "kWh",
        "target_project_key": "annual_energy",
        "positive_only": True,
        "candidates": [
            (
                "Genel Bilgiler",
                "project",
                ("annual_energy",)
            ),
            (
                "Şebeke Analizi",
                "session",
                (
                    "grid_result",
                    "annual_consumption_kwh"
                )
            ),
            (
                "Simülasyon",
                "session",
                (
                    "simulation_result",
                    "inputs",
                    "annual_consumption_kwh"
                )
            )
        ]
    },
    {
        "key": "pv_power_kwp",
        "label": "PV Kurulu Gücü",
        "unit": "kWp",
        "target_project_key": "pv_power_kwp",
        "positive_only": True,
        "candidates": [
            (
                "PVGIS Analizi",
                "session",
                (
                    "solar_result",
                    "pv_power_kwp"
                )
            ),
            (
                "Proje Verisi",
                "project",
                ("pv_power_kwp",)
            ),
            (
                "Sistem Önerisi",
                "project",
                ("actual_pv_kwp",)
            ),
            (
                "Önerilen PV",
                "project",
                ("recommended_pv_kwp",)
            )
        ]
    },
    {
        "key": "annual_pv_production_kwh",
        "label": "Yıllık PV Üretimi",
        "unit": "kWh",
        "target_project_key": "pv_annual_production",
        "positive_only": True,
        "candidates": [
            (
                "PVGIS Analizi",
                "session",
                (
                    "solar_result",
                    "annual_energy_kwh"
                )
            ),
            (
                "Şebeke Analizi",
                "session",
                (
                    "grid_result",
                    "annual_pv_production_kwh"
                )
            ),
            (
                "Proje Verisi",
                "project",
                ("pv_annual_production",)
            ),
            (
                "Simülasyon",
                "session",
                (
                    "simulation_result",
                    "inputs",
                    "annual_pv_production_kwh"
                )
            )
        ]
    },
    {
        "key": "battery_capacity_kwh",
        "label": "Batarya Kapasitesi",
        "unit": "kWh",
        "target_project_key": "battery_capacity",
        "positive_only": True,
        "candidates": [
            (
                "Batarya Analizi",
                "session",
                (
                    "battery_result",
                    "installed_capacity_kwh"
                )
            ),
            (
                "Proje Verisi",
                "project",
                ("battery_capacity",)
            ),
            (
                "Simülasyon",
                "session",
                (
                    "simulation_result",
                    "inputs",
                    "battery_capacity_kwh"
                )
            )
        ]
    },
    {
        "key": "battery_power_kw",
        "label": "Batarya Gücü",
        "unit": "kW",
        "target_project_key": "battery_power_kw",
        "positive_only": True,
        "candidates": [
            (
                "Batarya Analizi",
                "session",
                (
                    "battery_result",
                    "installed_power_kw"
                )
            ),
            (
                "Proje Verisi",
                "project",
                ("battery_power_kw",)
            ),
            (
                "Simülasyon",
                "session",
                (
                    "simulation_result",
                    "inputs",
                    "battery_power_kw"
                )
            )
        ]
    },
    {
        "key": "annual_savings_tl",
        "label": "Yıllık Tasarruf",
        "unit": "TL",
        "target_project_key": "annual_energy_savings",
        "positive_only": True,
        "candidates": [
            (
                "Şebeke Analizi",
                "session",
                (
                    "grid_result",
                    "annual_savings"
                )
            ),
            (
                "Proje Verisi",
                "project",
                ("annual_energy_savings",)
            )
        ]
    },
    {
        "key": "total_investment_tl",
        "label": "Toplam Yatırım",
        "unit": "TL",
        "target_project_key": "total_investment",
        "positive_only": True,
        "candidates": [
            (
                "Ekonomik Analiz",
                "session",
                (
                    "economics_result",
                    "total_investment"
                )
            ),
            (
                "Proje Verisi",
                "project",
                ("total_investment",)
            )
        ]
    },
    {
        "key": "economic_npv_tl",
        "label": "Net Bugünkü Değer",
        "unit": "TL",
        "target_project_key": "economic_npv",
        "positive_only": False,
        "candidates": [
            (
                "Ekonomik Analiz",
                "session",
                (
                    "economics_result",
                    "npv"
                )
            ),
            (
                "Proje Verisi",
                "project",
                ("economic_npv",)
            )
        ]
    },
    {
        "key": "simple_payback_year",
        "label": "Basit Geri Ödeme",
        "unit": "yıl",
        "target_project_key": "simple_payback_year",
        "positive_only": True,
        "candidates": [
            (
                "Ekonomik Analiz",
                "session",
                (
                    "economics_result",
                    "simple_payback_year"
                )
            ),
            (
                "Proje Verisi",
                "project",
                ("simple_payback_year",)
            )
        ]
    },
    {
        "key": "simulation_self_sufficiency",
        "label": "Simülasyon Öz Yeterliliği",
        "unit": "%",
        "target_project_key": (
            "simulation_self_sufficiency_percent"
        ),
        "positive_only": False,
        "candidates": [
            (
                "Simülasyon Sonucu",
                "session",
                (
                    "simulation_result",
                    "summary",
                    "self_sufficiency_percent"
                )
            ),
            (
                "Proje Verisi",
                "project",
                (
                    "simulation_self_sufficiency_percent",
                )
            )
        ]
    },
    {
        "key": "simulation_final_soc",
        "label": "Simülasyon Gün Sonu SOC",
        "unit": "%",
        "target_project_key": (
            "simulation_final_soc_percent"
        ),
        "positive_only": False,
        "candidates": [
            (
                "Simülasyon Sonucu",
                "session",
                (
                    "simulation_result",
                    "summary",
                    "final_soc_percent"
                )
            ),
            (
                "Proje Verisi",
                "project",
                (
                    "simulation_final_soc_percent",
                )
            )
        ]
    }
]


def safe_float(
    value: Any,
    default: Optional[float] = None
) -> Optional[float]:
    try:
        if value is None or value == "":
            return default

        return float(value)

    except (TypeError, ValueError):
        return default


def get_nested_value(
    data: Any,
    path: Tuple[str, ...]
) -> Any:
    current_value = data

    for key in path:
        if current_value is None:
            return None

        if hasattr(current_value, "get"):
            current_value = current_value.get(
                key
            )

        else:
            return None

    return current_value


def read_candidate_value(
    project: Dict[str, Any],
    session_state,
    source_type: str,
    path: Tuple[str, ...]
) -> Any:
    if source_type == "project":
        return get_nested_value(
            project,
            path
        )

    if source_type == "session":
        return get_nested_value(
            session_state,
            path
        )

    return None


def is_valid_value(
    value: Any,
    positive_only: bool
) -> bool:
    number = safe_float(
        value,
        None
    )

    if number is None:
        return False

    if positive_only:
        return number > 0

    return True


def calculate_difference_percent(
    values: List[float]
) -> float:
    if len(values) < 2:
        return 0.0

    minimum_value = min(
        values
    )

    maximum_value = max(
        values
    )

    reference_value = max(
        abs(minimum_value),
        abs(maximum_value),
        1.0
    )

    return (
        abs(
            maximum_value
            - minimum_value
        )
        / reference_value
        * 100
    )


def get_field_status(
    source_values: List[Dict[str, Any]]
) -> Tuple[str, str, float]:
    if not source_values:
        return (
            "missing",
            "Geçerli veri bulunamadı.",
            0.0
        )

    if len(source_values) == 1:
        return (
            "ok",
            "Tek bir geçerli veri kaynağı bulundu.",
            100.0
        )

    numbers = [
        item["value"]
        for item in source_values
    ]

    difference_percent = (
        calculate_difference_percent(
            numbers
        )
    )

    if difference_percent <= 1:
        return (
            "ok",
            "Modüllerdeki değerler birbiriyle uyumlu.",
            100.0
        )

    if difference_percent <= 5:
        return (
            "minor",
            (
                "Modüller arasında küçük bir "
                "değer farkı bulunuyor."
            ),
            70.0
        )

    return (
        "conflict",
        (
            "Modüller arasında önemli bir "
            "veri uyuşmazlığı bulunuyor."
        ),
        25.0
    )


def collect_field_results(
    project: Dict[str, Any],
    session_state
) -> List[Dict[str, Any]]:
    field_results = []

    for rule in FIELD_RULES:
        source_values = []

        for (
            source_label,
            source_type,
            path
        ) in rule["candidates"]:
            raw_value = read_candidate_value(
                project=project,
                session_state=session_state,
                source_type=source_type,
                path=path
            )

            if not is_valid_value(
                raw_value,
                rule["positive_only"]
            ):
                continue

            source_values.append(
                {
                    "source": source_label,
                    "value": float(
                        raw_value
                    ),
                    "path": ".".join(path)
                }
            )

        canonical_value = None

        if source_values:
            canonical_value = source_values[
                0
            ]["value"]

        status, message, score = (
            get_field_status(
                source_values
            )
        )

        field_results.append(
            {
                "key": rule["key"],
                "label": rule["label"],
                "unit": rule["unit"],
                "target_project_key": (
                    rule[
                        "target_project_key"
                    ]
                ),
                "canonical_value": (
                    canonical_value
                ),
                "canonical_source": (
                    source_values[0]["source"]
                    if source_values
                    else "-"
                ),
                "sources": source_values,
                "status": status,
                "message": message,
                "score": score
            }
        )

    return field_results


def get_canonical_value(
    field_results: List[Dict[str, Any]],
    field_key: str,
    default: float = 0.0
) -> float:
    for field in field_results:
        if field.get("key") != field_key:
            continue

        value = field.get(
            "canonical_value"
        )

        if value is None:
            return default

        return float(value)

    return default


def create_module_check(
    name: str,
    status: str,
    message: str,
    score: float
) -> Dict[str, Any]:
    return {
        "name": name,
        "status": status,
        "message": message,
        "score": score
    }


def build_module_checks(
    project: Dict[str, Any],
    session_state,
    field_results: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    module_checks = []

    annual_consumption = get_canonical_value(
        field_results,
        "annual_consumption_kwh"
    )

    pv_power = get_canonical_value(
        field_results,
        "pv_power_kwp"
    )

    pv_production = get_canonical_value(
        field_results,
        "annual_pv_production_kwh"
    )

    battery_capacity = get_canonical_value(
        field_results,
        "battery_capacity_kwh"
    )

    total_investment = get_canonical_value(
        field_results,
        "total_investment_tl"
    )

    general_complete = bool(
        project.get("project_name")
        and project.get("project_type")
        and annual_consumption > 0
    )

    module_checks.append(
        create_module_check(
            name="Genel Bilgiler",
            status=(
                "success"
                if general_complete
                else "error"
            ),
            message=(
                "Temel proje ve tüketim bilgileri hazır."
                if general_complete
                else (
                    "Proje adı, proje türü veya "
                    "yıllık tüketim eksik."
                )
            ),
            score=(
                100
                if general_complete
                else 0
            )
        )
    )

    location_complete = bool(
        project.get(
            "location_confirmed",
            False
        )
        and project.get("latitude") is not None
        and project.get("longitude") is not None
    )

    module_checks.append(
        create_module_check(
            name="Harita ve Konum",
            status=(
                "success"
                if location_complete
                else "warning"
            ),
            message=(
                "Kesin proje konumu onaylanmış."
                if location_complete
                else (
                    "Kesin proje konumu henüz "
                    "kullanıcı tarafından onaylanmamış."
                )
            ),
            score=(
                100
                if location_complete
                else 40
            )
        )
    )

    solar_result = session_state.get(
        "solar_result",
        {}
    )

    solar_complete = bool(
        solar_result
        and pv_power > 0
        and pv_production > 0
    )

    module_checks.append(
        create_module_check(
            name="PV Sistemi",
            status=(
                "success"
                if solar_complete
                else "warning"
            ),
            message=(
                "PVGIS üretim analizi hazır."
                if solar_complete
                else (
                    "PVGIS üretim analizi veya "
                    "PV sonuçları eksik."
                )
            ),
            score=(
                100
                if solar_complete
                else 35
            )
        )
    )

    battery_result = session_state.get(
        "battery_result",
        {}
    )

    battery_complete = bool(
        battery_result
        and battery_capacity > 0
    )

    module_checks.append(
        create_module_check(
            name="Batarya",
            status=(
                "success"
                if battery_complete
                else "warning"
            ),
            message=(
                "Batarya boyutlandırma sonucu hazır."
                if battery_complete
                else (
                    "Batarya boyutlandırma sonucu "
                    "henüz tamamlanmamış."
                )
            ),
            score=(
                100
                if battery_complete
                else 35
            )
        )
    )

    grid_result = session_state.get(
        "grid_result",
        {}
    )

    grid_complete = bool(
        grid_result
        or project.get(
            "annual_cost_before_pv"
        ) is not None
    )

    module_checks.append(
        create_module_check(
            name="Şebeke Analizi",
            status=(
                "success"
                if grid_complete
                else "warning"
            ),
            message=(
                "Şebeke ve tarife analizi hazır."
                if grid_complete
                else (
                    "Şebeke ve tarife analizi "
                    "henüz tamamlanmamış."
                )
            ),
            score=(
                100
                if grid_complete
                else 35
            )
        )
    )

    simulation_result = session_state.get(
        "simulation_result",
        {}
    )

    simulation_complete = bool(
        simulation_result
        or (
            "simulation_self_sufficiency_percent"
            in project
        )
    )

    module_checks.append(
        create_module_check(
            name="Simülasyon",
            status=(
                "success"
                if simulation_complete
                else "warning"
            ),
            message=(
                "24 saatlik simülasyon sonucu hazır."
                if simulation_complete
                else (
                    "24 saatlik simülasyon "
                    "henüz tamamlanmamış."
                )
            ),
            score=(
                100
                if simulation_complete
                else 35
            )
        )
    )

    economics_result = session_state.get(
        "economics_result",
        {}
    )

    economics_complete = bool(
        economics_result
        and total_investment > 0
    )

    module_checks.append(
        create_module_check(
            name="Ekonomik Analiz",
            status=(
                "success"
                if economics_complete
                else "warning"
            ),
            message=(
                "Ekonomik fizibilite sonucu hazır."
                if economics_complete
                else (
                    "Ekonomik fizibilite analizi "
                    "henüz tamamlanmamış."
                )
            ),
            score=(
                100
                if economics_complete
                else 35
            )
        )
    )

    validation_result = session_state.get(
        "validation_result",
        {}
    )

    validation_complete = bool(
        validation_result
        or (
            "validation_readiness_score"
            in project
        )
    )

    module_checks.append(
        create_module_check(
            name="Proje Kontrolü",
            status=(
                "success"
                if validation_complete
                else "warning"
            ),
            message=(
                "Akıllı proje kontrolü çalıştırılmış."
                if validation_complete
                else (
                    "Akıllı proje kontrolü "
                    "henüz çalıştırılmamış."
                )
            ),
            score=(
                100
                if validation_complete
                else 35
            )
        )
    )

    reportlab_available = (
        importlib.util.find_spec(
            "reportlab"
        )
        is not None
    )

    module_checks.append(
        create_module_check(
            name="PDF Rapor Motoru",
            status=(
                "success"
                if reportlab_available
                else "error"
            ),
            message=(
                "ReportLab kurulu ve PDF motoru hazır."
                if reportlab_available
                else (
                    "ReportLab bulunamadı. "
                    "PDF raporu oluşturulamaz."
                )
            ),
            score=(
                100
                if reportlab_available
                else 0
            )
        )
    )

    try:
        test_package = {
            "project": make_json_safe(
                project
            ),
            "solar_result": make_json_safe(
                solar_result
            ),
            "battery_result": make_json_safe(
                battery_result
            ),
            "grid_result": make_json_safe(
                grid_result
            ),
            "simulation_result": make_json_safe(
                simulation_result
            ),
            "economics_result": make_json_safe(
                economics_result
            )
        }

        json.dumps(
            test_package,
            ensure_ascii=False
        )

        package_status = "success"
        package_message = (
            "Proje ve analiz verileri JSON "
            "dosyasına kaydedilebilir."
        )
        package_score = 100

    except Exception as error:
        package_status = "error"
        package_message = (
            "Proje dosyası oluşturma testi "
            f"başarısız: {error}"
        )
        package_score = 0

    module_checks.append(
        create_module_check(
            name="Proje Kaydetme",
            status=package_status,
            message=package_message,
            score=package_score
        )
    )

    return module_checks


def calculate_summary(
    field_results: List[Dict[str, Any]],
    module_checks: List[Dict[str, Any]]
) -> Dict[str, Any]:
    field_score = (
        sum(
            field["score"]
            for field in field_results
        )
        / len(field_results)
        if field_results
        else 0
    )

    module_score = (
        sum(
            module["score"]
            for module in module_checks
        )
        / len(module_checks)
        if module_checks
        else 0
    )

    overall_score = (
        module_score * 0.65
        + field_score * 0.35
    )

    conflict_count = sum(
        1
        for field in field_results
        if field["status"] == "conflict"
    )

    minor_count = sum(
        1
        for field in field_results
        if field["status"] == "minor"
    )

    missing_count = sum(
        1
        for field in field_results
        if field["status"] == "missing"
    )

    error_module_count = sum(
        1
        for module in module_checks
        if module["status"] == "error"
    )

    warning_module_count = sum(
        1
        for module in module_checks
        if module["status"] == "warning"
    )

    if (
        error_module_count > 0
        or conflict_count > 0
    ):
        overall_status = (
            "Düzeltme gerekli"
        )

    elif (
        warning_module_count > 0
        or missing_count > 0
        or minor_count > 0
    ):
        overall_status = (
            "Bazı modüller eksik"
        )

    else:
        overall_status = (
            "Sistem uyumlu"
        )

    return {
        "field_score": round(
            field_score,
            1
        ),
        "module_score": round(
            module_score,
            1
        ),
        "overall_score": round(
            overall_score,
            1
        ),
        "conflict_count": conflict_count,
        "minor_count": minor_count,
        "missing_count": missing_count,
        "error_module_count": (
            error_module_count
        ),
        "warning_module_count": (
            warning_module_count
        ),
        "overall_status": overall_status
    }


def run_system_audit(
    project: Dict[str, Any],
    session_state
) -> Dict[str, Any]:
    field_results = collect_field_results(
        project=project,
        session_state=session_state
    )

    module_checks = build_module_checks(
        project=project,
        session_state=session_state,
        field_results=field_results
    )

    summary = calculate_summary(
        field_results=field_results,
        module_checks=module_checks
    )

    return {
        "generated_at": datetime.now().isoformat(
            timespec="seconds"
        ),
        "summary": summary,
        "fields": field_results,
        "modules": module_checks
    }


def synchronize_project_data(
    project: Dict[str, Any],
    field_results: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    updated_fields = []

    for field in field_results:
        canonical_value = field.get(
            "canonical_value"
        )

        target_project_key = field.get(
            "target_project_key"
        )

        if (
            canonical_value is None
            or not target_project_key
        ):
            continue

        old_value = project.get(
            target_project_key
        )

        new_value = float(
            canonical_value
        )

        if safe_float(
            old_value,
            None
        ) == new_value:
            continue

        project[
            target_project_key
        ] = new_value

        updated_fields.append(
            {
                "label": field.get(
                    "label"
                ),
                "project_key": (
                    target_project_key
                ),
                "old_value": old_value,
                "new_value": new_value,
                "source": field.get(
                    "canonical_source"
                )
            }
        )

    return updated_fields