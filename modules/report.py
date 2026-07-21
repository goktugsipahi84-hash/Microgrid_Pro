from __future__ import annotations

import streamlit as st

from core.project_state import get_project
from utils.pdf_generator import (
    create_report_filename,
)
from utils.pdf_visual_appendix import (
    create_enhanced_project_pdf,
    get_available_visuals,
)


def safe_float(
    value,
    default=0.0,
):
    try:
        if value is None or value == "":
            return default

        return float(value)

    except (TypeError, ValueError):
        return default


def get_scenario_result(
    project,
):
    session_result = (
        st.session_state.get(
            "scenario_result",
            {},
        )
    )

    if session_result:
        return session_result

    project_result = project.get(
        "scenario_comparison",
        {},
    )

    if isinstance(
        project_result,
        dict,
    ):
        return project_result

    return {}


def get_report_status(
    project,
):
    solar_result = st.session_state.get(
        "solar_result",
        {},
    )

    battery_result = (
        st.session_state.get(
            "battery_result",
            {},
        )
    )

    grid_result = st.session_state.get(
        "grid_result",
        {},
    )

    simulation_result = (
        st.session_state.get(
            "simulation_result",
            {},
        )
    )

    economics_result = (
        st.session_state.get(
            "economics_result",
            {},
        )
    )

    scenario_result = (
        get_scenario_result(
            project
        )
    )

    statuses = [
        {
            "name": "Proje Bilgileri",
            "complete": bool(
                project.get(
                    "project_name"
                )
                and project.get(
                    "project_type"
                )
            ),
        },
        {
            "name": "Konum",
            "complete": bool(
                project.get(
                    "location_confirmed",
                    False,
                )
            ),
        },
        {
            "name": "PV Analizi",
            "complete": (
                safe_float(
                    project.get(
                        "pv_annual_production"
                    ),
                    0,
                )
                > 0
                or safe_float(
                    solar_result.get(
                        "annual_energy_kwh"
                    ),
                    0,
                )
                > 0
            ),
        },
        {
            "name": "Batarya Analizi",
            "complete": (
                safe_float(
                    project.get(
                        "battery_capacity"
                    ),
                    0,
                )
                > 0
                or safe_float(
                    battery_result.get(
                        "installed_capacity_kwh"
                    ),
                    0,
                )
                > 0
            ),
        },
        {
            "name": "Şebeke Analizi",
            "complete": bool(
                project.get(
                    "annual_cost_before_pv"
                )
                is not None
                or grid_result
            ),
        },
        {
            "name": "Simülasyon",
            "complete": bool(
                simulation_result
                or (
                    "simulation_self_sufficiency_percent"
                    in project
                )
            ),
        },
        {
            "name": "Senaryo Karşılaştırma",
            "complete": bool(
                scenario_result
                and scenario_result.get(
                    "scenarios"
                )
            ),
        },
        {
            "name": "Ekonomik Analiz",
            "complete": bool(
                safe_float(
                    project.get(
                        "total_investment"
                    ),
                    0,
                )
                > 0
                or economics_result
            ),
        },
    ]

    completed_count = sum(
        1
        for status in statuses
        if status["complete"]
    )

    completion_percent = (
        completed_count
        / len(statuses)
        * 100
        if statuses
        else 0
    )

    return (
        statuses,
        completion_percent,
    )


def generate_pdf(
    project,
    report_title,
):
    scenario_result = (
        get_scenario_result(
            project
        )
    )

    return create_enhanced_project_pdf(
        project=project,
        solar_result=(
            st.session_state.get(
                "solar_result",
                {},
            )
        ),
        battery_result=(
            st.session_state.get(
                "battery_result",
                {},
            )
        ),
        grid_result=(
            st.session_state.get(
                "grid_result",
                {},
            )
        ),
        simulation_result=(
            st.session_state.get(
                "simulation_result",
                {},
            )
        ),
        economics_result=(
            st.session_state.get(
                "economics_result",
                {},
            )
        ),
        scenario_result=(
            scenario_result
        ),
        report_title=report_title,
    )


