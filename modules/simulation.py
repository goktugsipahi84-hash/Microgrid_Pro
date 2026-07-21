from __future__ import annotations

from datetime import datetime

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core.project_state import get_project
from services.simulation_engine import (
    detect_simulation_profile,
    get_profile_names,
    safe_float,
    simulate_daily_energy_flow
)
from utils.chart_tools import render_professional_chart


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


def first_positive(*values):
    for value in values:
        number = safe_float(
            value,
            0
        )

        if number > 0:
            return number

    return 0.0


def get_automatic_values(project):
    solar_result = st.session_state.get(
        "solar_result",
        {}
    )

    battery_result = st.session_state.get(
        "battery_result",
        {}
    )

    annual_consumption = first_positive(
        project.get("annual_energy"),
        (
            safe_float(
                project.get(
                    "daily_energy"
                ),
                0
            ) * 365
        )
    )

    annual_pv_production = first_positive(
        project.get(
            "pv_annual_production"
        ),
        solar_result.get(
            "annual_energy_kwh"
        )
    )

    battery_capacity = first_positive(
        project.get(
            "battery_capacity"
        ),
        battery_result.get(
            "installed_capacity_kwh"
        )
    )

    battery_power = first_positive(
        project.get(
            "battery_power_kw"
        ),
        battery_result.get(
            "installed_power_kw"
        )
    )

    if (
        battery_capacity > 0
        and battery_power <= 0
    ):
        battery_power = max(
            1.0,
            battery_capacity / 2
        )

    minimum_soc = safe_float(
        project.get(
            "battery_soc_min"
        ),
        20
    )

    maximum_soc = safe_float(
        project.get(
            "battery_soc_max"
        ),
        100
    )

    efficiency = safe_float(
        project.get(
            "battery_efficiency"
        ),
        95
    )

    return {
        "profile": detect_simulation_profile(
            project
        ),
        "month": datetime.now().month,
        "annual_consumption": (
            annual_consumption
        ),
        "annual_pv_production": (
            annual_pv_production
        ),
        "battery_capacity": (
            battery_capacity
        ),
        "battery_power": (
            battery_power
        ),
        "minimum_soc": (
            minimum_soc
        ),
        "maximum_soc": (
            maximum_soc
        ),
        "initial_soc": max(
            minimum_soc,
            min(
                maximum_soc,
                50
            )
        ),
        "efficiency": (
            efficiency
        ),
        "grid_available": True,
        "grid_export_allowed": True
    }


def apply_automatic_values(project):
    values = get_automatic_values(
        project
    )

    st.session_state[
        "sim_profile_input"
    ] = values["profile"]

    st.session_state[
        "sim_month_input"
    ] = values["month"]

    st.session_state[
        "sim_annual_consumption_input"
    ] = float(
        values["annual_consumption"]
    )

    st.session_state[
        "sim_annual_pv_input"
    ] = float(
        values["annual_pv_production"]
    )

    st.session_state[
        "sim_battery_capacity_input"
    ] = float(
        values["battery_capacity"]
    )

    st.session_state[
        "sim_battery_power_input"
    ] = float(
        values["battery_power"]
    )

    st.session_state[
        "sim_min_soc_input"
    ] = float(
        values["minimum_soc"]
    )

    st.session_state[
        "sim_max_soc_input"
    ] = float(
        values["maximum_soc"]
    )

    st.session_state[
        "sim_initial_soc_input"
    ] = float(
        values["initial_soc"]
    )

    st.session_state[
        "sim_efficiency_input"
    ] = float(
        values["efficiency"]
    )

    st.session_state[
        "sim_grid_available_input"
    ] = bool(
        values["grid_available"]
    )

    st.session_state[
        "sim_grid_export_input"
    ] = bool(
        values["grid_export_allowed"]
    )

    st.session_state[
        "simulation_assistant_note"
    ] = (
        "Proje, PVGIS ve batarya verileri kullanılarak "
        "simülasyon alanları otomatik dolduruldu."
    )


