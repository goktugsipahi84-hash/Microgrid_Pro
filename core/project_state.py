import streamlit as st


DEFAULT_PROJECT_DATA = {

    # -----------------------------
    # AKILLI ASİSTAN
    # -----------------------------
    "assistant_profile": "",
    "assistant_note": "",

    # -----------------------------
    # PROJE BİLGİLERİ
    # -----------------------------
    "project_name": "",
    "company": "",
    "customer": "",
    "project_type": "",
    "description": "",

    # -----------------------------
    # KONUM
    # -----------------------------
    "country": "Türkiye",
    "city": "",
    "district": "",
    "neighborhood": "",
    "postal_code": "",
    "address": "",
    "latitude": None,
    "longitude": None,
    "elevation": 0,
    "location_confirmed": False,

    # -----------------------------
    # ELEKTRİK
    # -----------------------------
    "voltage": "",
    "frequency": "50 Hz",
    "phase": "",
    "contract_power": 0,

    # -----------------------------
    # TÜKETİM
    # -----------------------------
    "daily_energy": 0,
    "annual_energy": 0,
    "peak_power": 0,
    "power_factor": 0.95,

    # Genel Bilgiler sayfasındaki oran (%).
    "critical_load_percent": 0,

    # Batarya sayfasında kesinleştirilen kritik yük (kW).
    "critical_load": 0,

    # -----------------------------
    # ŞEBEKE
    # -----------------------------
    "distribution_company": "",
    "subscriber_type": "",
    "tariff_type": "",
    "day_price": 0,
    "peak_price": 0,
    "night_price": 0,

    # -----------------------------
    # PV SİSTEMİ
    # -----------------------------
    "installation_type": "",
    "roof_area": 0,
    "usable_area": 0,
    "panel_tilt": 30,
    "panel_azimuth": 180,

    # -----------------------------
    # BATARYA
    # -----------------------------
    "battery_brand": "",
    "battery_model": "",
    "battery_chemistry": "",
    "battery_capacity": 0,
    "battery_efficiency": 95,
    "battery_dod": 80,
    "battery_soc_min": 20,
    "battery_soc_max": 100,

    # -----------------------------
    # EKONOMİ
    # -----------------------------
    "inflation": 30,
    "discount_rate": 20,
    "electricity_increase": 25,
    "analysis_year": 25,

    # -----------------------------
    # TASARIM SEÇİMLERİ
    # -----------------------------
    "selected_panel_id": None,
    "selected_inverter_id": None,
    "selected_battery_id": None,
    "manual_panel_count": 0,
    "manual_inverter_count": 0,
    "manual_battery_count": 0,
}


def safe_float(value, default=0.0):
    try:
        if value is None or value == "":
            return default

        return float(value)

    except (TypeError, ValueError):
        return default


def migrate_critical_load_fields(project):
    """
    Eski proje dosyalarında `critical_load` alanı bazen yüzde,
    bazen kW olarak kullanılıyordu.

    Yeni yapıda:
    - critical_load_percent: oran (%)
    - critical_load: kesin yük (kW)
    """

    if "critical_load_percent" in project:
        return

    old_critical_load = safe_float(
        project.get("critical_load"),
        0
    )

    has_saved_battery_design = any(
        safe_float(project.get(key), 0) > 0
        for key in [
            "battery_power_kw",
            "battery_usable_capacity",
            "backup_hours",
            "estimated_backup_hours"
        ]
    )

    if (
        0 < old_critical_load <= 100
        and not has_saved_battery_design
    ):
        project["critical_load_percent"] = old_critical_load
        project["critical_load"] = 0.0

    else:
        project["critical_load_percent"] = 0.0


def initialize_project():
    if "project_data" not in st.session_state:
        st.session_state.project_data = DEFAULT_PROJECT_DATA.copy()

    else:
        migrate_critical_load_fields(
            st.session_state.project_data
        )

        for key, value in DEFAULT_PROJECT_DATA.items():
            if key not in st.session_state.project_data:
                st.session_state.project_data[key] = value


def get_project():
    initialize_project()

    return st.session_state.project_data


def update_project(key, value):
    initialize_project()

    st.session_state.project_data[key] = value