import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core.project_state import get_project
from services.recommender import generate_recommendation
from services.pvgis import (
    get_pvgis_pvcalc,
    get_simple_local_estimate
)


MONTH_NAMES = {
    1: "Ocak",
    2: "Şubat",
    3: "Mart",
    4: "Nisan",
    5: "Mayıs",
    6: "Haziran",
    7: "Temmuz",
    8: "Ağustos",
    9: "Eylül",
    10: "Ekim",
    11: "Kasım",
    12: "Aralık"
}


MONTH_SHORT_NAMES = {
    1: "Oca",
    2: "Şub",
    3: "Mar",
    4: "Nis",
    5: "May",
    6: "Haz",
    7: "Tem",
    8: "Ağu",
    9: "Eyl",
    10: "Eki",
    11: "Kas",
    12: "Ara"
}


def safe_float(value, default=0.0):
    try:
        if value is None:
            return default

        return float(value)

    except (TypeError, ValueError):
        return default


def initialize_solar_chart_state():
    if "solar_monthly_chart_large" not in st.session_state:
        st.session_state["solar_monthly_chart_large"] = False

    if "solar_monthly_chart_revision" not in st.session_state:
        st.session_state["solar_monthly_chart_revision"] = 0


def get_recommended_pv_power(project):
    try:
        recommendation = generate_recommendation(project)

        pv_power = safe_float(
            recommendation.get("actual_pv_kwp"),
            0
        )

        if pv_power > 0:
            return pv_power

    except Exception:
        recommendation = {}

    annual_energy = safe_float(
        project.get("annual_energy"),
        0
    )

    if annual_energy > 0:
        return round(
            annual_energy / 1500,
            2
        )

    return 10.0


def prepare_monthly_dataframe(monthly_data):
    df = pd.DataFrame(monthly_data)

    if df.empty:
        return df

    required_columns = {
        "month": 0,
        "energy_kwh": 0,
        "irradiation_kwh_m2": 0
    }

    for column, default_value in required_columns.items():
        if column not in df.columns:
            df[column] = default_value

    df["month"] = pd.to_numeric(
        df["month"],
        errors="coerce"
    ).fillna(0).astype(int)

    df["energy_kwh"] = pd.to_numeric(
        df["energy_kwh"],
        errors="coerce"
    ).fillna(0.0)

    df["irradiation_kwh_m2"] = pd.to_numeric(
        df["irradiation_kwh_m2"],
        errors="coerce"
    ).fillna(0.0)

    df = df[
        df["month"].between(1, 12)
    ].copy()

    df = df.sort_values(
        "month"
    ).reset_index(drop=True)

    df["Ay"] = df["month"].map(
        MONTH_NAMES
    )

    df["Kısa Ay"] = df["month"].map(
        MONTH_SHORT_NAMES
    )

    return df


