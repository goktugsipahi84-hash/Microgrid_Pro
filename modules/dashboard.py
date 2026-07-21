import plotly.graph_objects as go
import streamlit as st

from core.project_state import get_project
from utils.chart_tools import render_professional_chart


def safe_float(value, default=0.0):
    try:
        if value is None or value == "":
            return default

        return float(value)

    except (TypeError, ValueError):
        return default


def first_positive(*values):
    for value in values:
        number = safe_float(value, 0)

        if number > 0:
            return number

    return 0.0


def first_not_none(*values, default=None):
    for value in values:
        if value is not None and value != "":
            return value

    return default


def format_energy(value):
    value = safe_float(value)

    if value >= 1_000_000:
        return f"{value / 1_000_000:,.2f} GWh"

    if value >= 1000:
        return f"{value / 1000:,.1f} MWh"

    return f"{value:,.0f} kWh"


def format_money(value):
    value = safe_float(value)

    if abs(value) >= 1_000_000:
        return f"{value / 1_000_000:,.2f} Mn TL"

    if abs(value) >= 1000:
        return f"{value / 1000:,.1f} Bin TL"

    return f"{value:,.0f} TL"


def format_payback(value):
    value = safe_float(value, -1)

    if value < 0:
        return "-"

    return f"{value:.2f} yıl"


