from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from core.project_state import get_project
from services.project_validator import validate_project
from utils.chart_tools import render_professional_chart


STATUS_LABELS = {
    "error": "Kritik",
    "warning": "Uyarı",
    "info": "Bilgi",
    "success": "Başarılı"
}


STATUS_ICONS = {
    "error": "❌",
    "warning": "⚠️",
    "info": "ℹ️",
    "success": "✅"
}


STATUS_ORDER = {
    "error": 0,
    "warning": 1,
    "info": 2,
    "success": 3
}


def create_validation_chart(
    summary
):
    labels = [
        "Başarılı",
        "Bilgi",
        "Uyarı",
        "Kritik"
    ]

    values = [
        summary.get(
            "success_count",
            0
        ),
        summary.get(
            "info_count",
            0
        ),
        summary.get(
            "warning_count",
            0
        ),
        summary.get(
            "error_count",
            0
        )
    ]

    colors = [
        "#16A34A",
        "#2563EB",
        "#F59E0B",
        "#DC2626"
    ]

    figure = go.Figure()

    figure.add_trace(
        go.Bar(
            x=labels,
            y=values,
            marker={
                "color": colors,
                "line": {
                    "color": "#475569",
                    "width": 0.7
                }
            },
            text=values,
            texttemplate="%{text}",
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Kontrol sayısı: %{y}"
                "<extra></extra>"
            )
        )
    )

    figure.update_layout(
        title={
            "text": (
                "<b>Proje Kontrol Sonuçları</b>"
                "<br>"
                "<sup>"
                "Teknik ve ekonomik ön kontrollerin "
                "durum dağılımı"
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
        bargap=0.42,
        margin={
            "l": 65,
            "r": 35,
            "t": 105,
            "b": 70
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
        title_text="Kontrol Durumu",
        showgrid=False,
        showline=True,
        linecolor="#CBD5E1",
        fixedrange=False
    )

    figure.update_yaxes(
        title_text="Kontrol Sayısı",
        showgrid=True,
        gridcolor="#E2E8F0",
        rangemode="tozero",
        dtick=1,
        fixedrange=False
    )

    return figure


def show_status_message(
    check
):
    status = check.get(
        "status",
        "info"
    )

    message = check.get(
        "message",
        ""
    )

    if status == "error":
        st.error(
            message
        )

    elif status == "warning":
        st.warning(
            message
        )

    elif status == "success":
        st.success(
            message
        )

    else:
        st.info(
            message
        )


def show_validation():
    project = get_project()

    st.title(
        "🛡️ Akıllı Proje Kontrolü"
    )

    st.write(
        "Proje verilerindeki eksiklikleri, teknik "
        "tutarsızlıkları ve ön fizibilite risklerini "
        "tek ekranda kontrol et."
    )

    st.warning(
        "Bu modül otomatik bir ön kontrol aracıdır. "
        "Nihai mühendislik onayı veya mevzuat uygunluk "
        "kontrolü yerine geçmez."
    )

    st.divider()

    control_col1, control_col2 = st.columns(
        [1, 2]
    )

    with control_col1:
        refresh_clicked = st.button(
            "🔄 Kontrolleri Yenile",
            type="primary",
            width="stretch"
        )

    with control_col2:
        st.info(
            "Kontroller aktif proje, PV, batarya, şebeke, "
            "simülasyon ve ekonomik analiz verilerinden "
            "otomatik olarak oluşturulur."
        )

    if (
        refresh_clicked
        or "validation_result"
        not in st.session_state
    ):
        st.session_state[
            "validation_result"
        ] = validate_project(
            project=project,
            session_state=st.session_state
        )

    result = st.session_state.get(
        "validation_result",
        {}
    )

    summary = result.get(
        "summary",
        {}
    )

    checks = result.get(
        "checks",
        []
    )

    st.divider()

    st.subheader(
        "📊 Kontrol Özeti"
    )

    metric_col1, metric_col2, metric_col3, metric_col4 = (
        st.columns(4)
    )

    with metric_col1:
        st.metric(
            "Hazırlık Puanı",
            (
                f"%{summary.get('readiness_score', 0):.1f}"
            )
        )

    with metric_col2:
        st.metric(
            "Başarılı",
            summary.get(
                "success_count",
                0
            )
        )

    with metric_col3:
        st.metric(
            "Uyarı",
            summary.get(
                "warning_count",
                0
            )
        )

    with metric_col4:
        st.metric(
            "Kritik",
            summary.get(
                "error_count",
                0
            )
        )

    readiness_score = float(
        summary.get(
            "readiness_score",
            0
        )
    )

    st.progress(
        min(
            1.0,
            max(
                0.0,
                readiness_score / 100
            )
        ),
        text=(
            f"Proje ön kontrol hazırlık puanı: "
            f"%{readiness_score:.1f}"
        )
    )

    error_count = summary.get(
        "error_count",
        0
    )

    warning_count = summary.get(
        "warning_count",
        0
    )

    if error_count > 0:
        st.error(
            "Projede rapor veya uygulama öncesinde "
            "incelenmesi gereken kritik kontroller bulunuyor."
        )

    elif warning_count > 0:
        st.warning(
            "Kritik hata bulunmuyor ancak bazı değerlerin "
            "iyileştirilmesi veya doğrulanması öneriliyor."
        )

    else:
        st.success(
            "Otomatik ön kontrollerde kritik veya uyarı "
            "seviyesinde sorun bulunmadı."
        )

    validation_figure = create_validation_chart(
        summary
    )

    render_professional_chart(
        figure=validation_figure,
        chart_key=(
            "project_validation_summary_chart"
        ),
        filename=(
            "microgrid_pro_proje_kontrol_sonuclari"
        ),
        normal_height=450,
        large_height=720,
        help_text=(
            "Grafik başarılı, bilgi, uyarı ve kritik "
            "seviyedeki kontrol sayılarını gösterir."
        )
    )

    st.divider()

    st.subheader(
        "🔍 Ayrıntılı Kontroller"
    )

    filter_options = [
        "Tümü",
        "Kritik",
        "Uyarı",
        "Bilgi",
        "Başarılı"
    ]

    selected_filter = st.selectbox(
        "Gösterilecek kontrol durumu",
        options=filter_options
    )

    reverse_labels = {
        label: status
        for status, label in STATUS_LABELS.items()
    }

    sorted_checks = sorted(
        checks,
        key=lambda item: (
            STATUS_ORDER.get(
                item.get(
                    "status",
                    "info"
                ),
                9
            ),
            item.get(
                "category",
                ""
            ),
            item.get(
                "title",
                ""
            )
        )
    )

    visible_checks = []

    for check in sorted_checks:
        if selected_filter == "Tümü":
            visible_checks.append(
                check
            )

        elif check.get(
            "status"
        ) == reverse_labels.get(
            selected_filter
        ):
            visible_checks.append(
                check
            )

    if not visible_checks:
        st.info(
            "Seçilen durumda gösterilecek kontrol bulunmuyor."
        )

    for check in visible_checks:
        status = check.get(
            "status",
            "info"
        )

        icon = STATUS_ICONS.get(
            status,
            "ℹ️"
        )

        status_label = STATUS_LABELS.get(
            status,
            "Bilgi"
        )

        category = check.get(
            "category",
            "Genel"
        )

        title = check.get(
            "title",
            "Kontrol"
        )

        expander_title = (
            f"{icon} [{status_label}] "
            f"{category} — {title}"
        )

        with st.expander(
            expander_title,
            expanded=(
                status in [
                    "error",
                    "warning"
                ]
            )
        ):
            show_status_message(
                check
            )

            value_text = check.get(
                "value_text",
                ""
            )

            if value_text:
                st.markdown(
                    f"**Kontrol değeri:** {value_text}"
                )

            recommendation = check.get(
                "recommendation",
                ""
            )

            if recommendation:
                st.markdown(
                    f"**Öneri:** {recommendation}"
                )

    st.divider()

    st.subheader(
        "💾 Kontrol Sonucunu Projeye Kaydet"
    )

    if st.button(
        "Proje Kontrol Sonucunu Kaydet",
        type="primary",
        width="stretch"
    ):
        project[
            "validation_readiness_score"
        ] = summary.get(
            "readiness_score",
            0
        )

        project[
            "validation_success_count"
        ] = summary.get(
            "success_count",
            0
        )

        project[
            "validation_warning_count"
        ] = summary.get(
            "warning_count",
            0
        )

        project[
            "validation_error_count"
        ] = summary.get(
            "error_count",
            0
        )

        project[
            "validation_overall_status"
        ] = summary.get(
            "overall_status",
            ""
        )

        project[
            "validation_generated_at"
        ] = result.get(
            "generated_at"
        )

        st.success(
            "Proje kontrol özeti proje verilerine kaydedildi."
        )

    st.caption(
        "Kontrol eşikleri genel ön tasarım kontrolleridir. "
        "Üretici sınırları, saha koşulları, standartlar ve "
        "yerel mevzuat ayrıca doğrulanmalıdır."
    )