def show_report():
    project = get_project()

    solar_result = st.session_state.get(
        "solar_result",
        {},
    )

    simulation_result = (
        st.session_state.get(
            "simulation_result",
            {},
        )
    )

    economics_result = (
        st.session_state.get(
            "economics_result",
            {},
        )
    )

    scenario_result = (
        get_scenario_result(
            project
        )
    )

    st.title(
        "📄 Profesyonel Proje Raporu"
    )

    st.write(
        "Proje, konum, PV, batarya, şebeke, "
        "simülasyon, senaryo ve ekonomik analiz "
        "sonuçlarını profesyonel PDF raporunda birleştir."
    )

    st.divider()

    st.subheader(
        "✅ Rapor Hazırlık Durumu"
    )

    statuses, completion_percent = (
        get_report_status(
            project
        )
    )

    st.progress(
        completion_percent / 100,
        text=(
            "Rapor veri tamamlanma oranı: "
            f"%{completion_percent:.0f}"
        ),
    )

    status_columns = st.columns(
        4
    )

    for index, status in enumerate(
        statuses
    ):
        with status_columns[
            index % 4
        ]:
            if status["complete"]:
                st.success(
                    f"✅ {status['name']}"
                )

            else:
                st.warning(
                    f"⏳ {status['name']}"
                )

    if completion_percent < 100:
        st.info(
            "Eksik modüller olsa da rapor "
            "oluşturabilirsin. Tamamlanmamış alanlar "
            "raporda boş veya sıfır görünebilir."
        )

    st.divider()

    st.subheader(
        "📊 Rapora Eklenecek Görseller"
    )

    available_visuals = (
        get_available_visuals(
            solar_result=solar_result,
            simulation_result=(
                simulation_result
            ),
            economics_result=(
                economics_result
            ),
            scenario_result=(
                scenario_result
            ),
        )
    )

    if available_visuals:
        visual_columns = st.columns(
            3
        )

        for index, visual_name in enumerate(
            available_visuals
        ):
            with visual_columns[
                index % 3
            ]:
                st.success(
                    f"✅ {visual_name}"
                )

        st.caption(
            f"PDF raporuna toplam "
            f"{len(available_visuals)} görsel "
            "analiz grafiği eklenecek."
        )

    else:
        st.warning(
            "Grafik oluşturabilecek aktif analiz sonucu "
            "bulunmuyor. PDF yalnızca tablo ve metin "
            "bölümlerini içerecek."
        )

    st.divider()

    st.subheader(
        "📝 Rapor Ayarları"
    )

    if (
        "report_title_input"
        not in st.session_state
    ):
        st.session_state[
            "report_title_input"
        ] = (
            "Microgrid Pro Teknik ve Ekonomik "
            "Ön Fizibilite Raporu"
        )

    report_title = st.text_input(
        "Rapor başlığı",
        key="report_title_input",
        max_chars=160,
    )

    project_name = (
        project.get("project_name")
        or "İsimsiz Proje"
    )

    pv_production = safe_float(
        project.get(
            "pv_annual_production"
        ),
        safe_float(
            solar_result.get(
                "annual_energy_kwh"
            ),
            0,
        ),
    )

    simulation_summary = (
        simulation_result.get(
            "summary",
            {},
        )
    )

    simulation_self_sufficiency = (
        safe_float(
            project.get(
                "simulation_self_sufficiency_percent"
            ),
            safe_float(
                simulation_summary.get(
                    "self_sufficiency_percent"
                ),
                0,
            ),
        )
    )

    best_scenario_name = (
        scenario_result.get(
            "best_scenario_name"
        )
        or project.get(
            "selected_scenario_name"
        )
        or "-"
    )

    summary_col1, summary_col2, summary_col3, summary_col4 = (
        st.columns(4)
    )

    with summary_col1:
        st.metric(
            "Proje",
            project_name,
        )

    with summary_col2:
        st.metric(
            "Yıllık Tüketim",
            (
                f"{safe_float(project.get('annual_energy'), 0):,.0f} "
                "kWh"
            ),
        )

    with summary_col3:
        st.metric(
            "Yıllık PV Üretimi",
            f"{pv_production:,.0f} kWh",
        )

    with summary_col4:
        st.metric(
            "Simülasyon Öz Yeterliliği",
            (
                f"%{simulation_self_sufficiency:.1f}"
                if (
                    simulation_result
                    or (
                        "simulation_self_sufficiency_percent"
                        in project
                    )
                )
                else "-"
            ),
        )

    second_col1, second_col2, second_col3, second_col4 = (
        st.columns(4)
    )

    with second_col1:
        st.metric(
            "Batarya Kapasitesi",
            (
                f"{safe_float(project.get('battery_capacity'), 0):,.1f} "
                "kWh"
            ),
        )

    with second_col2:
        st.metric(
            "Yıllık Tasarruf",
            (
                f"{safe_float(project.get('annual_energy_savings'), 0):,.0f} "
                "TL"
            ),
        )

    with second_col3:
        st.metric(
            "Toplam Yatırım",
            (
                f"{safe_float(project.get('total_investment'), 0):,.0f} "
                "TL"
            ),
        )

    with second_col4:
        st.metric(
            "Öne Çıkan Senaryo",
            best_scenario_name,
        )

    st.divider()

    st.subheader(
        "📦 PDF Oluşturma"
    )

    button_col1, button_col2 = st.columns(
        [1, 2]
    )

    with button_col1:
        create_clicked = st.button(
            "Görselli PDF Raporunu Hazırla",
            type="primary",
            width="stretch",
        )

    with button_col2:
        st.info(
            "Raporun ilk bölümü teknik ve ekonomik "
            "tabloları, son bölümü ise kullanılabilir "
            "analiz grafiklerini içerir."
        )

    if create_clicked:
        if not report_title.strip():
            st.error(
                "Rapor başlığı boş olamaz."
            )

        else:
            try:
                with st.spinner(
                    "Tablolar ve grafikler PDF raporuna hazırlanıyor..."
                ):
                    pdf_bytes = generate_pdf(
                        project,
                        report_title.strip(),
                    )

                st.session_state[
                    "generated_report_pdf"
                ] = pdf_bytes

                st.session_state[
                    "generated_report_filename"
                ] = create_report_filename(
                    project
                )

                st.success(
                    "Görsel analizleri içeren PDF raporu hazırlandı."
                )

            except Exception as error:
                st.session_state.pop(
                    "generated_report_pdf",
                    None,
                )

                st.session_state.pop(
                    "generated_report_filename",
                    None,
                )

                st.error(
                    "PDF raporu oluşturulamadı: "
                    f"{error}"
                )

    pdf_bytes = st.session_state.get(
        "generated_report_pdf"
    )

    pdf_filename = (
        st.session_state.get(
            "generated_report_filename",
            "microgrid_pro_raporu.pdf",
        )
    )

    if pdf_bytes:
        st.download_button(
            label="⬇️ Görselli PDF Raporunu İndir",
            data=pdf_bytes,
            file_name=pdf_filename,
            mime="application/pdf",
            type="primary",
            width="stretch",
        )

        st.success(
            f"Hazır dosya: {pdf_filename}"
        )

    else:
        st.warning(
            "Henüz PDF hazırlanmadı. "
            "Yukarıdaki butona basarak raporu oluştur."
        )

    st.divider()

    st.caption(
        "Rapor ön fizibilite amacıyla hazırlanır. "
        "Gerçek yatırım kararında güncel teklifler, "
        "tarifeler, saha ölçümleri ve mühendislik "
        "hesapları ayrıca doğrulanmalıdır."
    )