def initialize_simulation_form(project):
    if st.session_state.get(
        "simulation_form_initialized"
    ):
        return

    apply_automatic_values(
        project
    )

    st.session_state[
        "simulation_form_initialized"
    ] = True


def create_energy_flow_chart(
    hourly_df
):
    figure = go.Figure()

    figure.add_trace(
        go.Bar(
            x=hourly_df["hour_label"],
            y=hourly_df[
                "grid_import_kwh"
            ],
            name="Şebekeden Alınan",
            marker={
                "color": "#2563EB",
                "line": {
                    "color": "#1E3A8A",
                    "width": 0.6
                }
            },
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Şebekeden alınan: "
                "%{y:,.3f} kWh"
                "<extra></extra>"
            )
        )
    )

    figure.add_trace(
        go.Bar(
            x=hourly_df["hour_label"],
            y=-hourly_df[
                "grid_export_kwh"
            ],
            name="Şebekeye Verilen",
            marker={
                "color": "#F59E0B",
                "line": {
                    "color": "#B45309",
                    "width": 0.6
                }
            },
            customdata=hourly_df[
                "grid_export_kwh"
            ],
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Şebekeye verilen: "
                "%{customdata:,.3f} kWh"
                "<extra></extra>"
            )
        )
    )

    figure.add_trace(
        go.Bar(
            x=hourly_df["hour_label"],
            y=hourly_df[
                "unmet_load_kwh"
            ],
            name="Karşılanamayan Yük",
            marker={
                "color": "#DC2626",
                "line": {
                    "color": "#991B1B",
                    "width": 0.6
                }
            },
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Karşılanamayan yük: "
                "%{y:,.3f} kWh"
                "<extra></extra>"
            )
        )
    )

    figure.add_trace(
        go.Scatter(
            x=hourly_df["hour_label"],
            y=hourly_df["load_kwh"],
            mode="lines+markers",
            name="Tesis Yükü",
            line={
                "color": "#0F172A",
                "width": 3
            },
            marker={
                "size": 5
            },
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Tesis yükü: "
                "%{y:,.3f} kWh"
                "<extra></extra>"
            )
        )
    )

    figure.add_trace(
        go.Scatter(
            x=hourly_df["hour_label"],
            y=hourly_df["pv_kwh"],
            mode="lines",
            name="PV Üretimi",
            line={
                "color": "#16A34A",
                "width": 3
            },
            fill="tozeroy",
            fillcolor=(
                "rgba(22, 163, 74, 0.12)"
            ),
            hovertemplate=(
                "<b>%{x}</b><br>"
                "PV üretimi: "
                "%{y:,.3f} kWh"
                "<extra></extra>"
            )
        )
    )

    figure.add_hline(
        y=0,
        line_width=1.5,
        line_color="#64748B"
    )

    figure.update_layout(
        title={
            "text": (
                "<b>24 Saatlik Enerji Akışı</b>"
                "<br>"
                "<sup>Yük, PV üretimi ve şebeke enerji alışverişi</sup>"
            ),
            "x": 0.02,
            "xanchor": "left",
            "font": {
                "size": 20,
                "color": "#0F172A"
            }
        },
        barmode="relative",
        hovermode="x unified",
        margin={
            "l": 75,
            "r": 35,
            "t": 105,
            "b": 75
        },
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#F8FAFC",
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
        }
    )

    figure.update_xaxes(
        title_text="Saat",
        showgrid=False,
        showline=True,
        linecolor="#CBD5E1",
        tickangle=-45,
        fixedrange=False
    )

    figure.update_yaxes(
        title_text="Saatlik Enerji (kWh)",
        showgrid=True,
        gridcolor="#E2E8F0",
        zeroline=False,
        separatethousands=True,
        fixedrange=False
    )

    return figure