def create_monthly_production_chart(
    df,
    chart_height,
    chart_revision
):
    average_energy = safe_float(
        df["energy_kwh"].mean(),
        0
    )

    maximum_energy = safe_float(
        df["energy_kwh"].max(),
        0
    )

    y_axis_maximum = (
        maximum_energy * 1.22
        if maximum_energy > 0
        else 100
    )

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=df["Kısa Ay"],
            y=df["energy_kwh"],
            name="Aylık PV Üretimi",
            customdata=df[
                [
                    "Ay",
                    "irradiation_kwh_m2"
                ]
            ].to_numpy(),
            text=df["energy_kwh"],
            texttemplate="%{text:,.0f}",
            textposition="outside",
            cliponaxis=False,
            marker={
                "color": df["energy_kwh"],
                "colorscale": [
                    [0.0, "#93C5FD"],
                    [0.50, "#3B82F6"],
                    [1.0, "#1D4ED8"]
                ],
                "line": {
                    "color": "#1E3A8A",
                    "width": 0.8
                },
                "colorbar": {
                    "title": {
                        "text": "kWh"
                    },
                    "thickness": 12,
                    "len": 0.65,
                    "x": 1.02
                }
            },
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "PV üretimi: %{y:,.2f} kWh<br>"
                "Panel düzlemi ışınımı: "
                "%{customdata[1]:,.2f} kWh/m²"
                "<extra></extra>"
            )
        )
    )

    fig.add_trace(
        go.Scatter(
            x=df["Kısa Ay"],
            y=[
                average_energy
                for _ in range(len(df))
            ],
            mode="lines",
            name="Aylık Ortalama",
            line={
                "color": "#F59E0B",
                "width": 3,
                "dash": "dash"
            },
            hovertemplate=(
                "Aylık ortalama: "
                "%{y:,.2f} kWh"
                "<extra></extra>"
            )
        )
    )

    fig.update_layout(
        title={
            "text": (
                "<b>Aylık PV Enerji Üretimi</b>"
                "<br>"
                "<sup>Seçilen konum ve sistem parametrelerine göre</sup>"
            ),
            "x": 0.02,
            "xanchor": "left",
            "font": {
                "size": 20,
                "color": "#0F172A"
            }
        },
        height=chart_height,
        autosize=True,
        margin={
            "l": 65,
            "r": 70,
            "t": 95,
            "b": 65
        },
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#F8FAFC",
        hovermode="x unified",
        bargap=0.28,
        font={
            "family": (
                "Arial, Helvetica, sans-serif"
            ),
            "size": 13,
            "color": "#334155"
        },
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1
        },
        uirevision=(
            f"solar-chart-{chart_revision}"
        )
    )

    fig.update_xaxes(
        title_text="Ay",
        showgrid=False,
        showline=True,
        linecolor="#CBD5E1",
        linewidth=1,
        tickfont={
            "size": 12,
            "color": "#334155"
        },
        fixedrange=False
    )

    fig.update_yaxes(
        title_text="Enerji Üretimi (kWh)",
        range=[
            0,
            y_axis_maximum
        ],
        showgrid=True,
        gridcolor="#E2E8F0",
        gridwidth=1,
        zeroline=True,
        zerolinecolor="#94A3B8",
        separatethousands=True,
        fixedrange=False
    )

    return fig


def show_monthly_chart(monthly_data):
    initialize_solar_chart_state()

    if not monthly_data:
        st.warning(
            "Aylık üretim verisi bulunamadı."
        )
        return

    df = prepare_monthly_dataframe(
        monthly_data
    )

    if df.empty:
        st.warning(
            "Gösterilebilecek geçerli aylık üretim verisi bulunamadı."
        )
        return

    st.markdown("#### 📊 Grafik Görünümü")

    control_col1, control_col2, control_col3 = st.columns(
        [1, 1, 2]
    )

    with control_col1:
        large_chart = st.toggle(
            "Grafiği büyüt",
            key="solar_monthly_chart_large",
            help=(
                "Grafiği normal görünümden geniş görünüme geçirir. "
                "Kapatınca eski boyutuna döner."
            )
        )

    with control_col2:
        if st.button(
            "🔄 Görünümü sıfırla",
            width="stretch",
            key="solar_monthly_chart_reset"
        ):
            st.session_state[
                "solar_monthly_chart_revision"
            ] += 1

            st.rerun()

    with control_col3:
        st.caption(
            "Grafiğin sağ üstündeki araçlarla yakınlaştırabilir, "
            "kaydırabilir, eksenleri sıfırlayabilir veya PNG olarak kaydedebilirsin."
        )

    chart_height = (
        720
        if large_chart
        else 460
    )

    chart_revision = st.session_state.get(
        "solar_monthly_chart_revision",
        0
    )

    fig = create_monthly_production_chart(
        df=df,
        chart_height=chart_height,
        chart_revision=chart_revision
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
            "filename": (
                "microgrid_pro_aylik_pv_uretimi"
            ),
            "height": chart_height,
            "width": 1400,
            "scale": 2
        }
    }

    st.plotly_chart(
        fig,
        width="stretch",
        height=chart_height,
        theme=None,
        config=chart_config,
        key="solar_monthly_production_chart"
    )

    annual_total = safe_float(
        df["energy_kwh"].sum(),
        0
    )

    monthly_average = safe_float(
        df["energy_kwh"].mean(),
        0
    )

    best_month_row = df.loc[
        df["energy_kwh"].idxmax()
    ]

    worst_month_row = df.loc[
        df["energy_kwh"].idxmin()
    ]

    metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(
        4
    )

    with metric_col1:
        st.metric(
            "Grafikteki Yıllık Toplam",
            f"{annual_total:,.0f} kWh"
        )

    with metric_col2:
        st.metric(
            "Aylık Ortalama",
            f"{monthly_average:,.0f} kWh"
        )

    with metric_col3:
        st.metric(
            "En Yüksek Üretim",
            (
                f"{best_month_row['Ay']} — "
                f"{best_month_row['energy_kwh']:,.0f} kWh"
            )
        )

    with metric_col4:
        st.metric(
            "En Düşük Üretim",
            (
                f"{worst_month_row['Ay']} — "
                f"{worst_month_row['energy_kwh']:,.0f} kWh"
            )
        )

    with st.expander(
        "📋 Aylık üretim tablosunu göster"
    ):
        table_df = df.copy()

        table_df[
            "Aylık Üretim (kWh)"
        ] = table_df[
            "energy_kwh"
        ].round(2)

        table_df[
            "Işınım (kWh/m²)"
        ] = table_df[
            "irradiation_kwh_m2"
        ].round(2)

        st.dataframe(
            table_df[
                [
                    "Ay",
                    "Aylık Üretim (kWh)",
                    "Işınım (kWh/m²)"
                ]
            ],
            width="stretch",
            hide_index=True
        )