def get_dashboard_values(project):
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

    economics_result = st.session_state.get(
        "economics_result",
        {}
    )

    simulation_result = st.session_state.get(
        "simulation_result",
        {}
    )

    simulation_summary = simulation_result.get(
        "summary",
        {}
    )

    annual_consumption = first_positive(
        project.get("annual_energy"),
        grid_result.get(
            "annual_consumption_kwh"
        )
    )

    pv_production = first_positive(
        project.get(
            "pv_annual_production"
        ),
        solar_result.get(
            "annual_energy_kwh"
        ),
        grid_result.get(
            "annual_pv_production_kwh"
        )
    )

    pv_power_kwp = first_positive(
        project.get("pv_power_kwp"),
        project.get("actual_pv_kwp"),
        project.get("recommended_pv_kwp"),
        solar_result.get("pv_power_kwp")
    )

    battery_capacity = first_positive(
        project.get("battery_capacity"),
        battery_result.get(
            "installed_capacity_kwh"
        )
    )

    grid_consumption = first_positive(
        project.get(
            "annual_grid_consumption"
        ),
        grid_result.get(
            "grid_consumption_kwh"
        )
    )

    self_consumed_pv = first_positive(
        project.get(
            "annual_self_consumed_pv"
        ),
        grid_result.get(
            "self_consumed_pv_kwh"
        )
    )

    exported_energy = first_positive(
        project.get(
            "annual_exported_energy"
        ),
        grid_result.get(
            "exported_energy_kwh"
        )
    )

    if (
        self_consumed_pv <= 0
        and annual_consumption > 0
    ):
        if grid_consumption > 0:
            self_consumed_pv = max(
                0,
                annual_consumption
                - grid_consumption
            )

        elif pv_production > 0:
            self_consumption_ratio = (
                safe_float(
                    project.get(
                        "pv_self_consumption_ratio"
                    ),
                    70
                )
                / 100
            )

            self_consumed_pv = min(
                annual_consumption,
                pv_production
                * self_consumption_ratio
            )

    if (
        grid_consumption <= 0
        and annual_consumption > 0
    ):
        grid_consumption = max(
            0,
            annual_consumption
            - self_consumed_pv
        )

    if (
        exported_energy <= 0
        and pv_production > 0
    ):
        exported_energy = max(
            0,
            pv_production
            - self_consumed_pv
        )

    annual_savings = first_positive(
        project.get(
            "annual_energy_savings"
        ),
        grid_result.get(
            "annual_savings"
        )
    )

    total_investment = first_positive(
        project.get("total_investment"),
        economics_result.get(
            "total_investment"
        )
    )

    economic_npv = safe_float(
        first_not_none(
            project.get(
                "economic_npv"
            ),
            economics_result.get(
                "npv"
            ),
            default=0
        ),
        0
    )

    economic_roi = safe_float(
        first_not_none(
            project.get(
                "economic_roi_percent"
            ),
            economics_result.get(
                "roi_percent"
            ),
            default=0
        ),
        0
    )

    lifetime_net_profit = safe_float(
        first_not_none(
            project.get(
                "lifetime_net_profit"
            ),
            economics_result.get(
                "lifetime_net_profit"
            ),
            default=0
        ),
        0
    )

    simple_payback = first_not_none(
        project.get(
            "simple_payback_year"
        ),
        economics_result.get(
            "simple_payback_year"
        ),
        default=None
    )

    grid_dependency = safe_float(
        first_not_none(
            project.get(
                "grid_dependency_percent"
            ),
            grid_result.get(
                "grid_dependency_percent"
            ),
            default=0
        ),
        0
    )

    critical_load = first_positive(
        project.get("critical_load"),
        battery_result.get(
            "critical_load_kw"
        )
    )

    simulation_present = (
        bool(simulation_result)
        or (
            "simulation_self_sufficiency_percent"
            in project
        )
    )

    simulation_self_sufficiency = safe_float(
        first_not_none(
            project.get(
                "simulation_self_sufficiency_percent"
            ),
            simulation_summary.get(
                "self_sufficiency_percent"
            ),
            default=0
        ),
        0
    )

    simulation_pv_self_consumption = safe_float(
        first_not_none(
            project.get(
                "simulation_pv_self_consumption_percent"
            ),
            simulation_summary.get(
                "pv_self_consumption_percent"
            ),
            default=0
        ),
        0
    )

    simulation_grid_import = safe_float(
        first_not_none(
            project.get(
                "simulation_grid_import_kwh"
            ),
            simulation_summary.get(
                "grid_import_kwh"
            ),
            default=0
        ),
        0
    )

    simulation_grid_export = safe_float(
        first_not_none(
            project.get(
                "simulation_grid_export_kwh"
            ),
            simulation_summary.get(
                "grid_export_kwh"
            ),
            default=0
        ),
        0
    )

    simulation_unmet_load = safe_float(
        first_not_none(
            project.get(
                "simulation_unmet_load_kwh"
            ),
            simulation_summary.get(
                "unmet_load_kwh"
            ),
            default=0
        ),
        0
    )

    simulation_final_soc = safe_float(
        first_not_none(
            project.get(
                "simulation_final_soc_percent"
            ),
            simulation_summary.get(
                "final_soc_percent"
            ),
            default=0
        ),
        0
    )

    simulation_cycle_count = safe_float(
        first_not_none(
            project.get(
                "simulation_equivalent_cycle_count"
            ),
            simulation_summary.get(
                "equivalent_cycle_count"
            ),
            default=0
        ),
        0
    )

    return {
        "annual_consumption": annual_consumption,
        "pv_production": pv_production,
        "pv_power_kwp": pv_power_kwp,
        "battery_capacity": battery_capacity,
        "grid_consumption": grid_consumption,
        "self_consumed_pv": self_consumed_pv,
        "exported_energy": exported_energy,
        "annual_savings": annual_savings,
        "total_investment": total_investment,
        "economic_npv": economic_npv,
        "economic_roi": economic_roi,
        "lifetime_net_profit": lifetime_net_profit,
        "simple_payback": simple_payback,
        "grid_dependency": grid_dependency,
        "critical_load": critical_load,
        "simulation_present": simulation_present,
        "simulation_self_sufficiency": (
            simulation_self_sufficiency
        ),
        "simulation_pv_self_consumption": (
            simulation_pv_self_consumption
        ),
        "simulation_grid_import": (
            simulation_grid_import
        ),
        "simulation_grid_export": (
            simulation_grid_export
        ),
        "simulation_unmet_load": (
            simulation_unmet_load
        ),
        "simulation_final_soc": (
            simulation_final_soc
        ),
        "simulation_cycle_count": (
            simulation_cycle_count
        )
    }


