"""Analiz sonuçlarının güncelliğini yöneten merkezi servis.

Streamlit her kullanıcı etkileşiminde betiği yeniden çalıştırır. Bu servis,
analiz girdilerinin önceki çalıştırmaya göre değişip değişmediğini takip eder.
Bir girdi değiştiğinde artık geçerli olmayan analiz sonuçlarını temizler ve
kullanıcıya yeniden hesaplama gerektiğini bildirir.
"""

from __future__ import annotations

import hashlib
import json
import math
from typing import Any

import streamlit as st

from core.project_state import get_project


_MISSING = "__MICROGRID_MISSING_VALUE__"
_BASELINE_KEY = "_result_freshness_baseline"
_RUN_START_PROJECT_KEY = "_result_freshness_run_start_project"
_RUN_START_RESULTS_KEY = "_result_freshness_run_start_results"
_PENDING_NOTICES_KEY = "_result_freshness_pending_notices"


RESULT_LABELS = {
    "solar_result": "PV üretim analizi",
    "battery_result": "batarya boyutlandırması",
    "grid_result": "şebeke ve tarife analizi",
    "simulation_result": "24 saatlik simülasyon",
    "scenario_result": "senaryo karşılaştırması",
    "economics_result": "ekonomik analiz",
    "validation_result": "proje kontrolü",
}


RESULT_KEYS = tuple(RESULT_LABELS.keys())


# Widget anahtarları, sadece kullanıcının analiz formunda değiştirdiği girdileri
# içerir. Grafik büyütme/sıfırlama gibi görsel kontroller burada yer almaz.
WIDGET_GROUPS = {
    "solar_inputs": (
        "solar_pv_power_input",
        "solar_tilt_input",
        "solar_azimuth_input",
        "solar_losses_input",
    ),
    "battery_inputs": (
        "battery_profile_input",
        "battery_critical_load_input",
        "battery_backup_hours_input",
        "battery_dod_input",
        "battery_efficiency_input",
        "battery_reserve_input",
        "battery_model_id_input",
    ),
    "grid_inputs": (
        "grid_tariff_input",
        "grid_annual_consumption_input",
        "grid_pv_production_input",
        "grid_self_consumption_input",
        "grid_day_price_input",
        "grid_peak_price_input",
        "grid_night_price_input",
        "grid_day_ratio_input",
        "grid_peak_ratio_input",
        "grid_night_ratio_input",
        "grid_export_price_input",
        "grid_fixed_fee_input",
    ),
    "simulation_inputs": (
        "sim_profile_input",
        "sim_annual_consumption_input",
        "sim_month_input",
        "sim_annual_pv_input",
        "sim_battery_capacity_input",
        "sim_battery_power_input",
        "sim_efficiency_input",
        "sim_min_soc_input",
        "sim_max_soc_input",
        "sim_initial_soc_input",
        "sim_grid_available_input",
        "sim_grid_export_input",
    ),
    "economics_inputs": (
        "eco_pv_power_input",
        "eco_battery_capacity_input",
        "eco_annual_savings_input",
        "eco_pv_unit_cost_input",
        "eco_battery_unit_cost_input",
        "eco_ems_cost_input",
        "eco_contingency_input",
        "eco_om_input",
        "eco_inflation_input",
        "eco_discount_input",
        "eco_electricity_increase_input",
        "eco_analysis_year_input",
        "eco_pv_degradation_input",
        "eco_battery_replacement_year_input",
        "eco_battery_replacement_ratio_input",
    ),
    "scenario_inputs": (
        "scenario_annual_consumption",
        "scenario_specific_yield",
        "scenario_profile",
        "scenario_purchase_price",
        "scenario_export_price",
        "scenario_objective",
        "scenario_economic_pv",
        "scenario_economic_battery",
        "scenario_balanced_pv",
        "scenario_balanced_battery",
        "scenario_independence_pv",
        "scenario_independence_battery",
        "scenario_pv_unit_cost",
        "scenario_battery_unit_cost",
        "scenario_ems_cost",
        "scenario_contingency",
        "scenario_om",
        "scenario_inflation",
        "scenario_discount",
        "scenario_electricity_increase",
        "scenario_analysis_years",
        "scenario_pv_degradation",
        "scenario_battery_replacement_year",
        "scenario_battery_replacement_ratio",
    ),
}


