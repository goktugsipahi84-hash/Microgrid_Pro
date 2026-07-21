from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from core.project_state import get_project
from services.scenario_analysis import (
    OBJECTIVES,
    build_default_scenarios,
    calculate_scenario,
    get_base_values,
    select_best_scenario
)
from utils.chart_tools import render_professional_chart


PROFILE_OPTIONS = [
    "Konut",
    "Ticari İşletme",
    "Sanayi",
    "Tarımsal Tesis",
    "Sürekli / Kritik Tesis"
]


SCENARIO_KEYS = {
    "Ekonomik": {
        "pv": "scenario_economic_pv",
        "battery": (
            "scenario_economic_battery"
        )
    },
    "Dengeli": {
        "pv": "scenario_balanced_pv",
        "battery": (
            "scenario_balanced_battery"
        )
    },
    "Yüksek Bağımsızlık": {
        "pv": (
            "scenario_independence_pv"
        ),
        "battery": (
            "scenario_independence_battery"
        )
    }
}


def safe_float(
    value,
    default=0.0
):
    try:
        if value is None or value == "":
            return default

        return float(value)

    except (TypeError, ValueError):
        return default


def format_payback(
    value
):
    if value is None:
        return "Gerçekleşmiyor"

    return f"{float(value):.2f} yıl"


def apply_automatic_values(
    project
):
    base_values = get_base_values(
        project=project,
        session_state=st.session_state
    )

    default_scenarios = (
        build_default_scenarios(
            annual_consumption=(
                base_values[
                    "annual_consumption"
                ]
            ),
            specific_yield=(
                base_values[
                    "specific_yield"
                ]
            )
        )
    )

    st.session_state[
        "scenario_annual_consumption"
    ] = float(
        base_values[
            "annual_consumption"
        ]
    )

    st.session_state[
        "scenario_specific_yield"
    ] = float(
        base_values[
            "specific_yield"
        ]
    )

    st.session_state[
        "scenario_purchase_price"
    ] = float(
        base_values[
            "purchase_price"
        ]
    )

    st.session_state[
        "scenario_export_price"
    ] = float(
        base_values[
            "export_price"
        ]
    )

    st.session_state[
        "scenario_profile"
    ] = base_values[
        "profile_name"
    ]

    st.session_state[
        "scenario_pv_unit_cost"
    ] = float(
        base_values[
            "pv_unit_cost"
        ]
    )

    st.session_state[
        "scenario_battery_unit_cost"
    ] = float(
        base_values[
            "battery_unit_cost"
        ]
    )

    st.session_state[
        "scenario_ems_cost"
    ] = float(
        base_values[
            "ems_fixed_cost"
        ]
    )

    st.session_state[
        "scenario_contingency"
    ] = float(
        base_values[
            "contingency_percent"
        ]
    )

    st.session_state[
        "scenario_om"
    ] = float(
        base_values[
            "annual_om_percent"
        ]
    )

    st.session_state[
        "scenario_inflation"
    ] = float(
        base_values[
            "inflation_percent"
        ]
    )

    st.session_state[
        "scenario_discount"
    ] = float(
        base_values[
            "discount_rate_percent"
        ]
    )

    st.session_state[
        "scenario_electricity_increase"
    ] = float(
        base_values[
            "electricity_increase_percent"
        ]
    )

    st.session_state[
        "scenario_analysis_years"
    ] = int(
        base_values[
            "analysis_years"
        ]
    )

    st.session_state[
        "scenario_pv_degradation"
    ] = float(
        base_values[
            "pv_degradation_percent"
        ]
    )

    st.session_state[
        "scenario_battery_replacement_year"
    ] = int(
        base_values[
            "battery_replacement_year"
        ]
    )

    st.session_state[
        "scenario_battery_replacement_ratio"
    ] = float(
        base_values[
            "battery_replacement_ratio_percent"
        ]
    )

    for scenario in default_scenarios:
        scenario_keys = SCENARIO_KEYS[
            scenario["name"]
        ]

        st.session_state[
            scenario_keys["pv"]
        ] = float(
            scenario[
                "pv_power_kwp"
            ]
        )

        st.session_state[
            scenario_keys["battery"]
        ] = float(
            scenario[
                "battery_capacity_kwh"
            ]
        )

    if (
        "scenario_objective"
        not in st.session_state
    ):
        st.session_state[
            "scenario_objective"
        ] = "En dengeli seçenek"


