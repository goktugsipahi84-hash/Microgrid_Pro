from __future__ import annotations

import streamlit as st

from core.project_state import get_project
from utils.file_manager import (
    ANALYSIS_SESSION_KEYS,
    create_project_download,
    get_package_summary,
    read_project_file
)


FORM_STATE_KEYS = [
    "economic_form_initialized",
    "simulation_form_initialized",
    "battery_form_initialized",
    "grid_form_initialized",
    "scenario_form_initialized",
    "_result_freshness_baseline",
    "_result_freshness_run_start_project",
    "_result_freshness_run_start_results",
    "_result_freshness_pending_notices",
    "generated_report_pdf",
    "generated_report_filename",
    "report_title_input",

    # Harita bileşeninin geçici seçim durumu.
    "pending_map_click",
    "last_processed_click",
    "last_click_info",
    "map_status_message",
    "map_coordinate_update",
    "map_revision",

    # Manuel koordinat widgetlarının session_state değerleri.
    # Proje açıldığında veya sıfırlandığında temizlenir;
    # Harita sayfası yeni proje koordinatlarıyla yeniden oluşturur.
    "manual_location_latitude",
    "manual_location_longitude"
]


FORM_STATE_PREFIXES = [
    "eco_",
    "sim_",
    "battery_",
    "grid_",
    "scenario_",
    "solar_",
    "solar_monthly_chart_",
    "dashboard_energy_",
    "dashboard_economic_",
    "dashboard_simulation_",
    "economic_cash_flow_",
    "simulation_energy_flow_",
    "simulation_battery_",

    # st_folium bileşenleri map_revision ile dinamik anahtar alır.
    # Eski projeden kalan harita bileşeni verilerini temizler.
    "location_select_map_"
]


def clear_temporary_interface_state():
    keys_to_remove = []

    for key in list(
        st.session_state.keys()
    ):
        if key in FORM_STATE_KEYS:
            keys_to_remove.append(
                key
            )

            continue

        if any(
            key.startswith(prefix)
            for prefix in FORM_STATE_PREFIXES
        ):
            keys_to_remove.append(
                key
            )

    for key in keys_to_remove:
        st.session_state.pop(
            key,
            None
        )


def clear_analysis_results():
    for session_key in (
        ANALYSIS_SESSION_KEYS.keys()
    ):
        st.session_state.pop(
            session_key,
            None
        )


def apply_loaded_project(
    package
):
    project = get_project()

    loaded_project = package.get(
        "project",
        {}
    )

    analysis_results = package.get(
        "analysis_results",
        {}
    )

    clear_temporary_interface_state()
    clear_analysis_results()

    project.clear()
    project.update(
        loaded_project
    )

    for session_key, package_key in (
        ANALYSIS_SESSION_KEYS.items()
    ):
        result = analysis_results.get(
            package_key
        )

        if result:
            st.session_state[
                session_key
            ] = result

    st.session_state[
        "project_file_message"
    ] = {
        "type": "success",
        "text": (
            "Proje ve kayıtlı analiz sonuçları "
            "başarıyla yüklendi."
        )
    }


def reset_current_project():
    project = get_project()

    clear_temporary_interface_state()
    clear_analysis_results()

    project.clear()

    st.session_state[
        "project_file_message"
    ] = {
        "type": "success",
        "text": (
            "Aktif proje temizlendi. "
            "Yeni proje için varsayılan alanlar "
            "yeniden oluşturuldu."
        )
    }


def show_page_message():
    message = st.session_state.pop(
        "project_file_message",
        None
    )

    if not message:
        return

    message_type = message.get(
        "type",
        "info"
    )

    message_text = message.get(
        "text",
        ""
    )

    if message_type == "success":
        st.success(
            message_text
        )

    elif message_type == "warning":
        st.warning(
            message_text
        )

    elif message_type == "error":
        st.error(
            message_text
        )

    else:
        st.info(
            message_text
        )


def show_active_project_summary(
    project
):
    st.subheader(
        "📌 Aktif Proje Özeti"
    )

    solar_result = st.session_state.get(
        "solar_result",
        {}
    )

    battery_result = st.session_state.get(
        "battery_result",
        {}
    )

    grid_result = st.session_state.get(
        "grid_result",
        {}
    )

    simulation_result = st.session_state.get(
        "simulation_result",
        {}
    )

    scenario_result = st.session_state.get(
        "scenario_result",
        {}
    )

    economics_result = st.session_state.get(
        "economics_result",
        {}
    )

    validation_result = st.session_state.get(
        "validation_result",
        {}
    )

    summary_col1, summary_col2, summary_col3 = (
        st.columns(3)
    )

    with summary_col1:
        st.info(
            f"""
**Proje:** {project.get("project_name") or "İsimsiz Proje"}

**Proje Türü:** {project.get("project_type") or "-"}

**Müşteri:** {project.get("customer") or "-"}
"""
        )

    with summary_col2:
        st.info(
            f"""
**Şehir:** {project.get("city") or "-"}

**İlçe:** {project.get("district") or "-"}

**Konum Onayı:** {
    "Tamamlandı"
    if project.get("location_confirmed", False)
    else "Bekleniyor"
}
"""
        )

    completed_analyses = []

    if solar_result:
        completed_analyses.append(
            "PV"
        )

    if battery_result:
        completed_analyses.append(
            "Batarya"
        )

    if grid_result:
        completed_analyses.append(
            "Şebeke"
        )

    if simulation_result:
        completed_analyses.append(
            "Simülasyon"
        )

    if scenario_result:
        completed_analyses.append(
            "Senaryo"
        )

    if economics_result:
        completed_analyses.append(
            "Ekonomi"
        )

    if validation_result:
        completed_analyses.append(
            "Proje Kontrolü"
        )

    with summary_col3:
        st.info(
            f"""
**Kayıtlı Analiz Sayısı:** {len(completed_analyses)}

**Analizler:** {
    ", ".join(completed_analyses)
    if completed_analyses
    else "Henüz yok"
}
"""
        )