# Proje sözlüğündeki kaynak veriler ve analizlerden doğan temel çıktılar.
# Proje dosyası açma, Genel Bilgiler, Harita ve Sistem Önerisi gibi sayfalar
# değerleri doğrudan project_data içinde değiştirdiği için bunlar ayrıca izlenir.
PROJECT_GROUPS = {
    "location_project": (
        "latitude",
        "longitude",
        "location_confirmed",
    ),
    "load_project": (
        "assistant_profile",
        "project_type",
        "daily_energy",
        "annual_energy",
        "peak_power",
        "contract_power",
        "power_factor",
        "critical_load_percent",
    ),
    "tariff_project": (
        "subscriber_type",
        "tariff_type",
        "selected_tariff_id",
        "day_price",
        "peak_price",
        "night_price",
        "grid_export_price",
        "grid_fixed_annual_fee",
    ),
    "pv_design_project": (
        "panel_tilt",
        "panel_azimuth",
        "selected_panel_id",
        "selected_inverter_id",
        "manual_panel_count",
        "manual_inverter_count",
        "pv_power_kwp",
        "pv_annual_production",
    ),
    "battery_design_project": (
        "selected_battery_id",
        "manual_battery_count",
        "critical_load",
        "backup_hours",
        "battery_capacity",
        "battery_usable_capacity",
        "battery_power_kw",
        "battery_efficiency",
        "battery_dod",
        "battery_soc_min",
        "battery_soc_max",
    ),
    "grid_output_project": (
        "pv_self_consumption_ratio",
        "annual_grid_consumption",
        "annual_exported_energy",
        "annual_cost_before_pv",
        "annual_cost_after_pv",
        "annual_energy_savings",
        "grid_dependency_percent",
    ),
    "economics_output_project": (
        "total_investment",
        "simple_payback_year",
        "discounted_payback_year",
        "economic_npv",
        "economic_irr_percent",
        "economic_roi_percent",
        "lifetime_net_profit",
    ),
}


# Her grup değiştiğinde geçersiz hâle gelen analiz sonuçları.
INVALIDATION_RULES = {
    "solar_inputs": (
        "solar_result",
        "grid_result",
        "simulation_result",
        "scenario_result",
        "economics_result",
        "validation_result",
    ),
    "battery_inputs": (
        "battery_result",
        "simulation_result",
        "scenario_result",
        "economics_result",
        "validation_result",
    ),
    "grid_inputs": (
        "grid_result",
        "scenario_result",
        "economics_result",
        "validation_result",
    ),
    "simulation_inputs": (
        "simulation_result",
        "validation_result",
    ),
    "economics_inputs": (
        "economics_result",
        "validation_result",
    ),
    "scenario_inputs": (
        "scenario_result",
        "validation_result",
    ),
    "location_project": (
        "solar_result",
        "grid_result",
        "simulation_result",
        "scenario_result",
        "economics_result",
        "validation_result",
    ),
    "load_project": (
        "battery_result",
        "grid_result",
        "simulation_result",
        "scenario_result",
        "economics_result",
        "validation_result",
    ),
    "tariff_project": (
        "grid_result",
        "scenario_result",
        "economics_result",
        "validation_result",
    ),
    "pv_design_project": (
        "solar_result",
        "grid_result",
        "simulation_result",
        "scenario_result",
        "economics_result",
        "validation_result",
    ),
    "battery_design_project": (
        "battery_result",
        "simulation_result",
        "scenario_result",
        "economics_result",
        "validation_result",
    ),
    "grid_output_project": (
        "grid_result",
        "scenario_result",
        "economics_result",
        "validation_result",
    ),
    "economics_output_project": (
        "economics_result",
        "validation_result",
    ),
}


