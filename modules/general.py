import streamlit as st

from core.project_state import get_project
from services.profile_assistant import (
    get_profile_names,
    apply_profile_defaults
)


def safe_index(options, value, default_index=0):
    if value in options:
        return options.index(value)

    return default_index


def show_general():

    project = get_project()

    st.title("📋 Genel Bilgiler")

    st.write("Mikroşebeke tasarımı için temel proje bilgilerini girin.")

    st.divider()

    st.subheader("🧠 Akıllı Proje Asistanı")

    st.info(
        "Teknik bilgileri bilmiyorsanız önce kullanıcı tipini seçin. "
        "Sistem bazı alanları sizin için tahmini olarak doldurur. "
        "İsterseniz sonradan tüm değerleri değiştirebilirsiniz."
    )

    assistant_profiles = get_profile_names()

    selected_profile = st.selectbox(
        "Kullanıcı / Tesis Tipi",
        assistant_profiles,
        index=safe_index(
            assistant_profiles,
            project["assistant_profile"],
            0
        )
    )

    col_assistant_1, col_assistant_2 = st.columns([1, 2])

    with col_assistant_1:

        if st.button("Önerilen Değerleri Uygula", type="primary"):

            apply_profile_defaults(project, selected_profile)

            st.success("Akıllı asistan önerileri uygulandı.")

            st.rerun()

    with col_assistant_2:

        if project["assistant_note"]:

            st.warning(project["assistant_note"])

        else:

            st.write("Bir kullanıcı tipi seçip önerilen değerleri uygulayabilirsiniz.")

    st.divider()

    st.subheader("📁 Proje Bilgileri")

    col1, col2 = st.columns(2)

    with col1:

        project["project_name"] = st.text_input(
            "Proje Adı",
            value=project["project_name"],
            max_chars=120
        )

        project["company"] = st.text_input(
            "Firma Adı",
            value=project["company"],
            max_chars=120
        )

        project["customer"] = st.text_input(
            "Müşteri Adı",
            value=project["customer"],
            max_chars=120
        )

    with col2:

        project_types = [
            "Konut",
            "Ticari",
            "Sanayi",
            "Tarımsal",
            "Kampüs",
            "Hastane",
            "Off-grid",
            "Diğer"
        ]

        project["project_type"] = st.selectbox(
            "Proje Türü",
            project_types,
            index=safe_index(project_types, project["project_type"], 0)
        )

        project["description"] = st.text_area(
            "Proje Açıklaması",
            value=project["description"],
            max_chars=2000
        )

    st.divider()

    st.subheader("📍 Konum Bilgileri")

    st.caption(
        "Adres bilgilerini burada düzenleyebilir, kesin koordinatı "
        "Harita sayfasından iki aşamalı seçimle onaylayabilirsiniz."
    )

    col1, col2 = st.columns(2)

    with col1:

        project["country"] = st.text_input(
            "Ülke",
            value=project["country"],
            max_chars=120
        )

        project["city"] = st.text_input(
            "İl",
            value=project["city"],
            max_chars=120
        )

        project["district"] = st.text_input(
            "İlçe",
            value=project["district"],
            max_chars=120
        )

    with col2:

        project["address"] = st.text_area(
            "Açık Adres",
            value=project["address"],
            max_chars=500
        )

        latitude = project.get("latitude")
        longitude = project.get("longitude")

        if (
            project.get("location_confirmed", False)
            and latitude is not None
            and longitude is not None
        ):
            st.success(
                "Kesin konum onaylandı: "
                f"{float(latitude):.6f}, {float(longitude):.6f}"
            )
        elif latitude is not None and longitude is not None:
            st.info(
                "Yaklaşık konum mevcut: "
                f"{float(latitude):.6f}, {float(longitude):.6f}. "
                "Kesin konumu Harita sayfasından onaylayın."
            )
        else:
            st.warning(
                "Koordinat seçilmedi. Kesin konum için Harita sayfasını kullanın."
            )

    st.divider()

    st.subheader("⚡ Elektrik Sistemi")

    col1, col2 = st.columns(2)

    with col1:

        voltage_options = [
            "230 V",
            "400 V",
            "6.3 kV",
            "15.8 kV",
            "31.5 kV",
            "34.5 kV",
            "154 kV"
        ]

        project["voltage"] = st.selectbox(
            "Gerilim Seviyesi",
            voltage_options,
            index=safe_index(voltage_options, project["voltage"], 1)
        )

        frequency_options = [
            "50 Hz",
            "60 Hz"
        ]

        project["frequency"] = st.selectbox(
            "Frekans",
            frequency_options,
            index=safe_index(frequency_options, project["frequency"], 0)
        )

        phase_options = [
            "Monofaze",
            "Trifaze"
        ]

        project["phase"] = st.selectbox(
            "Faz Tipi",
            phase_options,
            index=safe_index(phase_options, project["phase"], 1)
        )

    with col2:

        project["contract_power"] = st.number_input(
            "Sözleşme Gücü (kW)",
            min_value=0.0,
            max_value=1_000_000_000.0,
            value=float(project["contract_power"])
        )

        project["peak_power"] = st.number_input(
            "Maksimum Talep / Pik Güç (kW)",
            min_value=0.0,
            max_value=1_000_000_000.0,
            value=float(project["peak_power"])
        )

        project["power_factor"] = st.slider(
            "Güç Faktörü",
            0.0,
            1.0,
            float(project["power_factor"])
        )

    st.divider()

    st.subheader("🔌 Enerji Tüketimi")

    col1, col2 = st.columns(2)

    with col1:

        project["daily_energy"] = st.number_input(
            "Günlük Enerji Tüketimi (kWh)",
            min_value=0.0,
            max_value=1_000_000_000_000.0,
            value=float(project["daily_energy"])
        )

        project["annual_energy"] = st.number_input(
            "Yıllık Enerji Tüketimi (kWh)",
            min_value=0.0,
            max_value=1_000_000_000_000.0,
            value=float(project["annual_energy"])
        )

    with col2:

        critical_load_percent = st.slider(
            "Kritik Yük Oranı (%)",
            0,
            100,
            int(project.get("critical_load_percent", 0)),
            help=(
                "Toplam pik gücün elektrik kesintisi sırasında "
                "çalışmaya devam etmesi gereken kısmıdır."
            )
        )

        project["critical_load_percent"] = critical_load_percent

        if project["peak_power"] > 0:

            estimated_critical_load_kw = (
                project["peak_power"]
                * critical_load_percent
                / 100
            )

            st.info(
                "Orana göre tahmini kritik yük: "
                f"**{estimated_critical_load_kw:.2f} kW**"
            )

        elif project["daily_energy"] > 0:

            estimated_average_power = project["daily_energy"] / 24

            st.info(
                f"Tahmini ortalama güç: {estimated_average_power:.2f} kW. "
                "Kritik yükü kW olarak hesaplamak için pik gücü de girin."
            )

        else:

            st.info(
                "Pik güç girildiğinde kritik yük oranının "
                "kW karşılığı gösterilecek."
            )

    st.divider()

    st.subheader("☀️ Güneş Sistemi Ön Bilgileri")

    col1, col2 = st.columns(2)

    with col1:

        installation_options = [
            "Çatı",
            "Arazi",
            "Otopark",
            "Cephe",
            "Hibrit"
        ]

        project["installation_type"] = st.selectbox(
            "Kurulum Tipi",
            installation_options,
            index=safe_index(
                installation_options,
                project["installation_type"],
                0
            )
        )

        project["roof_area"] = st.number_input(
            "Toplam Alan / Çatı Alanı (m²)",
            min_value=0.0,
            max_value=1_000_000_000.0,
            value=float(project["roof_area"])
        )

        project["usable_area"] = st.number_input(
            "Kullanılabilir Alan (m²)",
            min_value=0.0,
            max_value=1_000_000_000.0,
            value=float(project["usable_area"])
        )

    with col2:

        project["panel_tilt"] = st.slider(
            "Panel Eğimi (°)",
            0,
            90,
            int(project["panel_tilt"])
        )

        project["panel_azimuth"] = st.slider(
            "Panel Azimutu (°)",
            0,
            360,
            int(project["panel_azimuth"])
        )

        st.caption(
            "Türkiye için güney yönü yaklaşık 180° kabul edilir. "
            "PV Sistemi sayfası bu eğim ve azimut değerlerini kullanır."
        )

    st.divider()

    st.subheader("🔋 Batarya Ön Bilgileri")

    col1, col2 = st.columns(2)

    with col1:

        chemistry_options = [
            "LiFePO4",
            "LFP",
            "NMC",
            "Kurşun Asit",
            "LTO",
            "Sodyum İyon"
        ]

        project["battery_chemistry"] = st.selectbox(
            "Batarya Kimyası",
            chemistry_options,
            index=safe_index(
                chemistry_options,
                project["battery_chemistry"],
                0
            )
        )

        project["battery_efficiency"] = st.slider(
            "Batarya Verimi (%)",
            1,
            100,
            int(project["battery_efficiency"])
        )

        project["battery_dod"] = st.slider(
            "Maksimum DoD (%)",
            1,
            100,
            int(project["battery_dod"])
        )

    with col2:

        project["battery_soc_min"] = st.slider(
            "Minimum SOC (%)",
            0,
            100,
            int(project["battery_soc_min"])
        )

        project["battery_soc_max"] = st.slider(
            "Maksimum SOC (%)",
            0,
            100,
            int(project["battery_soc_max"])
        )

        if project["battery_soc_min"] >= project["battery_soc_max"]:
            st.error(
                "Minimum SOC, maksimum SOC değerinden küçük olmalıdır."
            )
        else:
            st.caption(
                "Bu alanlar batarya boyutlandırma ve simülasyonda kullanılır."
            )

    st.divider()

    st.subheader("⚡ Şebeke ve Tarife Bilgileri")

    col1, col2 = st.columns(2)

    with col1:

        project["distribution_company"] = st.text_input(
            "Dağıtım Şirketi",
            value=project["distribution_company"],
            max_chars=120
        )

        subscriber_options = [
            "Mesken",
            "Ticarethane",
            "Sanayi",
            "Organize Sanayi Bölgesi",
            "Tarımsal Sulama",
            "Off-grid"
        ]

        project["subscriber_type"] = st.selectbox(
            "Abone Tipi",
            subscriber_options,
            index=safe_index(
                subscriber_options,
                project["subscriber_type"],
                0
            )
        )

        tariff_options = [
            "Tek Zamanlı",
            "Çok Zamanlı",
            "Şebekesiz"
        ]

        project["tariff_type"] = st.selectbox(
            "Tarife Tipi",
            tariff_options,
            index=safe_index(
                tariff_options,
                project["tariff_type"],
                0
            )
        )

    with col2:

        project["day_price"] = st.number_input(
            "Gündüz / Tek Zamanlı Fiyat (TL/kWh)",
            min_value=0.0,
            max_value=1_000_000.0,
            value=float(project["day_price"])
        )

        project["peak_price"] = st.number_input(
            "Puant Fiyatı (TL/kWh)",
            min_value=0.0,
            max_value=1_000_000.0,
            value=float(project["peak_price"])
        )

        project["night_price"] = st.number_input(
            "Gece Fiyatı (TL/kWh)",
            min_value=0.0,
            max_value=1_000_000.0,
            value=float(project["night_price"])
        )

    st.divider()

    st.subheader("💰 Ekonomik Parametreler")

    col1, col2, col3 = st.columns(3)

    with col1:

        project["inflation"] = st.number_input(
            "Enflasyon (%)",
            min_value=0.0,
            max_value=200.0,
            value=float(project["inflation"])
        )

    with col2:

        project["discount_rate"] = st.number_input(
            "İskonto Oranı (%)",
            min_value=0.0,
            max_value=200.0,
            value=float(project["discount_rate"])
        )

    with col3:

        project["electricity_increase"] = st.number_input(
            "Elektrik Zam Oranı (%)",
            min_value=0.0,
            max_value=200.0,
            value=float(project["electricity_increase"])
        )

    project["analysis_year"] = st.slider(
        "Analiz Süresi (Yıl)",
        1,
        50,
        int(project["analysis_year"])
    )

    st.divider()

    st.success("✅ Bilgiler otomatik olarak kaydediliyor.")

    st.caption(
        "Tip: Kullanıcı teknik değerleri bilmiyorsa önce Akıllı Proje Asistanı ile başlangıç değerlerini doldurabilir, "
        "sonra sadece bildiği alanları manuel değiştirebilir."
    )