def initialize_scenario_form(
    project
):
    if st.session_state.get(
        "scenario_form_initialized"
    ):
        return

    apply_automatic_values(
        project
    )

    st.session_state[
        "scenario_form_initialized"
    ] = True

    stored_result = project.get(
        "scenario_comparison"
    )

    if (
        stored_result
        and "scenario_result"
        not in st.session_state
    ):
        st.session_state[
            "scenario_result"
        ] = stored_result


def create_energy_comparison_chart(
    scenarios
):
    scenario_names = [
        item["name"]
        for item in scenarios
    ]

    figure = go.Figure()

    figure.add_trace(
        go.Bar(
            x=scenario_names,
            y=[
                item[
                    "self_sufficiency_percent"
                ]
                for item in scenarios
            ],
            name="Öz Yeterlilik",
            marker={
                "color": "#16A34A",
                "line": {
                    "color": "#166534",
                    "width": 0.7
                }
            },
            text=[
                item[
                    "self_sufficiency_percent"
                ]
                for item in scenarios
            ],
            texttemplate="%{text:.1f}%",
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Öz yeterlilik: %{y:.2f}%"
                "<extra></extra>"
            )
        )
    )

    figure.add_trace(
        go.Bar(
            x=scenario_names,
            y=[
                item[
                    "pv_self_consumption_percent"
                ]
                for item in scenarios
            ],
            name="PV Öz Tüketimi",
            marker={
                "color": "#2563EB",
                "line": {
                    "color": "#1E3A8A",
                    "width": 0.7
                }
            },
            text=[
                item[
                    "pv_self_consumption_percent"
                ]
                for item in scenarios
            ],
            texttemplate="%{text:.1f}%",
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                "<b>%{x}</b><br>"
                "PV öz tüketimi: %{y:.2f}%"
                "<extra></extra>"
            )
        )
    )

    figure.add_trace(
        go.Bar(
            x=scenario_names,
            y=[
                item[
                    "grid_dependency_percent"
                ]
                for item in scenarios
            ],
            name="Şebeke Bağımlılığı",
            marker={
                "color": "#F59E0B",
                "line": {
                    "color": "#B45309",
                    "width": 0.7
                }
            },
            text=[
                item[
                    "grid_dependency_percent"
                ]
                for item in scenarios
            ],
            texttemplate="%{text:.1f}%",
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Şebeke bağımlılığı: %{y:.2f}%"
                "<extra></extra>"
            )
        )
    )

    figure.update_layout(
        title={
            "text": (
                "<b>Senaryoların Enerji Performansı</b>"
                "<br>"
                "<sup>"
                "Öz yeterlilik, PV öz tüketimi ve "
                "şebeke bağımlılığı karşılaştırması"
                "</sup>"
            ),
            "x": 0.02,
            "xanchor": "left",
            "font": {
                "size": 20,
                "color": "#0F172A"
            }
        },
        barmode="group",
        bargap=0.30,
        bargroupgap=0.08,
        margin={
            "l": 70,
            "r": 35,
            "t": 110,
            "b": 80
        },
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#F8FAFC",
        hovermode="x unified",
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
        title_text="Sistem Senaryosu",
        showgrid=False,
        showline=True,
        linecolor="#CBD5E1",
        fixedrange=False
    )

    figure.update_yaxes(
        title_text="Oran (%)",
        range=[0, 115],
        showgrid=True,
        gridcolor="#E2E8F0",
        ticksuffix="%",
        fixedrange=False
    )

    return figure