# Üst modül verisi değiştiğinde bir sonraki açılışta formun proje verilerini
# yeniden okuması için ilgili başlatma bayrakları temizlenir.
FORM_RESET_RULES = {
    "location_project": (
        "grid_form_initialized",
        "simulation_form_initialized",
        "economic_form_initialized",
        "scenario_form_initialized",
    ),
    "load_project": (
        "battery_form_initialized",
        "grid_form_initialized",
        "simulation_form_initialized",
        "economic_form_initialized",
        "scenario_form_initialized",
    ),
    "tariff_project": (
        "grid_form_initialized",
        "economic_form_initialized",
        "scenario_form_initialized",
    ),
    "pv_design_project": (
        "grid_form_initialized",
        "simulation_form_initialized",
        "economic_form_initialized",
        "scenario_form_initialized",
    ),
    "battery_design_project": (
        "simulation_form_initialized",
        "economic_form_initialized",
        "scenario_form_initialized",
    ),
    "grid_output_project": (
        "economic_form_initialized",
        "scenario_form_initialized",
    ),
}


GROUP_LABELS = {
    "solar_inputs": "PV hesap girdileri",
    "battery_inputs": "batarya hesap girdileri",
    "grid_inputs": "şebeke ve tarife girdileri",
    "simulation_inputs": "simülasyon girdileri",
    "economics_inputs": "ekonomik analiz girdileri",
    "scenario_inputs": "senaryo girdileri",
    "location_project": "proje konumu",
    "load_project": "tüketim ve yük bilgileri",
    "tariff_project": "proje tarife bilgileri",
    "pv_design_project": "PV tasarım bilgileri",
    "battery_design_project": "batarya tasarım bilgileri",
    "grid_output_project": "şebeke analiz verileri",
    "economics_output_project": "ekonomik sonuç verileri",
}


def _normalize(value: Any) -> Any:
    """Karşılaştırma ve hash için kararlı, JSON uyumlu değer üretir."""

    if value is None or isinstance(value, (str, bool, int)):
        return value

    if isinstance(value, float):
        if not math.isfinite(value):
            return str(value)

        return round(value, 10)

    if isinstance(value, dict):
        return {
            str(key): _normalize(item)
            for key, item in sorted(
                value.items(),
                key=lambda pair: str(pair[0]),
            )
        }

    if isinstance(value, (list, tuple, set)):
        return [_normalize(item) for item in value]

    try:
        return _normalize(value.item())
    except (AttributeError, TypeError, ValueError):
        return repr(value)


def _fingerprint(value: Any) -> str:
    normalized = _normalize(value)
    payload = json.dumps(
        normalized,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )

    return hashlib.sha256(
        payload.encode("utf-8")
    ).hexdigest()


def _snapshot_widget_groups() -> dict[str, str]:
    snapshot = {}

    for group_name, keys in WIDGET_GROUPS.items():
        values = {
            key: (
                st.session_state[key]
                if key in st.session_state
                else _MISSING
            )
            for key in keys
        }

        snapshot[group_name] = _fingerprint(values)

    return snapshot


def _snapshot_project_groups(project: dict[str, Any]) -> dict[str, str]:
    snapshot = {}

    for group_name, fields in PROJECT_GROUPS.items():
        values = {
            field: project.get(field, _MISSING)
            for field in fields
        }

        snapshot[group_name] = _fingerprint(values)

    return snapshot


def _snapshot_all_inputs(project: dict[str, Any]) -> dict[str, str]:
    return {
        **_snapshot_widget_groups(),
        **_snapshot_project_groups(project),
    }


def _snapshot_results() -> dict[str, str]:
    return {
        key: _fingerprint(
            st.session_state.get(key, _MISSING)
        )
        for key in RESULT_KEYS
    }


def _changed_groups(
    previous: dict[str, str],
    current: dict[str, str],
) -> list[str]:
    return [
        group_name
        for group_name, current_hash in current.items()
        if previous.get(group_name) != current_hash
    ]


def _queue_notice(message: str) -> None:
    notices = st.session_state.setdefault(
        _PENDING_NOTICES_KEY,
        [],
    )

    if message not in notices:
        notices.append(message)