def create_energy_balance_chart(values):
    categories = [
        "Tüketimin Karşılanması",
        "PV Üretiminin Kullanımı"
    ]

    figure = go.Figure()

    figure.add_trace(
        go.Bar(
            x=categories,
            y=[
                values["self_consumed_pv"],
                values["self_consumed_pv"]
            ],
            name="Tesiste Kullanılan PV",
            marker={
                "color": "#16A34A",
                "line": {
                    "color": "#166534",
                    "width": 0.8
                }
            },
            text=[
                values["self_consumed_pv"],
                values["self_consumed_pv"]
            ],
            texttemplate="%{text:,.0f} kWh",
            textposition="inside",
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Tesiste kullanılan PV: "
                "%{y:,.2f} kWh"
                "<extra></extra>"
            )
        )
    )

    figure.add_trace(
        go.Bar(
            x=categories,
            y=[
                values["grid_consumption"],
                0
            ],
            name="Şebekeden Alınan Enerji",
            marker={
                "color": "#2563EB",
                "line": {
                    "color": "#1E3A8A",
                    "width": 0.8
                }
            },
            text=[
                values["grid_consumption"],
                0
            ],
            texttemplate="%{text:,.0f} kWh",
            textposition="inside",
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Şebekeden alınan enerji: "
                "%{y:,.2f} kWh"
                "<extra></extra>"
            )
        )
    )

    figure.add_trace(
        go.Bar(
            x=categories,
            y=[
                0,
                values["exported_energy"]
            ],
            name="Şebekeye Verilen Enerji",
            marker={
                "color": "#F59E0B",
                "line": {
                    "color": "#B45309",
                    "width": 0.8
                }
            },
            text=[
                0,
                values["exported_energy"]
            ],
            texttemplate="%{text:,.0f} kWh",
            textposition="inside",
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Şebekeye verilen enerji: "
                "%{y:,.2f} kWh"
                "<extra></extra>"
            )
        )
    )

    figure.update_layout(
        title={
            "text": (
                "<b>Yıllık Enerji Dengesi</b>"
                "<br>"
                "<sup>"
                "Tüketimin karşılanması ve PV üretiminin "
                "kullanım dağılımı"
                "</sup>"
            ),
            "x": 0.02,
            "xanchor": "left",
            "font": {
                "size": 20,
                "color": "#0F172A"
            }
        },
        barmode="stack",
        bargap=0.38,
        margin={
            "l": 75,
            "r": 35,
            "t": 105,
            "b": 70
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
        title_text="Enerji Akışı",
        showgrid=False,
        showline=True,
        linecolor="#CBD5E1",
        fixedrange=False
    )

    figure.update_yaxes(
        title_text="Yıllık Enerji (kWh)",
        showgrid=True,
        gridcolor="#E2E8F0",
        zeroline=True,
        zerolinecolor="#94A3B8",
        separatethousands=True,
        fixedrange=False
    )

    return figure


def create_simulation_performance_chart(
    values
):
    categories = [
        "Öz Yeterlilik",
        "PV Öz Tüketimi",
        "Gün Sonu Batarya SOC"
    ]

    percentages = [
        values[
            "simulation_self_sufficiency"
        ],
        values[
            "simulation_pv_self_consumption"
        ],
        values[
            "simulation_final_soc"
        ]
    ]

    colors = [
        "#16A34A",
        "#2563EB",
        "#7C3AED"
    ]

    figure = go.Figure()

    figure.add_trace(
        go.Bar(
            x=categories,
            y=percentages,
            marker={
                "color": colors,
                "line": {
                    "color": "#475569",
                    "width": 0.7
                }
            },
            text=percentages,
            texttemplate="%{text:.1f}%",
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                "<b>%{x}</b><br>"
                "%{y:.2f}%"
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
                "<b>24 Saatlik Simülasyon Performansı</b>"
                "<br>"
                "<sup>"
                "Temsilî gün için yenilenebilir enerji "
                "ve batarya göstergeleri"
                "</sup>"
            ),
            "x": 0.02,
            "xanchor": "left",
            "font": {
                "size": 20,
                "color": "#0F172A"
            }
        },
        bargap=0.42,
        margin={
            "l": 75,
            "r": 35,
            "t": 105,
            "b": 90
        },
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#F8FAFC",
        showlegend=False,
        hovermode="x",
        font={
            "family": (
                "Arial, Helvetica, sans-serif"
            ),
            "size": 13,
            "color": "#334155"
        }
    )

    figure.update_xaxes(
        title_text="Performans Göstergesi",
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


def create_economic_summary_chart(values):
    categories = [
        "Toplam Yatırım",
        "Yıllık Tasarruf",
        "Net Bugünkü Değer",
        "Ömür Boyu Net Kazanç"
    ]

    money_values = [
        values["total_investment"],
        values["annual_savings"],
        values["economic_npv"],
        values["lifetime_net_profit"]
    ]

    bar_colors = [
        (
            "#16A34A"
            if value >= 0
            else "#DC2626"
        )
        for value in money_values
    ]

    figure = go.Figure()

    figure.add_trace(
        go.Bar(
            x=categories,
            y=money_values,
            name="Ekonomik Değer",
            marker={
                "color": bar_colors,
                "line": {
                    "color": "#475569",
                    "width": 0.7
                }
            },
            text=money_values,
            texttemplate="%{text:,.0f} TL",
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                "<b>%{x}</b><br>"
                "%{y:,.2f} TL"
                "<extra></extra>"
            )
        )
    )

    figure.add_hline(
        y=0,
        line_width=2,
        line_dash="dot",
        line_color="#0F172A"
    )

    figure.update_layout(
        title={
            "text": (
                "<b>Ekonomik Fizibilite Özeti</b>"
                "<br>"
                "<sup>"
                "Yatırım, tasarruf ve uzun dönem "
                "ekonomik göstergeler"
                "</sup>"
            ),
            "x": 0.02,
            "xanchor": "left",
            "font": {
                "size": 20,
                "color": "#0F172A"
            }
        },
        bargap=0.35,
        margin={
            "l": 80,
            "r": 40,
            "t": 105,
            "b": 90
        },
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#F8FAFC",
        hovermode="x",
        showlegend=False,
        font={
            "family": (
                "Arial, Helvetica, sans-serif"
            ),
            "size": 13,
            "color": "#334155"
        }
    )

    figure.update_xaxes(
        title_text="Ekonomik Gösterge",
        showgrid=False,
        showline=True,
        linecolor="#CBD5E1",
        tickangle=-10,
        fixedrange=False
    )

    figure.update_yaxes(
        title_text="Tutar (TL)",
        showgrid=True,
        gridcolor="#E2E8F0",
        zeroline=False,
        separatethousands=True,
        fixedrange=False
    )

    return figure