def create_economic_comparison_chart(
    scenarios
):
    scenario_names = [
        item["name"]
        for item in scenarios
    ]

    figure = make_subplots(
        specs=[
            [
                {
                    "secondary_y": True
                }
            ]
        ]
    )

    figure.add_trace(
        go.Bar(
            x=scenario_names,
            y=[
                item[
                    "total_investment"
                ]
                for item in scenarios
            ],
            name="Toplam Yatırım",
            marker={
                "color": "#2563EB",
                "line": {
                    "color": "#1E3A8A",
                    "width": 0.7
                }
            },
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Toplam yatırım: "
                "%{y:,.2f} TL"
                "<extra></extra>"
            )
        ),
        secondary_y=False
    )

    figure.add_trace(
        go.Bar(
            x=scenario_names,
            y=[
                item["npv"]
                for item in scenarios
            ],
            name="Net Bugünkü Değer",
            marker={
                "color": [
                    (
                        "#16A34A"
                        if item["npv"] >= 0
                        else "#DC2626"
                    )
                    for item in scenarios
                ],
                "line": {
                    "color": "#475569",
                    "width": 0.7
                }
            },
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Net bugünkü değer: "
                "%{y:,.2f} TL"
                "<extra></extra>"
            )
        ),
        secondary_y=False
    )

    figure.add_trace(
        go.Scatter(
            x=scenario_names,
            y=[
                item[
                    "annual_savings"
                ]
                for item in scenarios
            ],
            name="Yıllık Tasarruf",
            mode="lines+markers",
            line={
                "color": "#F59E0B",
                "width": 3
            },
            marker={
                "size": 9,
                "color": "#F59E0B",
                "line": {
                    "color": "#FFFFFF",
                    "width": 1
                }
            },
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Yıllık tasarruf: "
                "%{y:,.2f} TL"
                "<extra></extra>"
            )
        ),
        secondary_y=True
    )

    figure.add_hline(
        y=0,
        line_width=1.5,
        line_dash="dot",
        line_color="#64748B",
        secondary_y=False
    )

    figure.update_layout(
        title={
            "text": (
                "<b>Senaryoların Ekonomik Karşılaştırması</b>"
                "<br>"
                "<sup>"
                "Yatırım, net bugünkü değer ve "
                "yıllık tasarruf karşılaştırması"
                "</sup>"
            ),
            "x": 0.02,
            "xanchor": "left",
            "font": {
                "size": 20,
                "color": "#0F172A"
            }
        },
        barmode="group",
        bargap=0.30,
        margin={
            "l": 80,
            "r": 90,
            "t": 110,
            "b": 80
        },
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#F8FAFC",
        hovermode="x unified",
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
        title_text="Sistem Senaryosu",
        showgrid=False,
        showline=True,
        linecolor="#CBD5E1",
        fixedrange=False
    )

    figure.update_yaxes(
        title_text="Yatırım ve NPV (TL)",
        showgrid=True,
        gridcolor="#E2E8F0",
        separatethousands=True,
        fixedrange=False,
        secondary_y=False
    )

    figure.update_yaxes(
        title_text="Yıllık Tasarruf (TL)",
        showgrid=False,
        separatethousands=True,
        fixedrange=False,
        secondary_y=True
    )

    return figure


def create_results_dataframe(
    scenarios
):
    rows = []

    for scenario in scenarios:
        rows.append(
            {
                "Senaryo": scenario[
                    "name"
                ],
                "PV Gücü (kWp)": round(
                    scenario[
                        "pv_power_kwp"
                    ],
                    2
                ),
                "Batarya (kWh)": round(
                    scenario[
                        "battery_capacity_kwh"
                    ],
                    2
                ),
                "PV Üretimi (kWh/yıl)": round(
                    scenario[
                        "annual_pv_production_kwh"
                    ],
                    2
                ),
                "Öz Yeterlilik (%)": round(
                    scenario[
                        "self_sufficiency_percent"
                    ],
                    2
                ),
                "Şebeke Bağımlılığı (%)": round(
                    scenario[
                        "grid_dependency_percent"
                    ],
                    2
                ),
                "Yatırım (TL)": round(
                    scenario[
                        "total_investment"
                    ],
                    2
                ),
                "Yıllık Tasarruf (TL)": round(
                    scenario[
                        "annual_savings"
                    ],
                    2
                ),
                "Geri Ödeme (yıl)": (
                    round(
                        scenario[
                            "simple_payback_year"
                        ],
                        2
                    )
                    if scenario[
                        "simple_payback_year"
                    ] is not None
                    else None
                ),
                "NPV (TL)": round(
                    scenario["npv"],
                    2
                ),
                "ROI (%)": round(
                    scenario[
                        "roi_percent"
                    ],
                    2
                )
            }
        )

    return pd.DataFrame(
        rows
    )


