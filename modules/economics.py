import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core.project_state import get_project
from services.economics_analysis import (
    safe_float,
    suggest_cost_assumptions,
    calculate_investment,
    calculate_economic_analysis
)
from utils.chart_tools import render_professional_chart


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


def get_available_pv_power(project):
    possible_values = [
        project.get("pv_power_kwp"),
        project.get("actual_pv_kwp"),
        project.get("recommended_pv_kwp")
    ]

    solar_result = st.session_state.get(
        "solar_result",
        {}
    )

    possible_values.append(
        solar_result.get("pv_power_kwp")
    )

    for value in possible_values:
        number = safe_float(value, 0)

        if number > 0:
            return number

    annual_production = get_available_pv_production(
        project
    )

    if annual_production > 0:
        return annual_production / 1500

    return 10.0


def get_available_battery_capacity(project):
    project_value = safe_float(
        project.get("battery_capacity"),
        0
    )

    if project_value > 0:
        return project_value

    battery_result = st.session_state.get(
        "battery_result",
        {}
    )

    return safe_float(
        battery_result.get(
            "installed_capacity_kwh"
        ),
        0
    )


def get_available_annual_savings(project):
    project_value = safe_float(
        project.get("annual_energy_savings"),
        0
    )

    if project_value > 0:
        return (
            project_value,
            "Şebeke sayfasına kaydedilen yıllık tasarruf kullanıldı."
        )

    grid_result = st.session_state.get(
        "grid_result",
        {}
    )

    grid_savings = safe_float(
        grid_result.get("annual_savings"),
        0
    )

    if grid_savings > 0:
        return (
            grid_savings,
            "Şebeke analizindeki yıllık tasarruf kullanıldı."
        )

    annual_pv_production = get_available_pv_production(
        project
    )

    day_price = safe_float(
        project.get("day_price"),
        0
    )

    if annual_pv_production > 0 and day_price > 0:
        estimated_savings = (
            annual_pv_production
            * day_price
            * 0.70
        )

        return (
            estimated_savings,
            (
                "Şebeke analizi bulunamadığı için PV üretiminin "
                "%70 öz tüketildiği varsayılarak yaklaşık tasarruf hesaplandı."
            )
        )

    return (
        0.0,
        (
            "Yıllık tasarruf bilgisi bulunamadı. "
            "Değeri elle girebilirsin."
        )
    )


def build_automatic_values(project):
    pv_power_kwp = get_available_pv_power(
        project
    )

    battery_capacity_kwh = get_available_battery_capacity(
        project
    )

    annual_savings, savings_note = get_available_annual_savings(
        project
    )

    assumptions = suggest_cost_assumptions(
        pv_power_kwp=pv_power_kwp,
        battery_capacity_kwh=battery_capacity_kwh
    )

    return {
        "pv_power_kwp": pv_power_kwp,
        "battery_capacity_kwh": battery_capacity_kwh,
        "annual_savings": annual_savings,
        "pv_unit_cost": assumptions["pv_unit_cost"],
        "battery_unit_cost": assumptions["battery_unit_cost"],
        "ems_fixed_cost": assumptions["ems_fixed_cost"],
        "contingency_percent": assumptions["contingency_percent"],
        "annual_om_percent": assumptions["annual_om_percent"],
        "pv_degradation_percent": assumptions[
            "pv_degradation_percent"
        ],
        "battery_replacement_year": assumptions[
            "battery_replacement_year"
        ],
        "battery_replacement_ratio_percent": assumptions[
            "battery_replacement_ratio_percent"
        ],
        "inflation_percent": safe_float(
            project.get("inflation"),
            30
        ),
        "discount_rate_percent": safe_float(
            project.get("discount_rate"),
            20
        ),
        "electricity_increase_percent": safe_float(
            project.get("electricity_increase"),
            25
        ),
        "analysis_years": int(
            safe_float(
                project.get("analysis_year"),
                25
            )
        ),
        "note": savings_note
    }


