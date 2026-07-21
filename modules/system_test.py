from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core.project_state import get_project
from services.data_audit import (
    run_system_audit,
    synchronize_project_data
)
from utils.chart_tools import render_professional_chart


STATUS_LABELS = {
    "ok": "Uyumlu",
    "minor": "Küçük Fark",
    "conflict": "Çelişki",
    "missing": "Eksik"
}


STATUS_ICONS = {
    "ok": "✅",
    "minor": "ℹ️",
    "conflict": "❌",
    "missing": "⚠️"
}


MODULE_ICONS = {
    "success": "✅",
    "warning": "⚠️",
    "error": "❌",
    "info": "ℹ️"
}


def format_value(
    value,
    unit
):
    if value is None:
        return "-"

    if unit == "%":
        return f"%{float(value):,.2f}"

    if unit in [
        "TL",
        "kWh"
    ]:
        return (
            f"{float(value):,.2f} "
            f"{unit}"
        )

    return (
        f"{float(value):,.2f} "
        f"{unit}"
    )


def create_module_score_chart(
    module_checks
):
    module_names = [
        item["name"]
        for item in module_checks
    ]

    module_scores = [
        item["score"]
        for item in module_checks
    ]

    bar_colors = []

    for item in module_checks:
        if item["status"] == "success":
            bar_colors.append(
                "#16A34A"
            )

        elif item["status"] == "warning":
            bar_colors.append(
                "#F59E0B"
            )

        elif item["status"] == "error":
            bar_colors.append(
                "#DC2626"
            )

        else:
            bar_colors.append(
                "#2563EB"
            )

    figure = go.Figure()

    figure.add_trace(
        go.Bar(
            x=module_names,
            y=module_scores,
            marker={
                "color": bar_colors,
                "line": {
                    "color": "#475569",
                    "width": 0.7
                }
            },
            text=module_scores,
            texttemplate="%{text:.0f}%",
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Hazırlık: %{y:.1f}%"
                "<extra></extra>"
            )
        )
    )

    figure.add_hline(
        y=100,
        line_width=1.5,
        line_dash="dot",
        line_color="#94A3B8",
        annotation_text="%100",
        annotation_position="top right"
    )

    figure.update_layout(
        title={
            "text": (
                "<b>Uçtan Uca Modül Hazırlık Durumu</b>"
                "<br>"
                "<sup>"
                "Proje akışındaki bütün ana modüllerin "
                "çalışma ve veri durumu"
                "</sup>"
            ),
            "x": 0.02,
            "xanchor": "left",
            "font": {
                "size": 20,
                "color": "#0F172A"
            }
        },
        showlegend=False,
        bargap=0.35,
        margin={
            "l": 70,
            "r": 35,
            "t": 105,
            "b": 135
        },
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#F8FAFC",
        font={
            "family": (
                "Arial, Helvetica, sans-serif"
            ),
            "size": 13,
            "color": "#334155"
        }
    )

    figure.update_xaxes(
        title_text="Proje Modülü",
        showgrid=False,
        showline=True,
        linecolor="#CBD5E1",
        tickangle=-35,
        fixedrange=False
    )

    figure.update_yaxes(
        title_text="Hazırlık Oranı (%)",
        range=[0, 115],
        showgrid=True,
        gridcolor="#E2E8F0",
        ticksuffix="%",
        fixedrange=False
    )

    return figure


def show_module_status(
    module
):
    status = module.get(
        "status",
        "info"
    )

    icon = MODULE_ICONS.get(
        status,
        "ℹ️"
    )

    title = module.get(
        "name",
        "Modül"
    )

    message = module.get(
        "message",
        ""
    )

    score = module.get(
        "score",
        0
    )

    text = (
        f"{icon} **{title}**\n\n"
        f"{message}\n\n"
        f"Hazırlık: **%{score:.0f}**"
    )

    if status == "success":
        st.success(
            text
        )

    elif status == "warning":
        st.warning(
            text
        )

    elif status == "error":
        st.error(
            text
        )

    else:
        st.info(
            text
        )


