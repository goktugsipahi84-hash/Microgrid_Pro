import streamlit as st

from core.project_state import get_project
from services.grid_analysis import (
    load_tariffs,
    get_tariff_id,
    get_tariff_key,
    get_tariff_name,
    get_tariff_subscriber_type,
    get_tariff_type,
    get_day_price,
    get_peak_price,
    get_night_price,
    tariff_label,
    suggest_grid_inputs,
    calculate_grid_analysis
)


def safe_float(value, default=0.0):
    try:
        if value is None:
            return default

        return float(value)

    except (TypeError, ValueError):
        return default


def get_available_pv_production(project):
    project_value = safe_float(
        project.get("pv_annual_production"),
        0
    )

    if project_value > 0:
        return project_value

    solar_result = st.session_state.get(
        "solar_result",
        {}
    )

    return safe_float(
        solar_result.get("annual_energy_kwh"),
        0
    )


def initialize_grid_form(project, tariffs):
    if st.session_state.get("grid_form_initialized"):
        return

    suggestion = suggest_grid_inputs(
        project,
        tariffs
    )

    st.session_state["grid_tariff_input"] = suggestion[
        "tariff_key"
    ]

    st.session_state["grid_annual_consumption_input"] = float(
        suggestion["annual_consumption_kwh"]
    )

    st.session_state["grid_pv_production_input"] = float(
        get_available_pv_production(project)
    )

    st.session_state["grid_self_consumption_input"] = int(
        suggestion["self_consumption_ratio"]
    )

    st.session_state["grid_day_price_input"] = float(
        suggestion["day_price"]
    )

    st.session_state["grid_peak_price_input"] = float(
        suggestion["peak_price"]
    )

    st.session_state["grid_night_price_input"] = float(
        suggestion["night_price"]
    )

    st.session_state["grid_day_ratio_input"] = int(
        suggestion["day_usage_ratio"]
    )

    st.session_state["grid_peak_ratio_input"] = int(
        suggestion["peak_usage_ratio"]
    )

    st.session_state["grid_night_ratio_input"] = int(
        suggestion["night_usage_ratio"]
    )

    st.session_state["grid_export_price_input"] = float(
        suggestion["export_price"]
    )

    st.session_state["grid_fixed_fee_input"] = float(
        suggestion["fixed_annual_fee"]
    )

    st.session_state["grid_assistant_note"] = (
        f"{suggestion['profile_name']} profili otomatik seçildi. "
        f"{suggestion['note']}"
    )

    st.session_state["grid_form_initialized"] = True


def apply_tariff_to_form(tariff):
    st.session_state["grid_day_price_input"] = float(
        get_day_price(tariff)
    )

    st.session_state["grid_peak_price_input"] = float(
        get_peak_price(tariff)
    )

    st.session_state["grid_night_price_input"] = float(
        get_night_price(tariff)
    )


def apply_grid_assistant(project, tariffs):
    suggestion = suggest_grid_inputs(
        project,
        tariffs
    )

    st.session_state["grid_tariff_input"] = suggestion[
        "tariff_key"
    ]

    st.session_state["grid_annual_consumption_input"] = float(
        suggestion["annual_consumption_kwh"]
    )

    st.session_state["grid_pv_production_input"] = float(
        get_available_pv_production(project)
    )

    st.session_state["grid_self_consumption_input"] = int(
        suggestion["self_consumption_ratio"]
    )

    st.session_state["grid_day_price_input"] = float(
        suggestion["day_price"]
    )

    st.session_state["grid_peak_price_input"] = float(
        suggestion["peak_price"]
    )

    st.session_state["grid_night_price_input"] = float(
        suggestion["night_price"]
    )

    st.session_state["grid_day_ratio_input"] = int(
        suggestion["day_usage_ratio"]
    )

    st.session_state["grid_peak_ratio_input"] = int(
        suggestion["peak_usage_ratio"]
    )

    st.session_state["grid_night_ratio_input"] = int(
        suggestion["night_usage_ratio"]
    )

    st.session_state["grid_assistant_note"] = (
        "Proje bilgileri yeniden okundu. "
        + suggestion["note"]
    )