def apply_automatic_values(project):
    values = build_automatic_values(
        project
    )

    st.session_state["eco_pv_power_input"] = float(
        values["pv_power_kwp"]
    )

    st.session_state["eco_battery_capacity_input"] = float(
        values["battery_capacity_kwh"]
    )

    st.session_state["eco_annual_savings_input"] = float(
        values["annual_savings"]
    )

    st.session_state["eco_pv_unit_cost_input"] = float(
        values["pv_unit_cost"]
    )

    st.session_state["eco_battery_unit_cost_input"] = float(
        values["battery_unit_cost"]
    )

    st.session_state["eco_ems_cost_input"] = float(
        values["ems_fixed_cost"]
    )

    st.session_state["eco_contingency_input"] = float(
        values["contingency_percent"]
    )

    st.session_state["eco_om_input"] = float(
        values["annual_om_percent"]
    )

    st.session_state["eco_inflation_input"] = float(
        values["inflation_percent"]
    )

    st.session_state["eco_discount_input"] = float(
        values["discount_rate_percent"]
    )

    st.session_state["eco_electricity_increase_input"] = float(
        values["electricity_increase_percent"]
    )

    st.session_state["eco_analysis_year_input"] = int(
        values["analysis_years"]
    )

    st.session_state["eco_pv_degradation_input"] = float(
        values["pv_degradation_percent"]
    )

    st.session_state[
        "eco_battery_replacement_year_input"
    ] = int(
        values["battery_replacement_year"]
    )

    st.session_state[
        "eco_battery_replacement_ratio_input"
    ] = float(
        values["battery_replacement_ratio_percent"]
    )

    st.session_state["eco_assistant_note"] = values[
        "note"
    ]


def initialize_economic_form(project):
    if st.session_state.get(
        "economic_form_initialized"
    ):
        return

    apply_automatic_values(
        project
    )

    st.session_state[
        "economic_form_initialized"
    ] = True


def format_payback(value):
    if value is None:
        return "Gerçekleşmiyor"

    return f"{value:.2f} yıl"


def create_cash_flow_chart(cash_flow_df):
    figure = go.Figure()

    figure.add_trace(
        go.Bar(
            x=cash_flow_df["year"],
            y=cash_flow_df["net_cash_flow"],
            name="Yıllık Net Nakit Akışı",
            marker={
                "color": cash_flow_df["net_cash_flow"],
                "colorscale": [
                    [0.0, "#EF4444"],
                    [0.48, "#FCA5A5"],
                    [0.52, "#86EFAC"],
                    [1.0, "#16A34A"]
                ],
                "line": {
                    "color": "#475569",
                    "width": 0.6
                }
            },
            customdata=cash_flow_df[
                [
                    "gross_savings",
                    "om_cost",
                    "battery_replacement_cost"
                ]
            ].to_numpy(),
            hovertemplate=(
                "<b>%{x}. Yıl</b><br>"
                "Net nakit akışı: %{y:,.2f} TL<br>"
                "Brüt tasarruf: %{customdata[0]:,.2f} TL<br>"
                "Bakım gideri: %{customdata[1]:,.2f} TL<br>"
                "Batarya yenileme: %{customdata[2]:,.2f} TL"
                "<extra></extra>"
            )
        )
    )

    figure.add_trace(
        go.Scatter(
            x=cash_flow_df["year"],
            y=cash_flow_df["cumulative_cash_flow"],
            mode="lines+markers",
            name="Kümülatif Nakit Akışı",
            line={
                "color": "#2563EB",
                "width": 3
            },
            marker={
                "size": 7,
                "color": "#1D4ED8",
                "line": {
                    "color": "#FFFFFF",
                    "width": 1
                }
            },
            hovertemplate=(
                "<b>%{x}. Yıl</b><br>"
                "Kümülatif nakit akışı: %{y:,.2f} TL"
                "<extra></extra>"
            )
        )
    )

    figure.add_trace(
        go.Scatter(
            x=cash_flow_df["year"],
            y=cash_flow_df[
                "discounted_cumulative_cash_flow"
            ],
            mode="lines+markers",
            name="İskontolu Kümülatif Nakit Akışı",
            line={
                "color": "#F59E0B",
                "width": 3,
                "dash": "dash"
            },
            marker={
                "size": 6,
                "color": "#F59E0B"
            },
            hovertemplate=(
                "<b>%{x}. Yıl</b><br>"
                "İskontolu kümülatif değer: %{y:,.2f} TL"
                "<extra></extra>"
            )
        )
    )

    figure.add_hline(
        y=0,
        line_width=2,
        line_dash="dot",
        line_color="#0F172A",
        annotation_text="Başabaş Noktası",
        annotation_position="top left"
    )

    figure.update_layout(
        title={
            "text": (
                "<b>Yıllık ve Kümülatif Nakit Akışı</b>"
                "<br>"
                "<sup>Yatırımın analiz dönemi içerisindeki ekonomik gelişimi</sup>"
            ),
            "x": 0.02,
            "xanchor": "left",
            "font": {
                "size": 20,
                "color": "#0F172A"
            }
        },
        margin={
            "l": 75,
            "r": 35,
            "t": 105,
            "b": 70
        },
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#F8FAFC",
        hovermode="x unified",
        bargap=0.35,
        font={
            "family": "Arial, Helvetica, sans-serif",
            "size": 13,
            "color": "#334155"
        },
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1
        }
    )

    figure.update_xaxes(
        title_text="Analiz Yılı",
        showgrid=False,
        showline=True,
        linecolor="#CBD5E1",
        tickmode="linear",
        dtick=1,
        fixedrange=False
    )

    figure.update_yaxes(
        title_text="Nakit Akışı (TL)",
        showgrid=True,
        gridcolor="#E2E8F0",
        zeroline=False,
        separatethousands=True,
        fixedrange=False
    )

    return figure