def create_battery_chart(
    hourly_df
):
    figure = go.Figure()

    figure.add_trace(
        go.Bar(
            x=hourly_df["hour_label"],
            y=hourly_df[
                "battery_charge_kwh"
            ],
            name="Batarya Şarjı",
            marker={
                "color": "#22C55E",
                "line": {
                    "color": "#15803D",
                    "width": 0.6
                }
            },
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Batarya şarjı: "
                "%{y:,.3f} kWh"
                "<extra></extra>"
            )
        )
    )

    figure.add_trace(
        go.Bar(
            x=hourly_df["hour_label"],
            y=-hourly_df[
                "battery_discharge_kwh"
            ],
            name="Batarya Deşarjı",
            marker={
                "color": "#F97316",
                "line": {
                    "color": "#C2410C",
                    "width": 0.6
                }
            },
            customdata=hourly_df[
                "battery_discharge_kwh"
            ],
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Batarya deşarjı: "
                "%{customdata:,.3f} kWh"
                "<extra></extra>"
            )
        )
    )

    figure.add_trace(
        go.Scatter(
            x=hourly_df["hour_label"],
            y=hourly_df["soc_percent"],
            mode="lines+markers",
            name="Batarya SOC",
            yaxis="y2",
            line={
                "color": "#7C3AED",
                "width": 3
            },
            marker={
                "size": 6,
                "color": "#7C3AED",
                "line": {
                    "color": "#FFFFFF",
                    "width": 1
                }
            },
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Batarya SOC: "
                "%{y:,.2f}%"
                "<extra></extra>"
            )
        )
    )

    figure.add_hline(
        y=0,
        line_width=1.5,
        line_color="#64748B"
    )

    figure.update_layout(
        title={
            "text": (
                "<b>Batarya Çalışma Profili</b>"
                "<br>"
                "<sup>Şarj, deşarj ve saatlik doluluk oranı</sup>"
            ),
            "x": 0.02,
            "xanchor": "left",
            "font": {
                "size": 20,
                "color": "#0F172A"
            }
        },
        barmode="relative",
        hovermode="x unified",
        margin={
            "l": 75,
            "r": 75,
            "t": 105,
            "b": 75
        },
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#F8FAFC",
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
        yaxis2={
            "title": "Batarya SOC (%)",
            "overlaying": "y",
            "side": "right",
            "range": [0, 105],
            "showgrid": False,
            "ticksuffix": "%"
        }
    )

    figure.update_xaxes(
        title_text="Saat",
        showgrid=False,
        showline=True,
        linecolor="#CBD5E1",
        tickangle=-45,
        fixedrange=False
    )

    figure.update_yaxes(
        title_text="Batarya Enerjisi (kWh)",
        showgrid=True,
        gridcolor="#E2E8F0",
        zeroline=False,
        fixedrange=False
    )

    return figure


