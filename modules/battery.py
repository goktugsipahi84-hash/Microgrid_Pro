import streamlit as st

from core.project_state import get_project
from services.battery_sizing import (
    load_batteries,
    get_battery_id,
    get_battery_brand,
    get_battery_model,
    get_battery_chemistry,
    get_battery_capacity_kwh,
    get_battery_power_kw,
    battery_label,
    get_battery_profile_names,
    detect_battery_profile,
    suggest_battery_inputs,
    calculate_battery_requirement,
    recommend_battery_model
)


def safe_float(value, default=0.0):
    try:
        if value is None:
            return default

        return float(value)

    except (TypeError, ValueError):
        return default


def find_battery_by_id(batteries, battery_id):
    for battery in batteries:
        if get_battery_id(battery) == battery_id:
            return battery

    return batteries[0] if batteries else None


def initialize_battery_form(project, batteries):
    if st.session_state.get("battery_form_initialized"):
        return

    detected_profile = detect_battery_profile(project)

    suggestion = suggest_battery_inputs(
        project,
        detected_profile
    )

    recommended_battery = recommend_battery_model(
        batteries=batteries,
        critical_load_kw=suggestion["critical_load_kw"],
        backup_hours=suggestion["backup_hours"],
        dod_percent=suggestion["dod_percent"],
        efficiency_percent=suggestion["efficiency_percent"],
        reserve_percent=suggestion["reserve_percent"]
    )

    if recommended_battery is None and batteries:
        recommended_battery = batteries[0]

    st.session_state["battery_profile_input"] = detected_profile

    st.session_state["battery_critical_load_input"] = float(
        suggestion["critical_load_kw"]
    )

    st.session_state["battery_backup_hours_input"] = float(
        suggestion["backup_hours"]
    )

    st.session_state["battery_dod_input"] = int(
        suggestion["dod_percent"]
    )

    st.session_state["battery_efficiency_input"] = int(
        suggestion["efficiency_percent"]
    )

    st.session_state["battery_reserve_input"] = int(
        suggestion["reserve_percent"]
    )

    if recommended_battery:
        st.session_state["battery_model_id_input"] = (
            get_battery_id(recommended_battery)
        )

    st.session_state["battery_assistant_note"] = (
        "Sayfa ilk kez açıldığı için sistem otomatik öneri oluşturdu. "
        + suggestion["note"]
    )

    st.session_state["battery_form_initialized"] = True


def apply_battery_assistant(project, batteries, profile_name):
    suggestion = suggest_battery_inputs(
        project,
        profile_name
    )

    recommended_battery = recommend_battery_model(
        batteries=batteries,
        critical_load_kw=suggestion["critical_load_kw"],
        backup_hours=suggestion["backup_hours"],
        dod_percent=suggestion["dod_percent"],
        efficiency_percent=suggestion["efficiency_percent"],
        reserve_percent=suggestion["reserve_percent"]
    )

    st.session_state["battery_critical_load_input"] = float(
        suggestion["critical_load_kw"]
    )

    st.session_state["battery_backup_hours_input"] = float(
        suggestion["backup_hours"]
    )

    st.session_state["battery_dod_input"] = int(
        suggestion["dod_percent"]
    )

    st.session_state["battery_efficiency_input"] = int(
        suggestion["efficiency_percent"]
    )

    st.session_state["battery_reserve_input"] = int(
        suggestion["reserve_percent"]
    )

    if recommended_battery:
        st.session_state["battery_model_id_input"] = (
            get_battery_id(recommended_battery)
        )

    st.session_state["battery_assistant_note"] = (
        "Önerilen değerler uygulandı. "
        + suggestion["note"]
    )


