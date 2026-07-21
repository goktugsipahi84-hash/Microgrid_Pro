import streamlit as st

from core.project_state import get_project
from services.recommender import generate_recommendation


def format_panel(panel):

    return f'{panel["brand"]} - {panel["model"]} ({panel["power_wp"]} Wp)'


def format_inverter(inverter):

    return f'{inverter["brand"]} - {inverter["model"]} ({inverter["power_kw"]} kW)'


def format_battery(battery):

    return f'{battery["brand"]} - {battery["model"]} ({battery["usable_capacity_kwh"]} kWh)'


def show_design():

    project = get_project()

    st.title("🤖 Akıllı Sistem Önerisi")

    st.write("Sistem önce otomatik öneri oluşturur. İstersen panel, inverter ve batarya seçimini değiştirebilirsin.")

    st.divider()

    if project["annual_energy"] <= 0 or project["daily_energy"] <= 0:

        st.warning("Öneri oluşturmak için önce Genel Bilgiler sayfasında günlük ve yıllık enerji tüketimini gir.")

        return

    recommendation = generate_recommendation(project)

    st.subheader("🎯 Otomatik Önerilen Sistem")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "☀️ PV Gücü",
        f'{recommendation["actual_pv_kwp"]:.1f} kWp'
    )

    col2.metric(
        "🔲 Panel Sayısı",
        f'{recommendation["panel_count"]} adet'
    )

    col3.metric(
        "⚡ İnverter",
        f'{recommendation["inverter_count"]} adet'
    )

    col4.metric(
        "🔋 Batarya",
        f'{recommendation["total_battery_capacity"]:.1f} kWh'
    )

    st.divider()

    st.subheader("🛠️ Tasarımı Düzenle")

    panels = recommendation["panels"]

    inverters = recommendation["inverters"]

    batteries = recommendation["batteries"]

    panel_options = {format_panel(panel): panel["id"] for panel in panels}

    inverter_options = {format_inverter(inverter): inverter["id"] for inverter in inverters}

    battery_options = {format_battery(battery): battery["id"] for battery in batteries}

    col1, col2 = st.columns(2)

    with col1:

        current_panel_label = None

        for label, panel_id in panel_options.items():

            if panel_id == recommendation["panel"]["id"]:

                current_panel_label = label

        selected_panel_label = st.selectbox(
            "Panel Seç",
            list(panel_options.keys()),
            index=list(panel_options.keys()).index(current_panel_label)
        )

        project["selected_panel_id"] = panel_options[selected_panel_label]

        project["manual_panel_count"] = st.number_input(
            "Panel Adedi Manuel Gir",
            min_value=0,
            value=int(project["manual_panel_count"]),
            help="0 bırakırsan sistem otomatik hesaplar."
        )

    with col2:

        current_inverter_label = None

        for label, inverter_id in inverter_options.items():

            if recommendation["inverter"] and inverter_id == recommendation["inverter"]["id"]:

                current_inverter_label = label

        selected_inverter_label = st.selectbox(
            "İnverter Seç",
            list(inverter_options.keys()),
            index=list(inverter_options.keys()).index(current_inverter_label)
        )

        project["selected_inverter_id"] = inverter_options[selected_inverter_label]

        project["manual_inverter_count"] = st.number_input(
            "İnverter Adedi Manuel Gir",
            min_value=0,
            value=int(project["manual_inverter_count"]),
            help="0 bırakırsan sistem otomatik hesaplar."
        )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        current_battery_label = None

        for label, battery_id in battery_options.items():

            if recommendation["battery"] and battery_id == recommendation["battery"]["id"]:

                current_battery_label = label

        selected_battery_label = st.selectbox(
            "Batarya Seç",
            list(battery_options.keys()),
            index=list(battery_options.keys()).index(current_battery_label)
        )

        project["selected_battery_id"] = battery_options[selected_battery_label]

    with col2:

        project["manual_battery_count"] = st.number_input(
            "Batarya Adedi Manuel Gir",
            min_value=0,
            value=int(project["manual_battery_count"]),
            help="0 bırakırsan sistem otomatik hesaplar."
        )

    updated_recommendation = generate_recommendation(project)

    st.divider()

    st.subheader("📌 Güncel Tasarım Özeti")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "PV Gücü",
        f'{updated_recommendation["actual_pv_kwp"]:.1f} kWp'
    )

    c2.metric(
        "Panel",
        f'{updated_recommendation["panel_count"]} adet'
    )

    c3.metric(
        "İnverter",
        f'{updated_recommendation["inverter_count"]} adet'
    )

    c4.metric(
        "Batarya",
        f'{updated_recommendation["total_battery_capacity"]:.1f} kWh'
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("☀️ Panel")

        panel = updated_recommendation["panel"]

        st.info(f"""
**Marka:** {panel["brand"]}

**Model:** {panel["model"]}

**Güç:** {panel["power_wp"]} Wp

**Verim:** %{panel["efficiency"]}

**Teknoloji:** {panel["technology"]}

**Gerekli Alan:** {updated_recommendation["required_area_m2"]:.1f} m²
""")

    with col2:

        st.subheader("⚡ İnverter")

        inverter = updated_recommendation["inverter"]

        st.info(f"""
**Marka:** {inverter["brand"]}

**Model:** {inverter["model"]}

**Güç:** {inverter["power_kw"]} kW

**Verim:** %{inverter["efficiency"]}

**MPPT:** {inverter["mppt"]}

**Adet:** {updated_recommendation["inverter_count"]}
""")

    st.divider()

    st.subheader("🔋 Batarya")

    battery = updated_recommendation["battery"]

    st.info(f"""
**Marka:** {battery["brand"]}

**Model:** {battery["model"]}

**Kimya:** {battery["chemistry"]}

**Tek Kapasite:** {battery["usable_capacity_kwh"]} kWh

**Toplam Kapasite:** {updated_recommendation["total_battery_capacity"]:.1f} kWh

**Verim:** %{battery["efficiency"]}

**Adet:** {updated_recommendation["battery_count"]}
""")

    st.divider()

    st.subheader("📈 Üretim Tahmini")

    st.success(
        f'Tahmini yıllık üretim: {updated_recommendation["estimated_annual_production"]:,.0f} kWh/yıl'
    )

    if project["annual_energy"] > 0:

        coverage = (
            updated_recommendation["estimated_annual_production"] /
            project["annual_energy"]
        ) * 100

        st.metric(
            "Tahmini Karşılama Oranı",
            f"%{coverage:.1f}"
        )