def show_simulation():
    project = get_project()

    initialize_simulation_form(
        project
    )

    st.title(
        "🔄 24 Saatlik Mikroşebeke Simülasyonu"
    )

    st.write(
        "Tüketim, PV üretimi, batarya ve şebeke arasındaki "
        "enerji akışını saatlik olarak simüle et."
    )

    st.divider()

    st.subheader(
        "🧠 Akıllı Simülasyon Asistanı"
    )

    assistant_col1, assistant_col2 = st.columns(
        [1, 2]
    )

    with assistant_col1:
        if st.button(
            "Proje Verilerinden Otomatik Doldur",
            type="primary",
            width="stretch"
        ):
            apply_automatic_values(
                project
            )

            st.rerun()

    with assistant_col2:
        st.info(
            "Sistem proje türünü, yıllık tüketimi, PVGIS sonucunu "
            "ve batarya tasarımını kullanarak simülasyon alanlarını doldurur."
        )

    assistant_note = st.session_state.get(
        "simulation_assistant_note"
    )

    if assistant_note:
        st.success(
            f"🤖 {assistant_note}"
        )

    st.caption(
        "Otomatik doldurulan bütün değerleri aşağıdan değiştirebilirsin."
    )

    st.divider()

    st.subheader(
        "🏢 Tüketim ve Dönem Bilgileri"
    )

    profile_names = get_profile_names()

    input_col1, input_col2 = st.columns(
        2
    )

    with input_col1:
        load_profile_name = st.selectbox(
            "Saatlik yük profili",
            options=profile_names,
            key="sim_profile_input"
        )

        annual_consumption = st.number_input(
            "Yıllık Elektrik Tüketimi (kWh)",
            min_value=0.0,
            step=1000.0,
            key="sim_annual_consumption_input"
        )

    with input_col2:
        selected_month = st.selectbox(
            "Temsilî simülasyon ayı",
            options=list(
                MONTH_NAMES.keys()
            ),
            format_func=lambda month: (
                MONTH_NAMES[month]
            ),
            key="sim_month_input"
        )

        annual_pv_production = st.number_input(
            "Yıllık PV Üretimi (kWh)",
            min_value=0.0,
            step=1000.0,
            key="sim_annual_pv_input"
        )

    st.info(
        f"Seçilen ay: **{MONTH_NAMES[selected_month]}** — "
        "Simülasyon bu ay için temsilî bir günlük enerji akışı oluşturur."
    )

    st.divider()

    st.subheader(
        "🔋 Batarya Parametreleri"
    )

    battery_col1, battery_col2 = st.columns(
        2
    )

    with battery_col1:
        battery_capacity = st.number_input(
            "Batarya Nominal Kapasitesi (kWh)",
            min_value=0.0,
            step=1.0,
            key="sim_battery_capacity_input"
        )

        battery_power = st.number_input(
            "Maksimum Şarj / Deşarj Gücü (kW)",
            min_value=0.0,
            step=1.0,
            key="sim_battery_power_input"
        )

        efficiency = st.number_input(
            "Batarya Çevrim Verimi (%)",
            min_value=1.0,
            max_value=100.0,
            step=1.0,
            key="sim_efficiency_input"
        )

    with battery_col2:
        minimum_soc = st.number_input(
            "Minimum SOC (%)",
            min_value=0.0,
            max_value=99.0,
            step=1.0,
            key="sim_min_soc_input"
        )

        maximum_soc = st.number_input(
            "Maksimum SOC (%)",
            min_value=1.0,
            max_value=100.0,
            step=1.0,
            key="sim_max_soc_input"
        )

        initial_soc = st.number_input(
            "Başlangıç SOC (%)",
            min_value=0.0,
            max_value=100.0,
            step=1.0,
            key="sim_initial_soc_input"
        )

    if battery_capacity <= 0:
        st.warning(
            "Batarya kapasitesi 0 olduğu için simülasyon "
            "bataryasız sistem olarak çalışacaktır."
        )

    st.divider()

    st.subheader(
        "🔌 Şebeke Çalışma Modu"
    )

    grid_col1, grid_col2 = st.columns(
        2
    )

    with grid_col1:
        grid_available = st.toggle(
            "Şebeke bağlantısı mevcut",
            key="sim_grid_available_input"
        )

    with grid_col2:
        grid_export_allowed = st.toggle(
            "Fazla enerjiyi şebekeye verme",
            key="sim_grid_export_input"
        )

    if not grid_available:
        st.warning(
            "Off-grid çalışma seçildi. Yetersiz PV ve batarya "
            "durumunda karşılanamayan yük oluşabilir."
        )

    solar_result = st.session_state.get(
        "solar_result",
        {}
    )

    monthly_pv_data = solar_result.get(
        "monthly_data",
        []
    )

    st.divider()

    run_col1, run_col2 = st.columns(
        [1, 2]
    )

    with run_col1:
        run_simulation = st.button(
            "Simülasyonu Çalıştır",
            type="primary",
            width="stretch"
        )

    with run_col2:
        st.info(
            "Simülasyon saatlik enerji dengesi oluşturur. "
            "Sonuçlar ön tasarım ve karşılaştırma amaçlıdır."
        )

    if run_simulation:
        result, error = simulate_daily_energy_flow(
            annual_consumption_kwh=(
                annual_consumption
            ),
            annual_pv_production_kwh=(
                annual_pv_production
            ),
            selected_month=selected_month,
            load_profile_name=(
                load_profile_name
            ),
            battery_capacity_kwh=(
                battery_capacity
            ),
            battery_power_kw=(
                battery_power
            ),
            minimum_soc_percent=(
                minimum_soc
            ),
            maximum_soc_percent=(
                maximum_soc
            ),
            initial_soc_percent=(
                initial_soc
            ),
            round_trip_efficiency_percent=(
                efficiency
            ),
            grid_available=(
                grid_available
            ),
            grid_export_allowed=(
                grid_export_allowed
            ),
            monthly_pv_data=(
                monthly_pv_data
            )
        )

        if error:
            st.error(
                error
            )

        else:
            st.session_state[
                "simulation_result"
            ] = result

            st.success(
                "24 saatlik enerji akış simülasyonu tamamlandı."
            )

    result = st.session_state.get(
        "simulation_result"
    )

    if not result:
        st.warning(
            "Henüz simülasyon çalıştırılmadı."
        )
        return

    summary = result.get(
        "summary",
        {}
    )

    hourly_data = result.get(
        "hourly_data",
        []
    )

    hourly_df = pd.DataFrame(
        hourly_data
    )

    if hourly_df.empty:
        st.error(
            "Saatlik simülasyon verisi oluşturulamadı."
        )
        return

    st.divider()

    st.subheader(
        "📊 Simülasyon Sonuçları"
    )

    metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(
        4
    )

    with metric_col1:
        st.metric(
            "Günlük Tüketim",
            f"{summary.get('daily_load_kwh', 0):,.2f} kWh"
        )

    with metric_col2:
        st.metric(
            "Günlük PV Üretimi",
            f"{summary.get('daily_pv_kwh', 0):,.2f} kWh"
        )

    with metric_col3:
        st.metric(
            "Öz Yeterlilik",
            (
                f"%{summary.get('self_sufficiency_percent', 0):.1f}"
            )
        )

    with metric_col4:
        st.metric(
            "PV Öz Tüketimi",
            (
                f"%{summary.get('pv_self_consumption_percent', 0):.1f}"
            )
        )

    second_col1, second_col2, second_col3, second_col4 = st.columns(
        4
    )

    with second_col1:
        st.metric(
            "Şebekeden Alınan",
            f"{summary.get('grid_import_kwh', 0):,.2f} kWh"
        )

    with second_col2:
        st.metric(
            "Şebekeye Verilen",
            f"{summary.get('grid_export_kwh', 0):,.2f} kWh"
        )

    with second_col3:
        st.metric(
            "Karşılanamayan Yük",
            f"{summary.get('unmet_load_kwh', 0):,.2f} kWh"
        )

    with second_col4:
        st.metric(
            "Gün Sonu SOC",
            f"%{summary.get('final_soc_percent', 0):.1f}"
        )

    if summary.get(
        "unmet_load_kwh",
        0
    ) > 0:
        st.error(
            "Seçilen sistemde bazı saatlerde yük karşılanamıyor. "
            "PV gücü, batarya kapasitesi veya başlangıç SOC değeri artırılabilir."
        )

    elif summary.get(
        "grid_dependency_percent",
        100
    ) <= 20:
        st.success(
            "Sistem seçilen günde oldukça düşük şebeke bağımlılığıyla çalışıyor."
        )

    elif summary.get(
        "grid_dependency_percent",
        100
    ) <= 60:
        st.info(
            "PV ve batarya sistemi şebekeden alınan enerjiyi önemli ölçüde azaltıyor."
        )

    else:
        st.warning(
            "Şebeke bağımlılığı yüksek. PV veya batarya boyutlandırması yeniden incelenebilir."
        )

    st.subheader(
        "⚡ Saatlik Enerji Dengesi"
    )

    energy_figure = create_energy_flow_chart(
        hourly_df
    )

    render_professional_chart(
        figure=energy_figure,
        chart_key=(
            "simulation_energy_flow_chart"
        ),
        filename=(
            "microgrid_pro_24_saatlik_enerji_akisi"
        ),
        normal_height=500,
        large_height=780,
        help_text=(
            "Pozitif sütunlar şebekeden alınan veya karşılanamayan enerjiyi, "
            "negatif sütunlar şebekeye verilen enerjiyi gösterir."
        )
    )

    st.subheader(
        "🔋 Batarya Şarj, Deşarj ve SOC"
    )

    battery_figure = create_battery_chart(
        hourly_df
    )

    render_professional_chart(
        figure=battery_figure,
        chart_key=(
            "simulation_battery_chart"
        ),
        filename=(
            "microgrid_pro_batarya_sarj_desarj_soc"
        ),
        normal_height=500,
        large_height=780,
        help_text=(
            "Yeşil sütunlar şarjı, turuncu sütunlar deşarjı, "
            "mor çizgi ise batarya doluluk oranını gösterir."
        )
    )

    with st.expander(
        "📋 Saatlik simülasyon tablosunu göster"
    ):
        table_df = hourly_df.rename(
            columns={
                "hour_label": "Saat",
                "load_kwh": "Yük (kWh)",
                "pv_kwh": "PV (kWh)",
                "direct_pv_kwh": (
                    "Doğrudan Kullanılan PV (kWh)"
                ),
                "battery_charge_kwh": (
                    "Batarya Şarjı (kWh)"
                ),
                "battery_discharge_kwh": (
                    "Batarya Deşarjı (kWh)"
                ),
                "grid_import_kwh": (
                    "Şebekeden Alınan (kWh)"
                ),
                "grid_export_kwh": (
                    "Şebekeye Verilen (kWh)"
                ),
                "unmet_load_kwh": (
                    "Karşılanamayan Yük (kWh)"
                ),
                "soc_percent": (
                    "Batarya SOC (%)"
                )
            }
        )

        visible_columns = [
            "Saat",
            "Yük (kWh)",
            "PV (kWh)",
            "Doğrudan Kullanılan PV (kWh)",
            "Batarya Şarjı (kWh)",
            "Batarya Deşarjı (kWh)",
            "Şebekeden Alınan (kWh)",
            "Şebekeye Verilen (kWh)",
            "Karşılanamayan Yük (kWh)",
            "Batarya SOC (%)"
        ]

        table_df[
            visible_columns[1:]
        ] = table_df[
            visible_columns[1:]
        ].round(3)

        st.dataframe(
            table_df[
                visible_columns
            ],
            width="stretch",
            hide_index=True
        )

    st.divider()

    st.subheader(
        "💾 Simülasyonu Projeye Kaydet"
    )

    if st.button(
        "Simülasyon Sonuçlarını Projeye Kaydet",
        type="primary"
    ):
        project[
            "simulation_profile"
        ] = load_profile_name

        project[
            "simulation_month"
        ] = selected_month

        project[
            "simulation_self_sufficiency_percent"
        ] = summary.get(
            "self_sufficiency_percent",
            0
        )

        project[
            "simulation_pv_self_consumption_percent"
        ] = summary.get(
            "pv_self_consumption_percent",
            0
        )

        project[
            "simulation_grid_import_kwh"
        ] = summary.get(
            "grid_import_kwh",
            0
        )

        project[
            "simulation_grid_export_kwh"
        ] = summary.get(
            "grid_export_kwh",
            0
        )

        project[
            "simulation_unmet_load_kwh"
        ] = summary.get(
            "unmet_load_kwh",
            0
        )

        project[
            "simulation_final_soc_percent"
        ] = summary.get(
            "final_soc_percent",
            0
        )

        project[
            "simulation_equivalent_cycle_count"
        ] = summary.get(
            "equivalent_cycle_count",
            0
        )

        st.success(
            "Simülasyon özeti proje verilerine kaydedildi."
        )

    st.caption(
        "Not: Bu çalışma saatlik ön simülasyondur. Gerçek mühendislik "
        "tasarımında ölçülmüş yük profilleri ve ayrıntılı ekipman modelleri kullanılmalıdır."
    )