def calculate_project_completion(
    project,
    values
):
    checks = [
        {
            "name": "Genel Bilgiler",
            "complete": bool(
                project.get("project_name")
                and project.get("project_type")
                and values[
                    "annual_consumption"
                ] > 0
            )
        },
        {
            "name": "Konum",
            "complete": bool(
                project.get(
                    "location_confirmed",
                    False
                )
            )
        },
        {
            "name": "PV Analizi",
            "complete": (
                values["pv_production"] > 0
                and values["pv_power_kwp"] > 0
            )
        },
        {
            "name": "Batarya Analizi",
            "complete": (
                values[
                    "battery_capacity"
                ] > 0
            )
        },
        {
            "name": "Şebeke Analizi",
            "complete": (
                values[
                    "annual_consumption"
                ] > 0
                and (
                    project.get(
                        "annual_cost_before_pv"
                    ) is not None
                    or bool(
                        st.session_state.get(
                            "grid_result"
                        )
                    )
                )
            )
        },
        {
            "name": "Simülasyon",
            "complete": values[
                "simulation_present"
            ]
        },
        {
            "name": "Ekonomik Analiz",
            "complete": (
                values[
                    "total_investment"
                ] > 0
                and (
                    project.get(
                        "economic_npv"
                    ) is not None
                    or bool(
                        st.session_state.get(
                            "economics_result"
                        )
                    )
                )
            )
        }
    ]

    completed_count = sum(
        1
        for check in checks
        if check["complete"]
    )

    completion_percent = (
        completed_count
        / len(checks)
    ) * 100

    return checks, completion_percent