def show_economics():
    project = get_project()

    initialize_economic_form(
        project
    )

    st.title("💰 Ekonomik Analiz ve Fizibilite")

    st.write(
        "PV, batarya ve şebeke analizi sonuçlarını kullanarak "
        "yatırım maliyetini ve uzun dönem nakit akışını hesapla."
    )

    st.divider()

    st.subheader("🧠 Akıllı Ekonomi Asistanı")

    col1, col2 = st.columns([1, 2])

    with col1:
        if st.button(
            "Proje Verilerinden Otomatik Doldur",
            type="primary",
            width="stretch"
        ):
            apply_automatic_values(
                project
            )

            st.rerun()

    with col2:
        st.info(
            "Sistem PV gücünü, batarya kapasitesini ve şebeke "
            "analizindeki yıllık tasarrufu otomatik olarak kullanır."
        )

    assistant_note = st.session_state.get(
        "eco_assistant_note"
    )

    if assistant_note:
        st.success(
            f"🤖 {assistant_note}"
        )

    st.warning(
        "Birim maliyetler örnek başlangıç varsayımlarıdır. "
        "Gerçek projede güncel tedarikçi teklifleriyle değiştirilmelidir."
    )

    st.divider()

    st.subheader("⚡ Sistem ve Tasarruf Bilgileri")

    col1, col2, col3 = st.columns(3)

    with col1:
        pv_power_kwp = st.number_input(
            "PV Kurulu Gücü (kWp)",
            min_value=0.0,
            step=1.0,
            key="eco_pv_power_input"
        )

    with col2:
        battery_capacity_kwh = st.number_input(
            "Batarya Kapasitesi (kWh)",
            min_value=0.0,
            step=1.0,
            key="eco_battery_capacity_input"
        )

    with col3:
        annual_savings = st.number_input(
            "İlk Yıl Enerji Tasarrufu (TL/yıl)",
            min_value=0.0,
            step=1000.0,
            key="eco_annual_savings_input"
        )

    st.divider()

    st.subheader("🏗️ Yatırım Maliyeti Varsayımları")

    col1, col2 = st.columns(2)

    with col1:
        pv_unit_cost = st.number_input(
            "PV Anahtar Teslim Birim Maliyeti (TL/kWp)",
            min_value=0.0,
            step=1000.0,
            key="eco_pv_unit_cost_input"
        )

        battery_unit_cost = st.number_input(
            "Batarya Birim Maliyeti (TL/kWh)",
            min_value=0.0,
            step=1000.0,
            key="eco_battery_unit_cost_input"
        )

    with col2:
        ems_fixed_cost = st.number_input(
            "EMS, Otomasyon ve Projelendirme Gideri (TL)",
            min_value=0.0,
            step=10000.0,
            key="eco_ems_cost_input"
        )

        contingency_percent = st.number_input(
            "Diğer Giderler ve Güvenlik Payı (%)",
            min_value=0.0,
            max_value=100.0,
            step=1.0,
            key="eco_contingency_input"
        )

    investment = calculate_investment(
        pv_power_kwp=pv_power_kwp,
        battery_capacity_kwh=battery_capacity_kwh,
        pv_unit_cost=pv_unit_cost,
        battery_unit_cost=battery_unit_cost,
        ems_fixed_cost=ems_fixed_cost,
        contingency_percent=contingency_percent
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "PV Yatırımı",
            f"{investment['pv_investment']:,.0f} TL"
        )

    with col2:
        st.metric(
            "Batarya Yatırımı",
            f"{investment['battery_investment']:,.0f} TL"
        )

    with col3:
        st.metric(
            "Ek Giderler",
            f"{investment['contingency_cost']:,.0f} TL"
        )

    with col4:
        st.metric(
            "Toplam Yatırım",
            f"{investment['total_investment']:,.0f} TL"
        )

    st.divider()

    st.subheader("📈 Uzun Dönem Ekonomik Parametreler")

    col1, col2, col3 = st.columns(3)

    with col1:
        annual_om_percent = st.number_input(
            "Yıllık İşletme ve Bakım Gideri (%)",
            min_value=0.0,
            max_value=20.0,
            step=0.1,
            key="eco_om_input"
        )

        inflation_percent = st.number_input(
            "Yıllık Enflasyon Varsayımı (%)",
            min_value=0.0,
            max_value=200.0,
            step=1.0,
            key="eco_inflation_input"
        )

    with col2:
        discount_rate_percent = st.number_input(
            "İskonto Oranı (%)",
            min_value=0.0,
            max_value=200.0,
            step=1.0,
            key="eco_discount_input"
        )

        electricity_increase_percent = st.number_input(
            "Elektrik Fiyat Artışı (%)",
            min_value=0.0,
            max_value=200.0,
            step=1.0,
            key="eco_electricity_increase_input"
        )

    with col3:
        analysis_years = st.number_input(
            "Analiz Süresi (yıl)",
            min_value=1,
            max_value=50,
            step=1,
            key="eco_analysis_year_input"
        )

        pv_degradation_percent = st.number_input(
            "Yıllık PV Üretim Kaybı (%)",
            min_value=0.0,
            max_value=10.0,
            step=0.1,
            key="eco_pv_degradation_input"
        )

    st.divider()

    st.subheader("🔋 Batarya Yenileme Varsayımı")

    col1, col2 = st.columns(2)

    with col1:
        battery_replacement_year = st.number_input(
            "Batarya Yenileme Yılı",
            min_value=0,
            max_value=50,
            step=1,
            key="eco_battery_replacement_year_input"
        )

    with col2:
        battery_replacement_ratio = st.number_input(
            "Yenileme Maliyeti Oranı (%)",
            min_value=0.0,
            max_value=100.0,
            step=5.0,
            key="eco_battery_replacement_ratio_input"
        )

    result, error = calculate_economic_analysis(
        total_investment=investment["total_investment"],
        battery_investment=investment["battery_investment"],
        annual_savings=annual_savings,
        annual_om_percent=annual_om_percent,
        inflation_percent=inflation_percent,
        discount_rate_percent=discount_rate_percent,
        electricity_increase_percent=electricity_increase_percent,
        analysis_years=analysis_years,
        pv_degradation_percent=pv_degradation_percent,
        battery_replacement_year=battery_replacement_year,
        battery_replacement_ratio_percent=battery_replacement_ratio
    )

    st.divider()

    st.subheader("📊 Fizibilite Sonuçları")

    if error:
        st.error(error)
        return

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric(
            "Basit Geri Ödeme",
            format_payback(
                result["simple_payback_year"]
            )
        )

    with col2:
        st.metric(
            "İskontolu Geri Ödeme",
            format_payback(
                result["discounted_payback_year"]
            )
        )

    with col3:
        st.metric(
            "Net Bugünkü Değer",
            f"{result['npv']:,.0f} TL"
        )

    with col4:
        irr_value = result.get(
            "irr_percent"
        )

        st.metric(
            "İç Verim Oranı",
            (
                f"%{irr_value:.2f}"
                if irr_value is not None
                else "Hesaplanamadı"
            )
        )

    with col5:
        st.metric(
            "Toplam ROI",
            f"%{result['roi_percent']:.1f}"
        )

    if result["npv"] > 0:
        st.success(
            "NPV pozitif. Seçilen varsayımlara göre yatırım "
            "ekonomik açıdan uygulanabilir görünüyor."
        )

    elif result["npv"] == 0:
        st.info(
            "NPV yaklaşık sıfır. Yatırım başabaş seviyesinde görünüyor."
        )

    else:
        st.warning(
            "NPV negatif. Maliyet, tasarruf veya finansal "
            "varsayımların yeniden değerlendirilmesi gerekir."
        )

    st.info(
        f"""
**İlk yıl tahmini net fayda:**  
{result["first_year_net_benefit"]:,.2f} TL

**Analiz dönemi net kazancı:**  
{result["lifetime_net_profit"]:,.2f} TL

**Karlılık endeksi:**  
{result["profitability_index"]:.3f}
"""
    )

    st.subheader("📉 Yıllık Nakit Akışı")

    cash_flow_df = pd.DataFrame(
        result["cash_flow_rows"]
    )

    cash_flow_figure = create_cash_flow_chart(
        cash_flow_df
    )

    render_professional_chart(
        figure=cash_flow_figure,
        chart_key="economic_cash_flow_chart",
        filename="microgrid_pro_ekonomik_nakit_akisi",
        normal_height=480,
        large_height=760,
        help_text=(
            "Grafikte yıllık net nakit akışı, kümülatif nakit akışı "
            "ve iskonto edilmiş kümülatif değer birlikte gösterilir."
        )
    )

    with st.expander(
        "📋 Detaylı yıllık nakit akışı tablosunu göster"
    ):
        table_df = cash_flow_df.rename(
            columns={
                "year": "Yıl",
                "gross_savings": "Brüt Tasarruf",
                "om_cost": "Bakım Gideri",
                "battery_replacement_cost": (
                    "Batarya Yenileme Gideri"
                ),
                "net_cash_flow": "Net Nakit Akışı",
                "discounted_cash_flow": (
                    "İskontolu Nakit Akışı"
                ),
                "cumulative_cash_flow": (
                    "Kümülatif Nakit Akışı"
                ),
                "discounted_cumulative_cash_flow": (
                    "İskontolu Kümülatif Nakit Akışı"
                )
            }
        )

        money_columns = [
            column
            for column in table_df.columns
            if column != "Yıl"
        ]

        table_df[money_columns] = table_df[
            money_columns
        ].round(2)

        st.dataframe(
            table_df,
            width="stretch",
            hide_index=True
        )

    st.divider()

    st.subheader("💾 Projeye Kaydet")

    if st.button(
        "Ekonomik Analizi Projeye Kaydet",
        type="primary"
    ):
        project["pv_power_kwp"] = pv_power_kwp
        project["battery_capacity"] = battery_capacity_kwh
        project["annual_energy_savings"] = annual_savings
        project["pv_unit_cost"] = pv_unit_cost
        project["battery_unit_cost"] = battery_unit_cost
        project["ems_fixed_cost"] = ems_fixed_cost
        project["contingency_percent"] = contingency_percent

        project["total_investment"] = investment[
            "total_investment"
        ]

        project["annual_om_percent"] = annual_om_percent
        project["inflation"] = inflation_percent
        project["discount_rate"] = discount_rate_percent

        project["electricity_increase"] = (
            electricity_increase_percent
        )

        project["analysis_year"] = analysis_years

        project["pv_degradation_percent"] = (
            pv_degradation_percent
        )

        project["battery_replacement_year"] = (
            battery_replacement_year
        )

        project[
            "battery_replacement_ratio_percent"
        ] = battery_replacement_ratio

        project["simple_payback_year"] = result[
            "simple_payback_year"
        ]

        project["discounted_payback_year"] = result[
            "discounted_payback_year"
        ]

        project["economic_npv"] = result["npv"]
        project["economic_irr_percent"] = result["irr_percent"]
        project["economic_roi_percent"] = result["roi_percent"]

        project["lifetime_net_profit"] = result[
            "lifetime_net_profit"
        ]

        st.session_state["economics_result"] = result

        st.success(
            "Ekonomik analiz proje verilerine başarıyla kaydedildi."
        )

    st.caption(
        "Not: Bu modül ön fizibilite amacıyla hazırlanmıştır. "
        "Gerçek yatırım kararında güncel teklifler, vergiler, finansman "
        "koşulları ve mevzuat ayrıca değerlendirilmelidir."
    )