def show_grid():
    project = get_project()
    tariffs = load_tariffs()

    st.title("⚡ Şebeke ve Tarife Analizi")

    st.write(
        "Elektrik tüketimini, PV üretimini ve tarife bilgilerini "
        "kullanarak şebekeden çekilecek enerjiyi ve tahmini faturayı hesapla."
    )

    if not tariffs:
        st.error(
            "`database/tariffs.json` dosyasında kullanılabilir "
            "tarife bulunamadı."
        )
        return

    initialize_grid_form(
        project,
        tariffs
    )

    st.divider()

    st.subheader("🧠 Akıllı Şebeke Asistanı")

    col1, col2 = st.columns([1, 2])

    with col1:
        if st.button(
            "Proje Bilgilerinden Otomatik Doldur",
            type="primary",
            width="stretch"
        ):
            apply_grid_assistant(
                project,
                tariffs
            )

            st.rerun()

    with col2:
        st.info(
            "Sistem proje türünü, yıllık tüketimi ve PVGIS "
            "üretim sonucunu kullanarak alanları otomatik doldurur."
        )

    assistant_note = st.session_state.get(
        "grid_assistant_note"
    )

    if assistant_note:
        st.success(
            f"🤖 {assistant_note}"
        )

    st.caption(
        "Otomatik doldurulan bütün değerler aşağıdan değiştirilebilir."
    )

    st.divider()

    st.subheader("📑 Tarife Seçimi")

    tariff_by_key = {
        get_tariff_key(tariff): tariff
        for tariff in tariffs
    }

    tariff_keys = list(
        tariff_by_key.keys()
    )

    current_tariff_key = st.session_state.get(
        "grid_tariff_input"
    )

    if current_tariff_key not in tariff_keys:
        suggestion = suggest_grid_inputs(
            project,
            tariffs
        )

        suggested_tariff_key = suggestion.get(
            "tariff_key"
        )

        if suggested_tariff_key in tariff_keys:
            st.session_state["grid_tariff_input"] = (
                suggested_tariff_key
            )

        else:
            st.session_state["grid_tariff_input"] = (
                tariff_keys[0]
            )

    selected_tariff_key = st.selectbox(
        "Elektrik tarifesi",
        options=tariff_keys,
        key="grid_tariff_input",
        format_func=lambda tariff_key: tariff_label(
            tariff_by_key[tariff_key]
        )
    )

    selected_tariff = tariff_by_key[
        selected_tariff_key
    ]

    selected_tariff_name = get_tariff_name(
        selected_tariff
    )

    if st.button("Seçilen Tarife Fiyatlarını Uygula"):
        apply_tariff_to_form(
            selected_tariff
        )

        st.success(
            "Tarife fiyatları alanlara uygulandı."
        )

    st.divider()

    st.subheader("🔌 Enerji Bilgileri")

    col1, col2 = st.columns(2)

    with col1:
        annual_consumption = st.number_input(
            "Yıllık Elektrik Tüketimi (kWh)",
            min_value=0.0,
            step=1000.0,
            key="grid_annual_consumption_input"
        )

    with col2:
        annual_pv_production = st.number_input(
            "Yıllık PV Üretimi (kWh)",
            min_value=0.0,
            step=1000.0,
            key="grid_pv_production_input",
            help=(
                "PV Sistemi sayfasındaki PVGIS sonucu "
                "otomatik olarak buraya aktarılır."
            )
        )

    self_consumption_ratio = st.slider(
        "PV Öz Tüketim Oranı (%)",
        min_value=0,
        max_value=100,
        key="grid_self_consumption_input",
        help=(
            "PV üretiminin ne kadarının tesiste doğrudan "
            "tüketildiğini belirtir."
        )
    )

    st.divider()

    st.subheader("💵 Elektrik Birim Fiyatları")

    col1, col2, col3 = st.columns(3)

    with col1:
        day_price = st.number_input(
            "Gündüz / Tek Zamanlı Fiyat (TL/kWh)",
            min_value=0.0,
            step=0.10,
            format="%.2f",
            key="grid_day_price_input"
        )

    with col2:
        peak_price = st.number_input(
            "Puant Fiyatı (TL/kWh)",
            min_value=0.0,
            step=0.10,
            format="%.2f",
            key="grid_peak_price_input"
        )

    with col3:
        night_price = st.number_input(
            "Gece Fiyatı (TL/kWh)",
            min_value=0.0,
            step=0.10,
            format="%.2f",
            key="grid_night_price_input"
        )

    st.divider()

    st.subheader("🕒 Tüketim Zaman Dağılımı")

    col1, col2, col3 = st.columns(3)

    with col1:
        day_ratio = st.number_input(
            "Gündüz Tüketimi (%)",
            min_value=0,
            max_value=100,
            step=5,
            key="grid_day_ratio_input"
        )

    with col2:
        peak_ratio = st.number_input(
            "Puant Tüketimi (%)",
            min_value=0,
            max_value=100,
            step=5,
            key="grid_peak_ratio_input"
        )

    with col3:
        night_ratio = st.number_input(
            "Gece Tüketimi (%)",
            min_value=0,
            max_value=100,
            step=5,
            key="grid_night_ratio_input"
        )

    total_ratio = (
        day_ratio
        + peak_ratio
        + night_ratio
    )

    if total_ratio == 100:
        st.success(
            "Tüketim dağılımının toplamı %100."
        )

    else:
        st.warning(
            f"Tüketim dağılımının toplamı %{total_ratio}. "
            "Hesaplama sırasında oranlar otomatik normalize edilecek."
        )

    st.divider()

    st.subheader("💰 Satış ve Sabit Ücret")

    col1, col2 = st.columns(2)

    with col1:
        export_price = st.number_input(
            "Şebekeye Enerji Satış Fiyatı (TL/kWh)",
            min_value=0.0,
            step=0.10,
            format="%.2f",
            key="grid_export_price_input",
            help=(
                "Enerji satışı yoksa 0 bırakabilirsin."
            )
        )

    with col2:
        fixed_annual_fee = st.number_input(
            "Yıllık Sabit Şebeke Gideri (TL)",
            min_value=0.0,
            step=100.0,
            format="%.2f",
            key="grid_fixed_fee_input"
        )

    result, error = calculate_grid_analysis(
        annual_consumption_kwh=annual_consumption,
        annual_pv_production_kwh=annual_pv_production,
        self_consumption_ratio_percent=self_consumption_ratio,
        day_price=day_price,
        peak_price=peak_price,
        night_price=night_price,
        day_usage_ratio=day_ratio,
        peak_usage_ratio=peak_ratio,
        night_usage_ratio=night_ratio,
        export_price=export_price,
        fixed_annual_fee=fixed_annual_fee
    )

    st.divider()

    st.subheader("📊 Şebeke Analizi Sonuçları")

    if error:
        st.error(error)
        return

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Ortalama Enerji Fiyatı",
            f"{result['weighted_energy_price']:.2f} TL/kWh"
        )

    with col2:
        st.metric(
            "Şebekeden Alınan Enerji",
            f"{result['grid_consumption_kwh']:,.0f} kWh"
        )

    with col3:
        st.metric(
            "Yıllık Tasarruf",
            f"{result['annual_savings']:,.0f} TL"
        )

    with col4:
        st.metric(
            "Şebeke Bağımlılığı",
            f"%{result['grid_dependency_percent']:.1f}"
        )

    col1, col2 = st.columns(2)

    with col1:
        st.info(
            f"""
### PV Sistemi Olmadan

Yıllık elektrik maliyeti:

**{result["annual_cost_before_pv"]:,.2f} TL**

Aylık ortalama:

**{result["monthly_cost_before_pv"]:,.2f} TL**
"""
        )

    with col2:
        st.success(
            f"""
### PV Sistemiyle

Yıllık net elektrik maliyeti:

**{result["annual_net_cost_after_pv"]:,.2f} TL**

Aylık ortalama:

**{result["monthly_cost_after_pv"]:,.2f} TL**
"""
        )

    st.write("### ⚖️ Enerji Dengesi")

    energy_col1, energy_col2, energy_col3 = st.columns(3)

    with energy_col1:
        st.metric(
            "Tesiste Kullanılan PV",
            f"{result['self_consumed_pv_kwh']:,.0f} kWh"
        )

    with energy_col2:
        st.metric(
            "Şebekeye Verilen Enerji",
            f"{result['exported_energy_kwh']:,.0f} kWh"
        )

    with energy_col3:
        st.metric(
            "Tüketim Karşılama",
            f"%{result['consumption_coverage_percent']:.1f}"
        )

    if result["grid_dependency_percent"] <= 20:
        st.success(
            "PV sistemi şebeke bağımlılığını oldukça düşük seviyeye indiriyor."
        )

    elif result["grid_dependency_percent"] <= 60:
        st.info(
            "PV sistemi şebekeden alınan enerjiyi önemli ölçüde azaltıyor."
        )

    else:
        st.warning(
            "Şebeke bağımlılığı hâlâ yüksek. PV gücü, öz tüketim "
            "veya batarya kapasitesi yeniden değerlendirilebilir."
        )

    st.divider()

    st.subheader("💾 Projeye Kaydet")

    if st.button(
        "Şebeke Analizini Projeye Kaydet",
        type="primary"
    ):
        selected_tariff_type = get_tariff_type(
            selected_tariff
        )

        selected_subscriber_type = (
            get_tariff_subscriber_type(
                selected_tariff
            )
        )

        project["tariff_type"] = (
            selected_tariff_type
        )

        project["selected_tariff_id"] = (
            get_tariff_id(
                selected_tariff
            )
        )

        project["grid_tariff_name"] = (
            selected_tariff_name
        )

        project["grid_tariff_subscriber_type"] = (
            selected_subscriber_type
        )

        project["annual_energy"] = annual_consumption
        project["pv_annual_production"] = (
            annual_pv_production
        )

        project["day_price"] = day_price
        project["peak_price"] = peak_price
        project["night_price"] = night_price

        project["grid_day_usage_ratio"] = day_ratio
        project["grid_peak_usage_ratio"] = peak_ratio
        project["grid_night_usage_ratio"] = night_ratio

        project["pv_self_consumption_ratio"] = (
            self_consumption_ratio
        )

        project["grid_export_price"] = export_price
        project["grid_fixed_annual_fee"] = (
            fixed_annual_fee
        )

        project["annual_grid_consumption"] = result[
            "grid_consumption_kwh"
        ]

        project["annual_exported_energy"] = result[
            "exported_energy_kwh"
        ]

        project["annual_cost_before_pv"] = result[
            "annual_cost_before_pv"
        ]

        project["annual_cost_after_pv"] = result[
            "annual_net_cost_after_pv"
        ]

        project["annual_energy_savings"] = result[
            "annual_savings"
        ]

        project["grid_dependency_percent"] = result[
            "grid_dependency_percent"
        ]

        saved_result = dict(
            result
        )

        saved_result.update(
            {
                "tariff_id": get_tariff_id(
                    selected_tariff
                ),
                "tariff_name": selected_tariff_name,
                "subscriber_type": (
                    selected_subscriber_type
                ),
                "tariff_type": (
                    selected_tariff_type
                )
            }
        )

        st.session_state["grid_result"] = (
            saved_result
        )

        st.success(
            "Şebeke ve tarife analizi proje verilerine kaydedildi."
        )

    st.caption(
        "Not: Tarifeler ve enerji satış koşulları değişebilir. "
        "Gerçek proje öncesinde güncel dağıtım şirketi verileriyle kontrol edilmelidir."
    )