def show_dashboard():
    project = get_project()

    values = get_dashboard_values(
        project
    )

    st.title(
        "⚡ Microgrid Pro Dashboard"
    )

    st.write(
        "Mikroşebeke projesinin teknik, enerji, "
        "simülasyon ve ekonomik sonuçlarını tek "
        "ekranda görüntüle."
    )

    st.divider()

    st.subheader(
        "📌 Proje Özeti"
    )

    project_name = (
        project.get("project_name")
        or "İsimsiz Proje"
    )

    city = (
        project.get("city")
        or "-"
    )

    project_type = (
        project.get("project_type")
        or "-"
    )

    st.info(
        f"""
**Proje:** {project_name}

**Proje Türü:** {project_type}

**Konum:** {city}

**Müşteri:** {project.get("customer") or "-"}
"""
    )

    st.divider()

    st.subheader(
        "📊 Temel Performans Göstergeleri"
    )

    metric_col1, metric_col2, metric_col3, metric_col4 = (
        st.columns(4)
    )

    with metric_col1:
        st.metric(
            "Yıllık Tüketim",
            format_energy(
                values[
                    "annual_consumption"
                ]
            )
        )

    with metric_col2:
        st.metric(
            "Yıllık PV Üretimi",
            format_energy(
                values[
                    "pv_production"
                ]
            )
        )

    with metric_col3:
        st.metric(
            "Batarya Kapasitesi",
            (
                f"{values['battery_capacity']:,.1f} kWh"
                if values[
                    "battery_capacity"
                ] > 0
                else "-"
            )
        )

    with metric_col4:
        st.metric(
            "Yıllık Tasarruf",
            (
                format_money(
                    values[
                        "annual_savings"
                    ]
                )
                if values[
                    "annual_savings"
                ] > 0
                else "-"
            )
        )

    second_col1, second_col2, second_col3, second_col4 = (
        st.columns(4)
    )

    with second_col1:
        st.metric(
            "PV Kurulu Gücü",
            (
                f"{values['pv_power_kwp']:,.2f} kWp"
                if values[
                    "pv_power_kwp"
                ] > 0
                else "-"
            )
        )

    with second_col2:
        st.metric(
            "Kritik Yük",
            (
                f"{values['critical_load']:,.2f} kW"
                if values[
                    "critical_load"
                ] > 0
                else "-"
            )
        )

    with second_col3:
        st.metric(
            "Şebeke Bağımlılığı",
            (
                f"%{values['grid_dependency']:.1f}"
                if values[
                    "annual_consumption"
                ] > 0
                else "-"
            )
        )

    with second_col4:
        st.metric(
            "Basit Geri Ödeme",
            format_payback(
                values[
                    "simple_payback"
                ]
            )
        )

    st.divider()

    st.subheader(
        "✅ Proje Tamamlanma Durumu"
    )

    checks, completion_percent = (
        calculate_project_completion(
            project,
            values
        )
    )

    st.progress(
        completion_percent / 100,
        text=(
            "Proje tamamlanma oranı: "
            f"%{completion_percent:.0f}"
        )
    )

    status_columns = st.columns(
        4
    )

    for index, check in enumerate(
        checks
    ):
        with status_columns[
            index % 4
        ]:
            if check["complete"]:
                st.success(
                    f"✅ {check['name']}"
                )

            else:
                st.warning(
                    f"⏳ {check['name']}"
                )

    st.divider()

    st.subheader(
        "⚖️ Enerji Akış Analizi"
    )

    has_energy_data = (
        values[
            "annual_consumption"
        ] > 0
        or values[
            "pv_production"
        ] > 0
    )

    if has_energy_data:
        energy_figure = (
            create_energy_balance_chart(
                values
            )
        )

        render_professional_chart(
            figure=energy_figure,
            chart_key=(
                "dashboard_energy_balance_chart"
            ),
            filename=(
                "microgrid_pro_yillik_enerji_dengesi"
            ),
            normal_height=480,
            large_height=760,
            help_text=(
                "İlk sütun tüketimin PV ve şebeke "
                "tarafından nasıl karşılandığını, ikinci "
                "sütun PV üretiminin tesiste kullanım ve "
                "şebekeye aktarım dağılımını gösterir."
            )
        )

        energy_col1, energy_col2, energy_col3 = (
            st.columns(3)
        )

        with energy_col1:
            st.metric(
                "Tesiste Kullanılan PV",
                format_energy(
                    values[
                        "self_consumed_pv"
                    ]
                )
            )

        with energy_col2:
            st.metric(
                "Şebekeden Alınan",
                format_energy(
                    values[
                        "grid_consumption"
                    ]
                )
            )

        with energy_col3:
            st.metric(
                "Şebekeye Verilen",
                format_energy(
                    values[
                        "exported_energy"
                    ]
                )
            )

    else:
        st.warning(
            "Enerji dengesi grafiği için önce "
            "PV ve şebeke analizlerini tamamla."
        )

    st.divider()

    st.subheader(
        "🔄 Simülasyon Performansı"
    )

    if values[
        "simulation_present"
    ]:
        simulation_figure = (
            create_simulation_performance_chart(
                values
            )
        )

        render_professional_chart(
            figure=simulation_figure,
            chart_key=(
                "dashboard_simulation_performance_chart"
            ),
            filename=(
                "microgrid_pro_simulasyon_performansi"
            ),
            normal_height=470,
            large_height=740,
            help_text=(
                "Grafik temsilî 24 saatlik simülasyondaki "
                "öz yeterlilik, PV öz tüketimi ve gün sonu "
                "batarya doluluk oranını gösterir."
            )
        )

        sim_col1, sim_col2, sim_col3, sim_col4 = (
            st.columns(4)
        )

        with sim_col1:
            st.metric(
                "Şebekeden Alınan",
                (
                    f"{values['simulation_grid_import']:,.2f} "
                    "kWh"
                )
            )

        with sim_col2:
            st.metric(
                "Şebekeye Verilen",
                (
                    f"{values['simulation_grid_export']:,.2f} "
                    "kWh"
                )
            )

        with sim_col3:
            st.metric(
                "Karşılanamayan Yük",
                (
                    f"{values['simulation_unmet_load']:,.2f} "
                    "kWh"
                )
            )

        with sim_col4:
            st.metric(
                "Eşdeğer Günlük Çevrim",
                (
                    f"{values['simulation_cycle_count']:.3f}"
                )
            )

        if values[
            "simulation_unmet_load"
        ] > 0:
            st.error(
                "Temsilî günde karşılanamayan yük "
                "bulunuyor. PV gücü, batarya kapasitesi "
                "veya çalışma ayarları incelenmelidir."
            )

        elif values[
            "simulation_self_sufficiency"
        ] >= 80:
            st.success(
                "Temsilî günlük simülasyonda sistem "
                "yüksek öz yeterlilik sağlıyor."
            )

        elif values[
            "simulation_self_sufficiency"
        ] >= 50:
            st.info(
                "PV ve batarya sistemi günlük şebeke "
                "bağımlılığını önemli ölçüde azaltıyor."
            )

        else:
            st.warning(
                "Temsilî günlük simülasyonda öz yeterlilik "
                "düşük görünüyor. Sistem boyutlandırması "
                "yeniden incelenebilir."
            )

    else:
        st.warning(
            "Simülasyon performansını görmek için "
            "Simülasyon modülünü çalıştırıp sonuçları "
            "projeye kaydet."
        )

    st.divider()

    st.subheader(
        "💰 Ekonomik Performans"
    )

    has_economic_data = (
        values[
            "total_investment"
        ] > 0
        or values[
            "annual_savings"
        ] > 0
        or values[
            "economic_npv"
        ] != 0
    )

    if has_economic_data:
        economic_figure = (
            create_economic_summary_chart(
                values
            )
        )

        render_professional_chart(
            figure=economic_figure,
            chart_key=(
                "dashboard_economic_summary_chart"
            ),
            filename=(
                "microgrid_pro_ekonomik_fizibilite_ozeti"
            ),
            normal_height=480,
            large_height=760,
            help_text=(
                "Yeşil sütunlar pozitif, kırmızı sütunlar "
                "negatif ekonomik değerleri gösterir."
            )
        )

        economic_col1, economic_col2, economic_col3, economic_col4 = (
            st.columns(4)
        )

        with economic_col1:
            st.metric(
                "Toplam Yatırım",
                format_money(
                    values[
                        "total_investment"
                    ]
                )
            )

        with economic_col2:
            st.metric(
                "Net Bugünkü Değer",
                format_money(
                    values[
                        "economic_npv"
                    ]
                )
            )

        with economic_col3:
            st.metric(
                "Toplam ROI",
                (
                    f"%{values['economic_roi']:.1f}"
                )
            )

        with economic_col4:
            st.metric(
                "Ömür Boyu Net Kazanç",
                format_money(
                    values[
                        "lifetime_net_profit"
                    ]
                )
            )

        if values[
            "economic_npv"
        ] > 0:
            st.success(
                "Ekonomik analiz sonucunda "
                "NPV pozitif görünüyor."
            )

        elif values[
            "economic_npv"
        ] < 0:
            st.warning(
                "Ekonomik analiz sonucunda NPV negatif "
                "görünüyor. Maliyet ve tasarruf "
                "varsayımları incelenmelidir."
            )

    else:
        st.warning(
            "Ekonomik performans grafiği için önce "
            "Ekonomik Analiz modülünü tamamla."
        )

    st.divider()

    st.caption(
        "Dashboard değerleri proje verilerinden ve "
        "aktif analiz sonuçlarından otomatik olarak alınır."
    )