def show_battery():
    project = get_project()
    batteries = load_batteries()

    st.title("🔋 Batarya Sistemi ve Yedekleme Analizi")

    st.write(
        "Sistem proje bilgilerine göre otomatik batarya önerisi oluşturur. "
        "Otomatik doldurulan bütün değerleri daha sonra değiştirebilirsin."
    )

    if not batteries:
        st.error(
            "`database/batteries.json` dosyasında kullanılabilir "
            "batarya modeli bulunamadı."
        )
        return

    initialize_battery_form(
        project,
        batteries
    )

    st.divider()

    st.subheader("🧠 Akıllı Batarya Asistanı")

    profile_names = get_battery_profile_names()

    selected_profile = st.selectbox(
        "Tesis / kullanım profili",
        options=profile_names,
        key="battery_profile_input",
        help=(
            "Sistem bu profile göre kritik yük, yedekleme süresi "
            "ve güvenlik payı önerir."
        )
    )

    col1, col2 = st.columns([1, 2])

    with col1:
        if st.button(
            "Önerilen Değerleri Uygula",
            type="primary",
            width="stretch"
        ):
            apply_battery_assistant(
                project,
                batteries,
                selected_profile
            )

            st.rerun()

    with col2:
        st.info(
            "Bu buton proje türünü, pik gücü, sözleşme gücünü ve "
            "günlük tüketimi inceleyerek alanları otomatik doldurur."
        )

    assistant_note = st.session_state.get(
        "battery_assistant_note"
    )

    if assistant_note:
        st.success(
            f"🤖 {assistant_note}"
        )

    st.caption(
        "Otomatik değerler sadece başlangıç önerisidir. "
        "Aşağıdaki bütün alanlar elle değiştirilebilir."
    )

    st.divider()

    st.subheader("⚡ Yedeklenecek Yük")

    col1, col2 = st.columns(2)

    with col1:
        critical_load_kw = st.number_input(
            "Kritik Yük (kW)",
            min_value=0.1,
            step=1.0,
            key="battery_critical_load_input",
            help=(
                "Elektrik kesildiğinde çalışmaya devam etmesi "
                "gereken yüklerin toplam gücü."
            )
        )

    with col2:
        backup_hours = st.number_input(
            "Hedeflenen Yedekleme Süresi (saat)",
            min_value=0.5,
            step=0.5,
            key="battery_backup_hours_input"
        )

    required_usable_energy = (
        critical_load_kw
        * backup_hours
    )

    st.info(
        f"Kritik yükün {backup_hours:.1f} saat çalışması için "
        f"en az **{required_usable_energy:.2f} kWh kullanılabilir enerji** gerekir."
    )

    st.divider()

    st.subheader("🧪 Batarya Çalışma Parametreleri")

    col1, col2, col3 = st.columns(3)

    with col1:
        dod_percent = st.number_input(
            "Deşarj Derinliği — DoD (%)",
            min_value=1,
            max_value=100,
            step=1,
            key="battery_dod_input",
            help=(
                "Bataryanın nominal kapasitesinin ne kadarının "
                "kullanılabileceğini belirtir."
            )
        )

    with col2:
        efficiency_percent = st.number_input(
            "Batarya Verimi (%)",
            min_value=1,
            max_value=100,
            step=1,
            key="battery_efficiency_input"
        )

    with col3:
        reserve_percent = st.number_input(
            "Güvenlik Payı (%)",
            min_value=0,
            max_value=100,
            step=5,
            key="battery_reserve_input",
            help=(
                "Yaşlanma, sıcaklık ve beklenmeyen tüketimler "
                "için ek kapasite payıdır."
            )
        )

    st.divider()

    st.subheader("🏭 Batarya Modeli Seçimi")

    battery_ids = [
        get_battery_id(battery)
        for battery in batteries
    ]

    battery_by_id = {
        get_battery_id(battery): battery
        for battery in batteries
    }

    current_battery_id = st.session_state.get(
        "battery_model_id_input"
    )

    if current_battery_id not in battery_ids:
        st.session_state["battery_model_id_input"] = (
            battery_ids[0]
        )

    selected_battery_id = st.selectbox(
        "Batarya modeli",
        options=battery_ids,
        key="battery_model_id_input",
        format_func=lambda battery_id: battery_label(
            battery_by_id[battery_id]
        )
    )

    selected_battery = find_battery_by_id(
        batteries,
        selected_battery_id
    )

    battery_brand = get_battery_brand(
        selected_battery
    )

    battery_model = get_battery_model(
        selected_battery
    )

    battery_chemistry = get_battery_chemistry(
        selected_battery
    )

    battery_capacity_kwh = get_battery_capacity_kwh(
        selected_battery
    )

    battery_power_kw = get_battery_power_kw(
        selected_battery
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Marka",
            battery_brand if battery_brand else "-"
        )

    with col2:
        st.metric(
            "Model",
            battery_model
        )

    with col3:
        st.metric(
            "Modül Kapasitesi",
            f"{battery_capacity_kwh:.2f} kWh"
        )

    with col4:
        st.metric(
            "Modül Gücü",
            (
                f"{battery_power_kw:.2f} kW"
                if battery_power_kw > 0
                else "Belirtilmemiş"
            )
        )

    st.caption(
        f"Batarya kimyası / teknolojisi: {battery_chemistry}"
    )

    result, error = calculate_battery_requirement(
        critical_load_kw=critical_load_kw,
        backup_hours=backup_hours,
        dod_percent=dod_percent,
        efficiency_percent=efficiency_percent,
        reserve_percent=reserve_percent,
        selected_battery=selected_battery
    )

    st.divider()

    st.subheader("📊 Batarya Boyutlandırma Sonucu")

    if error:
        st.error(error)
        return

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Gerekli Nominal Kapasite",
            f"{result['nominal_capacity_required_kwh']:.2f} kWh"
        )

    with col2:
        st.metric(
            "Önerilen Modül Adedi",
            f"{result['recommended_module_count']} adet"
        )

    with col3:
        st.metric(
            "Kurulu Kapasite",
            f"{result['installed_capacity_kwh']:.2f} kWh"
        )

    with col4:
        st.metric(
            "Tahmini Yedekleme",
            f"{result['estimated_backup_hours']:.2f} saat"
        )

    st.success(
        f"""
Seçilen batarya modeliyle önerilen sistem:

**{result["recommended_module_count"]} adet {battery_brand} {battery_model}**

Toplam nominal kapasite:

**{result["installed_capacity_kwh"]:.2f} kWh**

DoD ve verim sonrası kullanılabilir enerji:

**{result["installed_usable_energy_kwh"]:.2f} kWh**
"""
    )

    col1, col2 = st.columns(2)

    with col1:
        st.info(
            f"""
### Enerjiye göre hesap

Gerekli kullanılabilir enerji:

**{result["usable_energy_required_kwh"]:.2f} kWh**

Enerjiye göre gereken modül:

**{result["energy_module_count"]} adet**
"""
        )

    with col2:
        if battery_power_kw > 0:
            st.info(
                f"""
### Güce göre kontrol

Kritik yük:

**{result["critical_load_kw"]:.2f} kW**

Kurulu batarya gücü:

**{result["installed_power_kw"]:.2f} kW**

Güce göre gereken modül:

**{result["power_module_count"]} adet**
"""
            )

        else:
            st.warning(
                "Batarya veritabanında güç bilgisi olmadığı için "
                "güç yeterliliği kontrolü yapılamadı."
            )

    st.divider()

    st.subheader("💾 Projeye Kaydet")

    if st.button(
        "Batarya Tasarımını Projeye Kaydet",
        type="primary"
    ):
        project["battery_usage_profile"] = selected_profile
        project["critical_load"] = critical_load_kw
        project["backup_hours"] = backup_hours
        project["battery_dod"] = dod_percent
        project["battery_efficiency"] = efficiency_percent
        project["battery_reserve_percent"] = reserve_percent

        project["selected_battery_id"] = get_battery_id(
            selected_battery
        )

        project["battery_brand"] = battery_brand
        project["battery_model"] = battery_model
        project["battery_chemistry"] = battery_chemistry

        project["manual_battery_count"] = result[
            "recommended_module_count"
        ]

        project["battery_capacity"] = result[
            "installed_capacity_kwh"
        ]

        project["battery_usable_capacity"] = result[
            "installed_usable_energy_kwh"
        ]

        project["battery_power_kw"] = result[
            "installed_power_kw"
        ]

        project["estimated_backup_hours"] = result[
            "estimated_backup_hours"
        ]

        st.session_state["battery_result"] = result

        st.success(
            "Batarya tasarımı proje verilerine başarıyla kaydedildi."
        )

    st.caption(
        "Tip: Kritik yük tesisin toplam gücü değildir. "
        "Kesinti sırasında çalışması zorunlu olan yüklerin toplamıdır."
    )