import streamlit as st


def initialize_chart_state(chart_key):
    large_state_key = f"{chart_key}_large"
    revision_state_key = f"{chart_key}_revision"

    if large_state_key not in st.session_state:
        st.session_state[large_state_key] = False

    if revision_state_key not in st.session_state:
        st.session_state[revision_state_key] = 0

    return large_state_key, revision_state_key


def render_professional_chart(
    figure,
    chart_key,
    filename,
    normal_height=460,
    large_height=720,
    help_text=None
):
    """
    Plotly grafiklerini ortak ve profesyonel bir görünümle gösterir.

    Özellikler:
    - Sabit normal yükseklik
    - Kullanıcı kontrollü büyütme
    - Eski boyuta geri dönme
    - Yakınlaştırmayı sıfırlama
    - PNG kaydetme
    - Plotly araç çubuğu
    """

    large_state_key, revision_state_key = initialize_chart_state(
        chart_key
    )

    control_col1, control_col2, control_col3 = st.columns(
        [1, 1, 2]
    )

    with control_col1:
        large_chart = st.toggle(
            "Grafiği büyüt",
            key=large_state_key,
            help=(
                "Grafiği geniş görünüme geçirir. "
                "Seçeneği kapattığında normal boyutuna döner."
            )
        )

    with control_col2:
        if st.button(
            "🔄 Görünümü sıfırla",
            key=f"{chart_key}_reset_button",
            width="stretch"
        ):
            st.session_state[revision_state_key] += 1
            st.rerun()

    with control_col3:
        st.caption(
            help_text
            or (
                "Grafiğin sağ üstündeki araçlarla yakınlaştırabilir, "
                "kaydırabilir, görünümü sıfırlayabilir veya PNG kaydedebilirsin."
            )
        )

    chart_height = (
        large_height
        if large_chart
        else normal_height
    )

    chart_revision = st.session_state[
        revision_state_key
    ]

    figure.update_layout(
        height=chart_height,
        autosize=True,
        uirevision=f"{chart_key}-{chart_revision}"
    )

    chart_config = {
        "displayModeBar": True,
        "displaylogo": False,
        "responsive": True,
        "scrollZoom": False,
        "doubleClick": "reset",
        "modeBarButtonsToRemove": [
            "select2d",
            "lasso2d"
        ],
        "toImageButtonOptions": {
            "format": "png",
            "filename": filename,
            "height": chart_height,
            "width": 1400,
            "scale": 2
        }
    }

    st.plotly_chart(
        figure,
        width="stretch",
        theme=None,
        config=chart_config,
        key=f"{chart_key}_plot"
    )