def create_compatibility_dataframe(
    fields
):
    rows = []

    for field in fields:
        sources_text = ", ".join(
            (
                f"{source['source']}: "
                f"{format_value(source['value'], field['unit'])}"
            )
            for source in field["sources"]
        )

        rows.append(
            {
                "Veri": field["label"],
                "Ana Değer": format_value(
                    field["canonical_value"],
                    field["unit"]
                ),
                "Ana Kaynak": (
                    field["canonical_source"]
                ),
                "Durum": (
                    f"{STATUS_ICONS[field['status']]} "
                    f"{STATUS_LABELS[field['status']]}"
                ),
                "Bulunan Kaynaklar": (
                    sources_text
                    if sources_text
                    else "-"
                )
            }
        )

    return pd.DataFrame(
        rows
    )


def show_system_test():
    project = get_project()

    st.title(
        "🧪 Uçtan Uca Sistem Testi"
    )

    st.write(
        "Bütün proje modüllerinin çalışma durumunu ve "
        "aynı verinin farklı modüllerde uyumlu olup "
        "olmadığını tek ekranda kontrol et."
    )

    st.warning(
        "Senkronizasyon işlemi yalnızca bulunan ana değerleri "
        "proje verisine aktarır. Ayrıntılı analiz sonuçlarını silmez."
    )

    sync_message = st.session_state.pop(
        "system_sync_message",
        None
    )

    if sync_message:
        st.success(
            sync_message
        )

    st.divider()

    button_col1, button_col2 = st.columns(
        [1, 2]
    )

    with button_col1:
        if st.button(
            "🔄 Sistemi Yeniden Test Et",
            type="primary",
            width="stretch"
        ):
            st.rerun()

    with button_col2:
        st.info(
            "Test; proje bilgileri, harita, PVGIS, batarya, "
            "şebeke, simülasyon, ekonomi, PDF ve proje "
            "kaydetme sistemini birlikte inceler."
        )

    audit_result = run_system_audit(
        project=project,
        session_state=st.session_state
    )

    summary = audit_result.get(
        "summary",
        {}
    )

    field_results = audit_result.get(
        "fields",
        []
    )

    module_checks = audit_result.get(
        "modules",
        []
    )

    st.divider()

    st.subheader(
        "📊 Genel Sistem Özeti"
    )

    metric_col1, metric_col2, metric_col3, metric_col4 = (
        st.columns(4)
    )

    with metric_col1:
        st.metric(
            "Genel Hazırlık",
            (
                f"%{summary.get('overall_score', 0):.1f}"
            )
        )

    with metric_col2:
        st.metric(
            "Modül Hazırlığı",
            (
                f"%{summary.get('module_score', 0):.1f}"
            )
        )

    with metric_col3:
        st.metric(
            "Veri Uyumluluğu",
            (
                f"%{summary.get('field_score', 0):.1f}"
            )
        )

    with metric_col4:
        st.metric(
            "Veri Çelişkisi",
            summary.get(
                "conflict_count",
                0
            )
        )

    overall_score = float(
        summary.get(
            "overall_score",
            0
        )
    )

    st.progress(
        min(
            1.0,
            max(
                0.0,
                overall_score / 100
            )
        ),
        text=(
            "Uçtan uca sistem hazırlık oranı: "
            f"%{overall_score:.1f}"
        )
    )

    overall_status = summary.get(
        "overall_status",
        "-"
    )

    if (
        summary.get(
            "error_module_count",
            0
        ) > 0
        or summary.get(
            "conflict_count",
            0
        ) > 0
    ):
        st.error(
            f"Sistem durumu: {overall_status}. "
            "Kırmızı işaretli modül veya veri "
            "çelişkileri incelenmelidir."
        )

    elif (
        summary.get(
            "warning_module_count",
            0
        ) > 0
        or summary.get(
            "missing_count",
            0
        ) > 0
    ):
        st.warning(
            f"Sistem durumu: {overall_status}. "
            "Bazı analizler veya proje değerleri eksik."
        )

    else:
        st.success(
            "Sistem durumu: Bütün ana modüller ve "
            "veri bağlantıları uyumlu görünüyor."
        )

    module_figure = create_module_score_chart(
        module_checks
    )

    render_professional_chart(
        figure=module_figure,
        chart_key=(
            "end_to_end_module_test_chart"
        ),
        filename=(
            "microgrid_pro_ucdan_uca_sistem_testi"
        ),
        normal_height=500,
        large_height=780,
        help_text=(
            "Grafik bütün ana proje modüllerinin "
            "çalışma ve veri hazırlık oranını gösterir."
        )
    )

    st.divider()

    st.subheader(
        "🧩 Modül Kontrolleri"
    )

    module_columns = st.columns(
        3
    )

    for index, module in enumerate(
        module_checks
    ):
        with module_columns[
            index % 3
        ]:
            show_module_status(
                module
            )

    st.divider()

    st.subheader(
        "🔗 Modüller Arası Veri Uyumluluğu"
    )

    compatibility_df = (
        create_compatibility_dataframe(
            field_results
        )
    )

    st.dataframe(
        compatibility_df,
        width="stretch",
        hide_index=True
    )

    problematic_fields = [
        field
        for field in field_results
        if field["status"] in [
            "conflict",
            "minor",
            "missing"
        ]
    ]

    if problematic_fields:
        st.subheader(
            "🔍 İncelenmesi Gereken Veriler"
        )

        for field in problematic_fields:
            icon = STATUS_ICONS[
                field["status"]
            ]

            status_label = STATUS_LABELS[
                field["status"]
            ]

            with st.expander(
                (
                    f"{icon} [{status_label}] "
                    f"{field['label']}"
                ),
                expanded=(
                    field["status"]
                    == "conflict"
                )
            ):
                if field["status"] == "conflict":
                    st.error(
                        field["message"]
                    )

                elif field["status"] == "missing":
                    st.warning(
                        field["message"]
                    )

                else:
                    st.info(
                        field["message"]
                    )

                st.markdown(
                    "**Senkronizasyonda kullanılacak ana değer:** "
                    f"{format_value(field['canonical_value'], field['unit'])}"
                )

                st.markdown(
                    "**Ana kaynak:** "
                    f"{field['canonical_source']}"
                )

                if field["sources"]:
                    source_rows = []

                    for source in field[
                        "sources"
                    ]:
                        source_rows.append(
                            {
                                "Kaynak": (
                                    source["source"]
                                ),
                                "Alan": (
                                    source["path"]
                                ),
                                "Değer": format_value(
                                    source["value"],
                                    field["unit"]
                                )
                            }
                        )

                    st.dataframe(
                        pd.DataFrame(
                            source_rows
                        ),
                        width="stretch",
                        hide_index=True
                    )

                else:
                    st.caption(
                        "Bu değer için hiçbir modülde "
                        "geçerli sonuç bulunamadı."
                    )

    else:
        st.success(
            "Bütün ortak proje değerleri modüller "
            "arasında uyumlu görünüyor."
        )

    st.divider()

    st.subheader(
        "🔄 Ana Proje Verisini Senkronize Et"
    )

    st.info(
        "PVGIS, batarya, şebeke, simülasyon ve ekonomik "
        "analizlerdeki en güncel değerler ana proje "
        "alanlarına aktarılır. Böylece Dashboard, PDF ve "
        "proje dosyası aynı değerleri kullanır."
    )

    if st.button(
        "Uyumlu Değerleri Projeye Aktar",
        type="primary",
        width="stretch"
    ):
        updated_fields = synchronize_project_data(
            project=project,
            field_results=field_results
        )

        if updated_fields:
            updated_names = ", ".join(
                item["label"]
                for item in updated_fields
            )

            st.session_state[
                "system_sync_message"
            ] = (
                "Proje verileri senkronize edildi: "
                f"{updated_names}"
            )

        else:
            st.session_state[
                "system_sync_message"
            ] = (
                "Ana proje verileri zaten güncel. "
                "Değişiklik yapılmadı."
            )

        st.rerun()

    st.divider()

    st.subheader(
        "💾 Test Sonucunu Projeye Kaydet"
    )

    if st.button(
        "Sistem Testi Özetini Kaydet",
        width="stretch"
    ):
        project[
            "system_test_overall_score"
        ] = summary.get(
            "overall_score",
            0
        )

        project[
            "system_test_module_score"
        ] = summary.get(
            "module_score",
            0
        )

        project[
            "system_test_field_score"
        ] = summary.get(
            "field_score",
            0
        )

        project[
            "system_test_conflict_count"
        ] = summary.get(
            "conflict_count",
            0
        )

        project[
            "system_test_status"
        ] = summary.get(
            "overall_status",
            ""
        )

        project[
            "system_test_generated_at"
        ] = audit_result.get(
            "generated_at"
        )

        st.success(
            "Uçtan uca sistem testi özeti "
            "proje verilerine kaydedildi."
        )

    st.caption(
        "Bu test modüller arasındaki veri akışını kontrol eder. "
        "Hesapların mühendislik doğruluğu ayrıca Proje Kontrolü "
        "sayfasında incelenir."
    )