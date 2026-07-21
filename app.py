import streamlit as st

from core.project_state import initialize_project

from modules.sidebar import show_sidebar
from modules.dashboard import show_dashboard
from modules.general import show_general
from modules.maps import show_maps
from modules.solar import show_solar
from modules.battery import show_battery
from modules.grid import show_grid
from modules.design import show_design
from modules.simulation import show_simulation
from modules.scenarios import show_scenarios
from modules.economics import show_economics
from modules.validation import show_validation
from modules.system_test import show_system_test
from modules.report import show_report
from modules.project_files import show_project_files
from modules.theme import load_theme
from services.result_freshness import (
    begin_result_freshness_check,
    finish_result_freshness_check,
    show_result_freshness_notices,
)


def main():
    st.set_page_config(
        page_title="Microgrid Pro",
        page_icon="⚡",
        layout="wide",
    )

    load_theme()

    initialize_project()
    begin_result_freshness_check()

    selected_page = show_sidebar()
    show_result_freshness_notices()

    try:
        if selected_page == "Dashboard":
            show_dashboard()

        elif selected_page == "Genel Bilgiler":
            show_general()

        elif selected_page == "Harita":
            show_maps()

        elif selected_page == "PV Sistemi":
            show_solar()

        elif selected_page == "Batarya":
            show_battery()

        elif selected_page == "Şebeke":
            show_grid()

        elif selected_page == "Sistem Önerisi":
            show_design()

        elif selected_page == "Simülasyon":
            show_simulation()

        elif selected_page == "Senaryo Karşılaştırma":
            show_scenarios()

        elif selected_page == "Ekonomik Analiz":
            show_economics()

        elif selected_page == "Proje Kontrolü":
            show_validation()

        elif selected_page == "Sistem Testi":
            show_system_test()

        elif selected_page == "Rapor":
            show_report()

        elif selected_page == "Proje Dosyaları":
            show_project_files()

        else:
            st.title(selected_page)
            st.info("Bu modül henüz geliştirme aşamasında.")

    finally:
        finish_result_freshness_check()


if __name__ == "__main__":
    main()