def show_project_files():
    project = get_project()

    st.title(
        "📁 Proje Dosyaları"
    )

    st.write(
        "Proje bilgilerini ve bütün analiz sonuçlarını "
        "tek bir Microgrid Pro dosyasında kaydet veya "
        "daha önce kaydedilmiş bir projeyi aç."
    )

    show_page_message()

    st.divider()

    show_active_project_summary(
        project
    )

    st.divider()

    st.subheader(
        "💾 Projeyi Bilgisayara Kaydet"
    )

    st.info(
        "İndirilen dosya; proje bilgileri, konum, PVGIS, "
        "batarya, şebeke, simülasyon, senaryo karşılaştırması, "
        "ekonomik analiz ve proje kontrolü sonuçlarını birlikte içerir."
    )

    try:
        project_bytes, project_filename = (
            create_project_download(
                project=project,
                session_state=(
                    st.session_state
                )
            )
        )

        st.download_button(
            label="⬇️ Tam Proje Dosyasını İndir",
            data=project_bytes,
            file_name=project_filename,
            mime="application/json",
            type="primary",
            width="stretch"
        )

        st.caption(
            f"Oluşturulacak dosya: "
            f"{project_filename}"
        )

    except Exception as error:
        st.error(
            "Proje dosyası hazırlanamadı: "
            f"{error}"
        )

    st.divider()

    st.subheader(
        "📂 Kayıtlı Projeyi Aç"
    )

    uploaded_file = st.file_uploader(
        "Microgrid Pro proje dosyasını seç",
        type=["json"],
        accept_multiple_files=False,
        max_upload_size=5,
        help=(
            "Yeni ve eski Microgrid Pro JSON "
            "proje dosyaları desteklenir."
        )
    )

    loaded_package = None

    if uploaded_file is not None:
        loaded_package, load_error = (
            read_project_file(
                uploaded_file.getvalue()
            )
        )

        if load_error:
            st.error(
                load_error
            )

        elif loaded_package:
            summary = get_package_summary(
                loaded_package
            )

            st.success(
                "Geçerli proje dosyası okundu."
            )

            preview_col1, preview_col2 = (
                st.columns(2)
            )

            with preview_col1:
                st.info(
                    f"""
**Proje:** {summary["project_name"]}

**Proje Türü:** {summary["project_type"]}

**Müşteri:** {summary["customer"]}

**Şehir:** {summary["city"]}
"""
                )

            analyses_text = (
                ", ".join(
                    summary[
                        "available_analyses"
                    ]
                )
                if summary[
                    "available_analyses"
                ]
                else "Analiz sonucu bulunmuyor"
            )

            with preview_col2:
                st.info(
                    f"""
**Dosya Sürümü:** {summary["file_version"]}

**Kayıt Tarihi:** {summary["saved_at"]}

**Kayıtlı Analizler:** {analyses_text}
"""
                )

            st.warning(
                "Projeyi açtığında mevcut aktif proje "
                "ve mevcut analiz sonuçları değiştirilecek."
            )

            if st.button(
                "📂 Bu Projeyi Aç",
                type="primary",
                width="stretch"
            ):
                apply_loaded_project(
                    loaded_package
                )

                st.rerun()

    st.divider()

    st.subheader(
        "🧹 Yeni Proje Başlat"
    )

    st.warning(
        "Bu işlem aktif proje bilgilerini ve mevcut "
        "analiz sonuçlarını temizler. Önce proje dosyanı "
        "indirerek yedeklemen önerilir."
    )

    confirmation = st.checkbox(
        "Aktif projeyi temizlemek istediğimi onaylıyorum",
        key="reset_project_confirmation"
    )

    if st.button(
        "🗑️ Aktif Projeyi Temizle",
        disabled=not confirmation,
        width="stretch"
    ):
        reset_current_project()

        st.rerun()

    st.divider()

    st.caption(
        "Microgrid Pro proje dosyaları JSON biçimindedir. "
        "Dosyalar metin tabanlıdır ancak program dışında "
        "düzenlenmesi veri uyumsuzluğuna neden olabilir."
    )