def _reset_forms(group_names: list[str]) -> None:
    flags = {
        flag
        for group_name in group_names
        for flag in FORM_RESET_RULES.get(group_name, ())
    }

    for flag in flags:
        st.session_state.pop(flag, None)


def _invalidate_results(
    group_names: list[str],
    protected_results: set[str] | None = None,
) -> list[str]:
    protected_results = protected_results or set()

    result_keys = {
        result_key
        for group_name in group_names
        for result_key in INVALIDATION_RULES.get(group_name, ())
    }

    removed = []

    for result_key in sorted(result_keys):
        if result_key in protected_results:
            continue

        if result_key in st.session_state:
            st.session_state.pop(result_key, None)
            removed.append(result_key)

    if removed:
        changed_labels = [
            GROUP_LABELS.get(group_name, group_name)
            for group_name in group_names
        ]

        result_labels = [
            RESULT_LABELS.get(result_key, result_key)
            for result_key in removed
        ]

        message = (
            f"{', '.join(changed_labels)} değişti. "
            f"Eski {', '.join(result_labels)} temizlendi; "
            "ilgili analizleri yeniden çalıştır."
        )

        _queue_notice(message)

    _reset_forms(group_names)

    return removed


def begin_result_freshness_check() -> None:
    """Sayfa çizilmeden önce değişmiş widget girdilerini işler."""

    project = get_project()
    current_snapshot = _snapshot_all_inputs(project)
    previous_snapshot = st.session_state.get(_BASELINE_KEY)

    # İlk çalıştırmada sadece referans alınır; mevcut kayıtlı sonuçlar silinmez.
    if not isinstance(previous_snapshot, dict):
        st.session_state[_BASELINE_KEY] = current_snapshot
        previous_snapshot = current_snapshot

    changed = _changed_groups(
        previous_snapshot,
        current_snapshot,
    )

    if changed:
        _invalidate_results(changed)

    st.session_state[_RUN_START_PROJECT_KEY] = (
        _snapshot_project_groups(project)
    )

    st.session_state[_RUN_START_RESULTS_KEY] = (
        _snapshot_results()
    )

    # Widget değişiklikleri bu aşamada işlendiği için geçici referans güncellenir.
    # Proje sözlüğünde sayfa çalışırken oluşacak değişiklikler finish fonksiyonunda
    # ayrıca ele alınacaktır.
    st.session_state[_BASELINE_KEY] = current_snapshot


def finish_result_freshness_check() -> None:
    """Sayfa içindeki doğrudan project_data değişikliklerini işler."""

    project = get_project()

    project_before = st.session_state.get(
        _RUN_START_PROJECT_KEY,
        {},
    )

    project_after = _snapshot_project_groups(project)
    changed_project_groups = _changed_groups(
        project_before,
        project_after,
    )

    results_before = st.session_state.get(
        _RUN_START_RESULTS_KEY,
        {},
    )

    results_after = _snapshot_results()

    fresh_results = {
        result_key
        for result_key in RESULT_KEYS
        if results_before.get(result_key) != results_after.get(result_key)
        and result_key in st.session_state
    }

    if changed_project_groups:
        _invalidate_results(
            changed_project_groups,
            protected_results=fresh_results,
        )

    # Bir sonraki kullanıcı etkileşimi için çalışmanın son durumunu referans al.
    st.session_state[_BASELINE_KEY] = _snapshot_all_inputs(project)

    st.session_state.pop(_RUN_START_PROJECT_KEY, None)
    st.session_state.pop(_RUN_START_RESULTS_KEY, None)


def show_result_freshness_notices() -> None:
    notices = st.session_state.pop(
        _PENDING_NOTICES_KEY,
        [],
    )

    if not notices:
        return

    # Aynı yeniden çalıştırmada birden fazla bağımlılık değişebilir. Kullanıcıyı
    # uzun mesajlarla boğmamak için en fazla üç benzersiz bildirim gösterilir.
    unique_notices = []

    for notice in notices:
        if notice not in unique_notices:
            unique_notices.append(notice)

    for notice in unique_notices[:3]:
        st.warning(
            f"🔄 {notice}",
            icon=None,
        )