def show_scenarios():
    project = get_project()

    initialize_scenario_form(
        project
    )

    st.title(
        "📊 Senaryo Karşılaştırma"
    )

    st.write(
        "Farklı PV ve batarya boyutlarını teknik ve "
        "ekonomik açıdan yan yana karşılaştır."
    )

    st.warning(
        "Maliyet ve enerji satış değerleri düzenlenebilir "
        "ön fizibilite varsayımlarıdır. Güncel teklif veya "
        "resmî tarife olarak değerlendirilmemelidir."
    )

    st.divider()

    st.subheader(
        "🧠 Otomatik Senaryo Asistanı"
    )

    assistant_col1, assistant_col2 = (
        st.columns(
            [1, 2]
        )
    )

    with assistant_col1:
        if st.button(
            "Proje Verilerinden Yeniden Oluştur",
            type="primary",
            width="stretch"
        ):
            apply_automatic_values(
                project
            )

            st.session_state.pop(
                "scenario_result",
                None
            )

            st.rerun()

    with assistant_col2:
        st.info(
            "Sistem tüketim, PVGIS özgül üretim, tarife ve "
            "maliyet verilerinden üç başlangıç senaryosu oluşturur."
        )

    st.divider()

    st.subheader(
        "⚙️ Ana Proje Varsayımları"
    )

    input_col1, input_col2 = st.columns(
        2
    )

    with input_col1:
        annual_consumption = st.number_input(
            "Yıllık Elektrik Tüketimi (kWh)",
            min_value=0.0,
            step=1000.0,
            key="scenario_annual_consumption"
        )

        specific_yield = st.number_input(
            "PV Özgül Üretimi (kWh/kWp-yıl)",
            min_value=1.0,
            step=10.0,
            key="scenario_specific_yield"
        )

        profile_name = st.selectbox(
            "Tüketim Profili",
            options=PROFILE_OPTIONS,
            key="scenario_profile"
        )

    with input_col2:
        purchase_price = st.number_input(
            "Şebekeden Enerji Alış Değeri (TL/kWh)",
            min_value=0.0,
            step=0.10,
            key="scenario_purchase_price"
        )

        export_price = st.number_input(
            "Fazla Enerji Değeri (TL/kWh)",
            min_value=0.0,
            step=0.10,
            key="scenario_export_price"
        )

        objective = st.selectbox(
            "Karşılaştırma Hedefi",
            options=OBJECTIVES,
            key="scenario_objective"
        )

    st.divider()

    st.subheader(
        "🏗️ Karşılaştırılacak Sistemler"
    )

    scenario_columns = st.columns(
        3
    )

    scenario_descriptions = {
        "Ekonomik": (
            "Daha düşük yatırım ve hızlı geri ödeme odaklı."
        ),
        "Dengeli": (
            "Maliyet, batarya ve enerji performansı dengeli."
        ),
        "Yüksek Bağımsızlık": (
            "Yüksek öz yeterlilik ve düşük şebeke bağımlılığı odaklı."
        )
    }

    scenario_input_values = []

    for index, scenario_name in enumerate(
        SCENARIO_KEYS.keys()
    ):
        scenario_keys = SCENARIO_KEYS[
            scenario_name
        ]

        with scenario_columns[index]:
            st.markdown(
                f"### {scenario_name}"
            )

            st.caption(
                scenario_descriptions[
                    scenario_name
                ]
            )

            pv_power = st.number_input(
                "PV Kurulu Gücü (kWp)",
                min_value=0.1,
                step=1.0,
                key=scenario_keys["pv"]
            )

            battery_capacity = st.number_input(
                "Batarya Kapasitesi (kWh)",
                min_value=0.0,
                step=1.0,
                key=scenario_keys[
                    "battery"
                ]
            )

            scenario_input_values.append(
                {
                    "name": scenario_name,
                    "description": (
                        scenario_descriptions[
                            scenario_name
                        ]
                    ),
                    "pv_power_kwp": (
                        pv_power
                    ),
                    "battery_capacity_kwh": (
                        battery_capacity
                    )
                }
            )

    with st.expander(
        "💰 Gelişmiş Maliyet ve Finansal Varsayımlar"
    ):
        cost_col1, cost_col2 = st.columns(
            2
        )

        with cost_col1:
            pv_unit_cost = st.number_input(
                "PV Birim Maliyeti (TL/kWp)",
                min_value=0.0,
                step=1000.0,
                key="scenario_pv_unit_cost"
            )

            battery_unit_cost = st.number_input(
                "Batarya Birim Maliyeti (TL/kWh)",
                min_value=0.0,
                step=1000.0,
                key=(
                    "scenario_battery_unit_cost"
                )
            )

            ems_fixed_cost = st.number_input(
                "EMS ve Projelendirme Gideri (TL)",
                min_value=0.0,
                step=10000.0,
                key="scenario_ems_cost"
            )

            contingency_percent = st.number_input(
                "Ek Gider ve Güvenlik Payı (%)",
                min_value=0.0,
                max_value=100.0,
                step=1.0,
                key="scenario_contingency"
            )

            annual_om_percent = st.number_input(
                "Yıllık İşletme ve Bakım (%)",
                min_value=0.0,
                max_value=20.0,
                step=0.1,
                key="scenario_om"
            )

        with cost_col2:
            inflation_percent = st.number_input(
                "Enflasyon Varsayımı (%)",
                min_value=0.0,
                max_value=200.0,
                step=1.0,
                key="scenario_inflation"
            )

            discount_rate_percent = st.number_input(
                "İskonto Oranı (%)",
                min_value=0.0,
                max_value=200.0,
                step=1.0,
                key="scenario_discount"
            )

            electricity_increase_percent = (
                st.number_input(
                    "Elektrik Fiyat Artışı (%)",
                    min_value=0.0,
                    max_value=200.0,
                    step=1.0,
                    key=(
                        "scenario_electricity_increase"
                    )
                )
            )

            analysis_years = st.number_input(
                "Analiz Süresi (yıl)",
                min_value=1,
                max_value=50,
                step=1,
                key="scenario_analysis_years"
            )

            pv_degradation_percent = st.number_input(
                "Yıllık PV Üretim Kaybı (%)",
                min_value=0.0,
                max_value=10.0,
                step=0.1,
                key="scenario_pv_degradation"
            )

            battery_replacement_year = (
                st.number_input(
                    "Batarya Yenileme Yılı",
                    min_value=0,
                    max_value=50,
                    step=1,
                    key=(
                        "scenario_battery_replacement_year"
                    )
                )
            )

            battery_replacement_ratio = (
                st.number_input(
                    "Batarya Yenileme Maliyeti (%)",
                    min_value=0.0,
                    max_value=100.0,
                    step=5.0,
                    key=(
                        "scenario_battery_replacement_ratio"
                    )
                )
            )

    st.divider()

    run_col1, run_col2 = st.columns(
        [1, 2]
    )

    with run_col1:
        run_comparison = st.button(
            "Senaryoları Karşılaştır",
            type="primary",
            width="stretch"
        )

    with run_col2:
        st.info(
            "Her senaryo için üretim, öz tüketim, yatırım, "
            "geri ödeme, NPV ve ROI yeniden hesaplanır."
        )

    if run_comparison:
        calculated_scenarios = []
        calculation_errors = []

        for scenario_input in (
            scenario_input_values
        ):
            scenario_result, scenario_error = (
                calculate_scenario(
                    scenario_name=(
                        scenario_input[
                            "name"
                        ]
                    ),
                    description=(
                        scenario_input[
                            "description"
                        ]
                    ),
                    pv_power_kwp=(
                        scenario_input[
                            "pv_power_kwp"
                        ]
                    ),
                    battery_capacity_kwh=(
                        scenario_input[
                            "battery_capacity_kwh"
                        ]
                    ),
                    annual_consumption_kwh=(
                        annual_consumption
                    ),
                    specific_yield_kwh_kwp=(
                        specific_yield
                    ),
                    purchase_price_tl_kwh=(
                        purchase_price
                    ),
                    export_price_tl_kwh=(
                        export_price
                    ),
                    profile_name=profile_name,
                    pv_unit_cost=pv_unit_cost,
                    battery_unit_cost=(
                        battery_unit_cost
                    ),
                    ems_fixed_cost=(
                        ems_fixed_cost
                    ),
                    contingency_percent=(
                        contingency_percent
                    ),
                    annual_om_percent=(
                        annual_om_percent
                    ),
                    inflation_percent=(
                        inflation_percent
                    ),
                    discount_rate_percent=(
                        discount_rate_percent
                    ),
                    electricity_increase_percent=(
                        electricity_increase_percent
                    ),
                    analysis_years=int(
                        analysis_years
                    ),
                    pv_degradation_percent=(
                        pv_degradation_percent
                    ),
                    battery_replacement_year=int(
                        battery_replacement_year
                    ),
                    battery_replacement_ratio_percent=(
                        battery_replacement_ratio
                    )
                )
            )

            if scenario_error:
                calculation_errors.append(
                    scenario_error
                )

            elif scenario_result:
                calculated_scenarios.append(
                    scenario_result
                )

        if calculation_errors:
            for error in calculation_errors:
                st.error(
                    error
                )

        if len(calculated_scenarios) == 3:
            best_scenario = (
                select_best_scenario(
                    calculated_scenarios,
                    objective
                )
            )

            result_package = {
                "objective": objective,
                "profile_name": (
                    profile_name
                ),
                "annual_consumption_kwh": (
                    annual_consumption
                ),
                "specific_yield_kwh_kwp": (
                    specific_yield
                ),
                "purchase_price_tl_kwh": (
                    purchase_price
                ),
                "export_price_tl_kwh": (
                    export_price
                ),
                "best_scenario_name": (
                    best_scenario[
                        "name"
                    ]
                    if best_scenario
                    else None
                ),
                "scenarios": (
                    calculated_scenarios
                )
            }

            st.session_state[
                "scenario_result"
            ] = result_package

            st.success(
                "Üç senaryo başarıyla karşılaştırıldı."
            )

    result_package = st.session_state.get(
        "scenario_result"
    )

    if not result_package:
        st.warning(
            "Henüz senaryo karşılaştırması yapılmadı."
        )

        return

    scenarios = result_package.get(
        "scenarios",
        []
    )

    if not scenarios:
        st.error(
            "Gösterilebilecek senaryo sonucu bulunamadı."
        )

        return

    best_scenario_name = (
        result_package.get(
            "best_scenario_name"
        )
    )

    best_scenario = next(
        (
            item
            for item in scenarios
            if item["name"]
            == best_scenario_name
        ),
        None
    )

    st.divider()

    st.subheader(
        "🏆 Karşılaştırma Sonucu"
    )

    if best_scenario:
        st.success(
            f"""
**Seçilen hedef:** {result_package.get("objective", "-")}

**Öne çıkan senaryo:** {best_scenario["name"]}

**PV Gücü:** {best_scenario["pv_power_kwp"]:,.2f} kWp

**Batarya:** {best_scenario["battery_capacity_kwh"]:,.2f} kWh

**Öz Yeterlilik:** %{best_scenario["self_sufficiency_percent"]:.1f}

**Basit Geri Ödeme:** {format_payback(best_scenario["simple_payback_year"])}
"""
        )

    st.caption(
        "Öne çıkan senaryo, seçilen karşılaştırma hedefine "
        "göre belirlenir; matematiksel optimizasyon değildir."
    )

    st.subheader(
        "📌 Senaryo Özetleri"
    )

    summary_columns = st.columns(
        3
    )

    for index, scenario in enumerate(
        scenarios
    ):
        with summary_columns[index]:
            is_best = (
                scenario["name"]
                == best_scenario_name
            )

            heading = (
                f"🏆 {scenario['name']}"
                if is_best
                else scenario["name"]
            )

            st.markdown(
                f"### {heading}"
            )

            st.metric(
                "Toplam Yatırım",
                (
                    f"{scenario['total_investment']:,.0f} TL"
                )
            )

            st.metric(
                "Yıllık Tasarruf",
                (
                    f"{scenario['annual_savings']:,.0f} TL"
                )
            )

            st.metric(
                "Öz Yeterlilik",
                (
                    f"%{scenario['self_sufficiency_percent']:.1f}"
                )
            )

            st.metric(
                "Basit Geri Ödeme",
                format_payback(
                    scenario[
                        "simple_payback_year"
                    ]
                )
            )

            st.caption(
                scenario["description"]
            )

    st.subheader(
        "⚡ Enerji Performansı"
    )

    energy_figure = (
        create_energy_comparison_chart(
            scenarios
        )
    )

    render_professional_chart(
        figure=energy_figure,
        chart_key=(
            "scenario_energy_comparison_chart"
        ),
        filename=(
            "microgrid_pro_senaryo_enerji_karsilastirmasi"
        ),
        normal_height=500,
        large_height=780,
        help_text=(
            "Grafik üç senaryonun öz yeterlilik, PV öz "
            "tüketimi ve şebeke bağımlılığı oranlarını gösterir."
        )
    )

    st.subheader(
        "💰 Ekonomik Performans"
    )

    economic_figure = (
        create_economic_comparison_chart(
            scenarios
        )
    )

    render_professional_chart(
        figure=economic_figure,
        chart_key=(
            "scenario_economic_comparison_chart"
        ),
        filename=(
            "microgrid_pro_senaryo_ekonomik_karsilastirmasi"
        ),
        normal_height=520,
        large_height=800,
        help_text=(
            "Sütunlar yatırım ve NPV değerlerini, turuncu "
            "çizgi ise yıllık tasarrufu gösterir."
        )
    )

    with st.expander(
        "📋 Ayrıntılı karşılaştırma tablosunu göster"
    ):
        result_df = (
            create_results_dataframe(
                scenarios
            )
        )

        st.dataframe(
            result_df,
            width="stretch",
            hide_index=True
        )

    st.divider()

    st.subheader(
        "💾 Karşılaştırmayı Projeye Kaydet"
    )

    if st.button(
        "Senaryo Sonuçlarını Projeye Kaydet",
        type="primary",
        width="stretch"
    ):
        project[
            "scenario_comparison"
        ] = result_package

        project[
            "selected_scenario_name"
        ] = best_scenario_name

        if best_scenario:
            project[
                "selected_scenario_pv_kwp"
            ] = best_scenario[
                "pv_power_kwp"
            ]

            project[
                "selected_scenario_battery_kwh"
            ] = best_scenario[
                "battery_capacity_kwh"
            ]

            project[
                "selected_scenario_investment"
            ] = best_scenario[
                "total_investment"
            ]

            project[
                "selected_scenario_npv"
            ] = best_scenario[
                "npv"
            ]

            project[
                "selected_scenario_self_sufficiency"
            ] = best_scenario[
                "self_sufficiency_percent"
            ]

        st.success(
            "Senaryo karşılaştırması proje verilerine kaydedildi."
        )

    st.caption(
        "Senaryo sonuçları ön fizibilite amaçlıdır. "
        "Gerçek uygulamada ölçülmüş tüketim profili, güncel "
        "tarifeler ve tedarikçi teklifleri kullanılmalıdır."
    )