def show_solar():
    project = get_project()

    st.title(
        "☀️ PV Sistemi ve Güneş Üretim Analizi"
    )

    st.write(
        "Bu sayfada seçilen konuma göre PV sisteminin "
        "yıllık ve aylık enerji üretimini hesaplıyoruz."
    )

    st.divider()

    st.subheader(
        "📍 Konum ve Sistem Bilgileri"
    )

    latitude = project.get("latitude")
    longitude = project.get("longitude")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Enlem",
            (
                f"{float(latitude):.6f}"
                if latitude is not None
                else "-"
            )
        )

    with col2:
        st.metric(
            "Boylam",
            (
                f"{float(longitude):.6f}"
                if longitude is not None
                else "-"
            )
        )

    with col3:
        st.metric(
            "Şehir",
            (
                project.get("city", "-")
                if project.get("city")
                else "-"
            )
        )

    if latitude is None or longitude is None:
        st.warning(
            "PVGIS hesabı için önce Harita sayfasından "
            "konum seçmen gerekiyor."
        )

    st.divider()

    st.subheader(
        "⚙️ PV Hesap Parametreleri"
    )

    recommended_pv_kwp = get_recommended_pv_power(
        project
    )

    col1, col2 = st.columns(2)

    with col1:
        pv_power_kwp = st.number_input(
            "PV Kurulu Güç (kWp)",
            min_value=0.1,
            value=float(recommended_pv_kwp),
            step=1.0,
            key="solar_pv_power_input"
        )

        tilt_angle = st.number_input(
            "Panel Eğimi (°)",
            min_value=0,
            max_value=90,
            value=int(
                project.get(
                    "panel_tilt",
                    30
                )
            ),
            step=1,
            key="solar_tilt_input"
        )

    with col2:
        azimuth = st.number_input(
            "Panel Yönü / Azimut (°)",
            min_value=0,
            max_value=360,
            value=int(
                project.get(
                    "panel_azimuth",
                    180
                )
            ),
            step=5,
            help=(
                "180° = Güney, 90° = Doğu, 270° = Batı"
            ),
            key="solar_azimuth_input"
        )

        system_losses = st.number_input(
            "Sistem Kayıpları (%)",
            min_value=0,
            max_value=40,
            value=14,
            step=1,
            key="solar_losses_input"
        )

    st.caption(
        "Panel yönünde 180° güney kabul edilir. "
        "Türkiye için çoğu projede güneye yakın yönler daha verimli olur."
    )

    st.divider()

    col_calc_1, col_calc_2 = st.columns(
        [1, 2]
    )

    with col_calc_1:
        calculate_clicked = st.button(
            "PVGIS ile Üretimi Hesapla",
            type="primary"
        )

    with col_calc_2:
        st.info(
            "PVGIS internet üzerinden çalışır. "
            "Bağlantı olmazsa kaba yerel tahmin seçeneğini kullanabilirsin."
        )

    if calculate_clicked:
        result, error = get_pvgis_pvcalc(
            latitude=latitude,
            longitude=longitude,
            pv_power_kwp=pv_power_kwp,
            tilt_angle=tilt_angle,
            azimuth=azimuth,
            system_losses=system_losses
        )

        if error:
            st.error(error)

        else:
            st.session_state[
                "solar_result"
            ] = result

            project[
                "pv_annual_production"
            ] = result.get(
                "annual_energy_kwh",
                0
            )

            project[
                "pv_power_kwp"
            ] = pv_power_kwp

            st.success(
                "PVGIS üretim hesabı başarıyla alındı."
            )

    if st.button(
        "PVGIS Çalışmazsa Kaba Tahmin Oluştur"
    ):
        result = get_simple_local_estimate(
            pv_power_kwp=pv_power_kwp
        )

        st.session_state[
            "solar_result"
        ] = result

        project[
            "pv_annual_production"
        ] = result.get(
            "annual_energy_kwh",
            0
        )

        project[
            "pv_power_kwp"
        ] = pv_power_kwp

        st.warning(
            "Kaba yerel tahmin oluşturuldu. "
            "Bu sonuç PVGIS kadar detaylı değildir."
        )

    result = st.session_state.get(
        "solar_result"
    )

    if result:
        st.divider()

        st.subheader(
            "📊 Üretim Sonuçları"
        )

        annual_energy = safe_float(
            result.get(
                "annual_energy_kwh"
            ),
            0
        )

        specific_yield = safe_float(
            result.get(
                "specific_yield_kwh_kwp"
            ),
            0
        )

        pv_power = safe_float(
            result.get(
                "pv_power_kwp"
            ),
            0
        )

        monthly_average = (
            annual_energy / 12
            if annual_energy > 0
            else 0
        )

        annual_consumption = safe_float(
            project.get(
                "annual_energy"
            ),
            0
        )

        if annual_consumption > 0:
            coverage_ratio = (
                annual_energy
                / annual_consumption
            ) * 100

        else:
            coverage_ratio = 0

        col1, col2, col3, col4 = st.columns(
            4
        )

        with col1:
            st.metric(
                "Yıllık Üretim",
                f"{annual_energy:,.0f} kWh"
            )

        with col2:
            st.metric(
                "Aylık Ortalama",
                f"{monthly_average:,.0f} kWh"
            )

        with col3:
            st.metric(
                "Özgül Üretim",
                f"{specific_yield:,.0f} kWh/kWp"
            )

        with col4:
            st.metric(
                "Tüketim Karşılama",
                (
                    f"%{coverage_ratio:.1f}"
                    if annual_consumption > 0
                    else "-"
                )
            )

        st.info(
            f"""
**Veri Kaynağı:** {result.get("source", "-")}

**Kurulu Güç:** {pv_power:.2f} kWp

**Panel Eğimi:** {result.get("tilt_angle", "-")}°

**Panel Yönü:** {result.get("azimuth", "-")}°

**Sistem Kayıpları:** %{result.get("system_losses", "-")}
"""
        )

        st.subheader(
            "📅 Aylık PV Üretimi"
        )

        show_monthly_chart(
            result.get(
                "monthly_data",
                []
            )
        )

        if annual_consumption > 0:
            st.subheader(
                "⚖️ Üretim - Tüketim Yorumu"
            )

            if coverage_ratio >= 100:
                st.success(
                    "Bu PV sistem yıllık tüketimin tamamını "
                    "teorik olarak karşılayabilecek seviyede görünüyor."
                )

            elif coverage_ratio >= 70:
                st.info(
                    "Bu PV sistem yıllık tüketimin büyük kısmını "
                    "karşılayabilir. Batarya veya şebeke desteğiyle "
                    "iyi bir mikroşebeke adayıdır."
                )

            elif coverage_ratio >= 40:
                st.warning(
                    "Bu PV sistem tüketimin bir bölümünü karşılar. "
                    "Daha yüksek PV gücü veya enerji verimliliği düşünülmelidir."
                )

            else:
                st.error(
                    "PV üretimi tüketimin düşük bir kısmını karşılıyor. "
                    "Sistem gücü artırılmalı veya tüketim profili "
                    "yeniden incelenmelidir."
                )

    else:
        st.warning(
            "Henüz üretim hesabı yapılmadı."
        )