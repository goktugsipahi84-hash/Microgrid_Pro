from __future__ import annotations

import html
import io
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

try:
    from pypdf import PdfReader, PdfWriter

except ImportError:
    try:
        from PyPDF2 import PdfReader, PdfWriter

    except ImportError:
        PdfReader = None
        PdfWriter = None

from utils import pdf_generator as base_pdf_generator


BRAND_BLUE = colors.HexColor("#1D4ED8")
BRAND_DARK = colors.HexColor("#0F172A")
LIGHT_BLUE = colors.HexColor("#EFF6FF")
LIGHT_GRAY = colors.HexColor("#F8FAFC")
MID_GRAY = colors.HexColor("#CBD5E1")
TEXT_GRAY = colors.HexColor("#475569")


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
    12: "Aralık",
}


def safe_float(
    value: Any,
    default: float = 0.0,
) -> float:
    try:
        if value is None or value == "":
            return default

        return float(value)

    except (TypeError, ValueError):
        return default


def first_numeric(
    data: Dict[str, Any],
    keys: List[str],
    default: float = 0.0,
) -> float:
    for key in keys:
        value = data.get(key)

        if value is None or value == "":
            continue

        try:
            return float(value)

        except (TypeError, ValueError):
            continue

    return default


def first_value(
    data: Dict[str, Any],
    keys: List[str],
    default: Any = None,
) -> Any:
    for key in keys:
        value = data.get(key)

        if value is not None and value != "":
            return value

    return default


def create_image_buffer(
    figure,
) -> io.BytesIO:
    buffer = io.BytesIO()

    figure.tight_layout()

    figure.savefig(
        buffer,
        format="png",
        dpi=175,
        bbox_inches="tight",
        facecolor="white",
    )

    plt.close(figure)

    buffer.seek(0)

    return buffer


def get_monthly_pv_data(
    solar_result: Dict[str, Any],
) -> Tuple[List[str], List[float]]:
    monthly_data = (
        solar_result.get("monthly_data")
        or solar_result.get("monthly_results")
        or solar_result.get("monthly_energy")
        or solar_result.get("months")
        or []
    )

    labels: List[str] = []
    energy_values: List[float] = []

    if isinstance(monthly_data, dict):
        converted_data = []

        for month_key, month_value in monthly_data.items():
            if isinstance(month_value, dict):
                item = dict(month_value)
                item.setdefault(
                    "month",
                    month_key,
                )

            else:
                item = {
                    "month": month_key,
                    "energy_kwh": month_value,
                }

            converted_data.append(item)

        monthly_data = converted_data

    if not isinstance(monthly_data, list):
        return labels, energy_values

    for index, item in enumerate(monthly_data):
        if isinstance(item, (int, float)):
            month_number = index + 1

            labels.append(
                MONTH_NAMES.get(
                    month_number,
                    str(month_number),
                )
            )

            energy_values.append(
                float(item)
            )

            continue

        if not isinstance(item, dict):
            continue

        month_value = first_value(
            item,
            [
                "month_name",
                "name",
                "month",
                "month_number",
            ],
            index + 1,
        )

        month_number = None

        try:
            month_number = int(
                float(month_value)
            )

        except (TypeError, ValueError):
            month_number = None

        if month_number in MONTH_NAMES:
            month_label = MONTH_NAMES[
                month_number
            ]

        else:
            month_label = str(
                month_value
            )

        energy = first_numeric(
            item,
            [
                "energy_kwh",
                "monthly_energy_kwh",
                "pv_energy_kwh",
                "production_kwh",
                "energy",
                "E_m",
            ],
            0.0,
        )

        labels.append(
            month_label
        )

        energy_values.append(
            energy
        )

    return labels, energy_values


def create_monthly_pv_chart(
    solar_result: Dict[str, Any],
) -> Optional[io.BytesIO]:
    labels, energy_values = (
        get_monthly_pv_data(
            solar_result
        )
    )

    if not labels or not any(
        value > 0
        for value in energy_values
    ):
        return None

    figure, axis = plt.subplots(
        figsize=(10.5, 5.6)
    )

    bars = axis.bar(
        labels,
        energy_values,
        color="#F59E0B",
        edgecolor="#B45309",
        linewidth=0.7,
    )

    axis.set_title(
        "Aylık PV Enerji Üretimi",
        fontsize=16,
        fontweight="bold",
        pad=16,
    )

    axis.set_xlabel(
        "Ay"
    )

    axis.set_ylabel(
        "Enerji Üretimi (kWh)"
    )

    axis.grid(
        axis="y",
        alpha=0.25,
    )

    axis.tick_params(
        axis="x",
        rotation=25,
    )

    for bar, value in zip(
        bars,
        energy_values,
    ):
        axis.text(
            bar.get_x()
            + bar.get_width() / 2,
            bar.get_height(),
            f"{value:,.0f}",
            ha="center",
            va="bottom",
            fontsize=8,
        )

    return create_image_buffer(
        figure
    )


def get_simulation_rows(
    simulation_result: Dict[str, Any],
) -> List[Dict[str, Any]]:
    rows = (
        simulation_result.get(
            "hourly_rows"
        )
        or simulation_result.get(
            "hourly_data"
        )
        or simulation_result.get(
            "rows"
        )
        or simulation_result.get(
            "results"
        )
        or []
    )

    if not isinstance(rows, list):
        return []

    return [
        item
        for item in rows
        if isinstance(item, dict)
    ]


def create_simulation_energy_chart(
    simulation_result: Dict[str, Any],
) -> Optional[io.BytesIO]:
    rows = get_simulation_rows(
        simulation_result
    )

    if not rows:
        return None

    hours = []
    load_values = []
    pv_values = []
    grid_import_values = []
    grid_export_values = []

    for index, row in enumerate(rows):
        hour = first_value(
            row,
            [
                "hour",
                "time",
                "hour_label",
            ],
            index,
        )

        hours.append(
            str(hour)
        )

        load_values.append(
            first_numeric(
                row,
                [
                    "load_kwh",
                    "load_kw",
                    "load_energy_kwh",
                    "demand_kwh",
                    "consumption_kwh",
                ],
            )
        )

        pv_values.append(
            first_numeric(
                row,
                [
                    "pv_kwh",
                    "pv_kw",
                    "pv_energy_kwh",
                    "pv_production_kwh",
                ],
            )
        )

        grid_import_values.append(
            first_numeric(
                row,
                [
                    "grid_import_kwh",
                    "grid_import_kw",
                    "grid_consumption_kwh",
                ],
            )
        )

        grid_export_values.append(
            first_numeric(
                row,
                [
                    "grid_export_kwh",
                    "grid_export_kw",
                    "exported_energy_kwh",
                ],
            )
        )

    if not any(load_values) and not any(
        pv_values
    ):
        return None

    figure, axis = plt.subplots(
        figsize=(10.5, 5.6)
    )

    axis.plot(
        hours,
        load_values,
        marker="o",
        linewidth=2.2,
        markersize=4,
        label="Yük",
        color="#DC2626",
    )

    axis.plot(
        hours,
        pv_values,
        marker="o",
        linewidth=2.2,
        markersize=4,
        label="PV Üretimi",
        color="#F59E0B",
    )

    if any(
        value > 0
        for value in grid_import_values
    ):
        axis.plot(
            hours,
            grid_import_values,
            linewidth=2,
            label="Şebekeden Alınan",
            color="#2563EB",
        )

    if any(
        value > 0
        for value in grid_export_values
    ):
        axis.plot(
            hours,
            grid_export_values,
            linewidth=1.8,
            linestyle="--",
            label="Şebekeye Verilen",
            color="#16A34A",
        )

    axis.set_title(
        "24 Saatlik Enerji Akışı",
        fontsize=16,
        fontweight="bold",
        pad=16,
    )

    axis.set_xlabel(
        "Saat"
    )

    axis.set_ylabel(
        "Saatlik Enerji / Güç"
    )

    axis.grid(
        alpha=0.25
    )

    axis.legend(
        loc="upper left",
        ncol=2,
    )

    axis.tick_params(
        axis="x",
        rotation=45,
    )

    return create_image_buffer(
        figure
    )


def create_battery_soc_chart(
    simulation_result: Dict[str, Any],
) -> Optional[io.BytesIO]:
    rows = get_simulation_rows(
        simulation_result
    )

    if not rows:
        return None

    hours = []
    charge_values = []
    discharge_values = []
    soc_values = []

    for index, row in enumerate(rows):
        hour = first_value(
            row,
            [
                "hour",
                "time",
                "hour_label",
            ],
            index,
        )

        hours.append(
            str(hour)
        )

        charge_values.append(
            first_numeric(
                row,
                [
                    "battery_charge_kwh",
                    "battery_charge_kw",
                    "charge_kwh",
                ],
            )
        )

        discharge_values.append(
            first_numeric(
                row,
                [
                    "battery_discharge_kwh",
                    "battery_discharge_kw",
                    "discharge_kwh",
                ],
            )
        )

        soc_values.append(
            first_numeric(
                row,
                [
                    "soc_percent",
                    "battery_soc_percent",
                    "soc",
                ],
            )
        )

    if (
        not any(charge_values)
        and not any(discharge_values)
        and not any(soc_values)
    ):
        return None

    figure, energy_axis = plt.subplots(
        figsize=(10.5, 5.6)
    )

    charge_bars = energy_axis.bar(
        hours,
        charge_values,
        label="Batarya Şarjı",
        color="#16A34A",
        alpha=0.75,
    )

    discharge_bars = energy_axis.bar(
        hours,
        [
            -value
            for value in discharge_values
        ],
        label="Batarya Deşarjı",
        color="#DC2626",
        alpha=0.75,
    )

    soc_axis = energy_axis.twinx()

    soc_axis.plot(
        hours,
        soc_values,
        color="#7C3AED",
        linewidth=2.7,
        marker="o",
        markersize=4,
        label="Batarya SOC",
    )

    energy_axis.axhline(
        0,
        color="#475569",
        linewidth=0.8,
    )

    energy_axis.set_title(
        "Batarya Çalışması ve Doluluk Oranı",
        fontsize=16,
        fontweight="bold",
        pad=16,
    )

    energy_axis.set_xlabel(
        "Saat"
    )

    energy_axis.set_ylabel(
        "Şarj / Deşarj Enerjisi"
    )

    soc_axis.set_ylabel(
        "Batarya SOC (%)"
    )

    soc_axis.set_ylim(
        0,
        105,
    )

    energy_axis.grid(
        axis="y",
        alpha=0.25,
    )

    energy_axis.tick_params(
        axis="x",
        rotation=45,
    )

    handles_1, labels_1 = (
        energy_axis.get_legend_handles_labels()
    )

    handles_2, labels_2 = (
        soc_axis.get_legend_handles_labels()
    )

    energy_axis.legend(
        handles_1 + handles_2,
        labels_1 + labels_2,
        loc="upper left",
        ncol=3,
    )

    _ = charge_bars
    _ = discharge_bars

    return create_image_buffer(
        figure
    )


def get_cash_flow_rows(
    economics_result: Dict[str, Any],
) -> List[Dict[str, Any]]:
    rows = (
        economics_result.get(
            "cash_flow_rows"
        )
        or economics_result.get(
            "cash_flows"
        )
        or economics_result.get(
            "annual_cash_flows"
        )
        or []
    )

    if not isinstance(rows, list):
        return []

    return [
        item
        for item in rows
        if isinstance(item, dict)
    ]


def create_economic_cash_flow_chart(
    economics_result: Dict[str, Any],
) -> Optional[io.BytesIO]:
    rows = get_cash_flow_rows(
        economics_result
    )

    if not rows:
        return None

    years = []
    net_cash_flows = []
    cumulative_flows = []

    running_total = 0.0

    for index, row in enumerate(rows):
        year = first_value(
            row,
            [
                "year",
                "analysis_year",
            ],
            index,
        )

        net_cash_flow = first_numeric(
            row,
            [
                "net_cash_flow",
                "annual_net_cash_flow",
                "cash_flow",
                "net_flow",
            ],
        )

        cumulative_value = first_value(
            row,
            [
                "cumulative_cash_flow",
                "cumulative_flow",
                "cumulative_net_cash_flow",
            ],
            None,
        )

        if cumulative_value is None:
            running_total += net_cash_flow
            cumulative_value = running_total

        else:
            cumulative_value = safe_float(
                cumulative_value
            )

            running_total = cumulative_value

        years.append(
            str(year)
        )

        net_cash_flows.append(
            net_cash_flow
        )

        cumulative_flows.append(
            cumulative_value
        )

    if not any(net_cash_flows) and not any(
        cumulative_flows
    ):
        return None

    figure, cash_axis = plt.subplots(
        figsize=(10.5, 5.6)
    )

    bar_colors = [
        "#16A34A"
        if value >= 0
        else "#DC2626"
        for value in net_cash_flows
    ]

    cash_axis.bar(
        years,
        net_cash_flows,
        color=bar_colors,
        alpha=0.78,
        label="Yıllık Net Nakit Akışı",
    )

    cumulative_axis = cash_axis.twinx()

    cumulative_axis.plot(
        years,
        cumulative_flows,
        color="#2563EB",
        linewidth=2.8,
        marker="o",
        markersize=4,
        label="Kümülatif Nakit Akışı",
    )

    cash_axis.axhline(
        0,
        color="#0F172A",
        linewidth=0.9,
    )

    cumulative_axis.axhline(
        0,
        color="#64748B",
        linewidth=0.8,
        linestyle="--",
    )

    cash_axis.set_title(
        "Proje Nakit Akışı",
        fontsize=16,
        fontweight="bold",
        pad=16,
    )

    cash_axis.set_xlabel(
        "Analiz Yılı"
    )

    cash_axis.set_ylabel(
        "Yıllık Net Nakit Akışı (TL)"
    )

    cumulative_axis.set_ylabel(
        "Kümülatif Nakit Akışı (TL)"
    )

    cash_axis.grid(
        axis="y",
        alpha=0.25,
    )

    cash_axis.tick_params(
        axis="x",
        rotation=45,
    )

    handles_1, labels_1 = (
        cash_axis.get_legend_handles_labels()
    )

    handles_2, labels_2 = (
        cumulative_axis.get_legend_handles_labels()
    )

    cash_axis.legend(
        handles_1 + handles_2,
        labels_1 + labels_2,
        loc="upper left",
    )

    return create_image_buffer(
        figure
    )


def get_scenarios(
    scenario_result: Dict[str, Any],
) -> List[Dict[str, Any]]:
    scenarios = scenario_result.get(
        "scenarios",
        []
    )

    if not isinstance(scenarios, list):
        return []

    return [
        item
        for item in scenarios
        if isinstance(item, dict)
    ]


def create_scenario_energy_chart(
    scenario_result: Dict[str, Any],
) -> Optional[io.BytesIO]:
    scenarios = get_scenarios(
        scenario_result
    )

    if not scenarios:
        return None

    names = [
        str(
            item.get(
                "name",
                f"Senaryo {index + 1}",
            )
        )
        for index, item in enumerate(
            scenarios
        )
    ]

    self_sufficiency = [
        safe_float(
            item.get(
                "self_sufficiency_percent"
            )
        )
        for item in scenarios
    ]

    pv_self_consumption = [
        safe_float(
            item.get(
                "pv_self_consumption_percent"
            )
        )
        for item in scenarios
    ]

    grid_dependency = [
        safe_float(
            item.get(
                "grid_dependency_percent"
            )
        )
        for item in scenarios
    ]

    x_values = list(
        range(len(names))
    )

    bar_width = 0.24

    figure, axis = plt.subplots(
        figsize=(10.5, 5.6)
    )

    axis.bar(
        [
            value - bar_width
            for value in x_values
        ],
        self_sufficiency,
        width=bar_width,
        label="Öz Yeterlilik",
        color="#16A34A",
    )

    axis.bar(
        x_values,
        pv_self_consumption,
        width=bar_width,
        label="PV Öz Tüketimi",
        color="#2563EB",
    )

    axis.bar(
        [
            value + bar_width
            for value in x_values
        ],
        grid_dependency,
        width=bar_width,
        label="Şebeke Bağımlılığı",
        color="#F59E0B",
    )

    axis.set_title(
        "Senaryoların Enerji Performansı",
        fontsize=16,
        fontweight="bold",
        pad=16,
    )

    axis.set_xlabel(
        "Sistem Senaryosu"
    )

    axis.set_ylabel(
        "Oran (%)"
    )

    axis.set_ylim(
        0,
        110,
    )

    axis.set_xticks(
        x_values
    )

    axis.set_xticklabels(
        names
    )

    axis.grid(
        axis="y",
        alpha=0.25,
    )

    axis.legend(
        loc="upper center",
        ncol=3,
    )

    return create_image_buffer(
        figure
    )


def create_scenario_economic_chart(
    scenario_result: Dict[str, Any],
) -> Optional[io.BytesIO]:
    scenarios = get_scenarios(
        scenario_result
    )

    if not scenarios:
        return None

    names = [
        str(
            item.get(
                "name",
                f"Senaryo {index + 1}",
            )
        )
        for index, item in enumerate(
            scenarios
        )
    ]

    investments = [
        safe_float(
            item.get(
                "total_investment"
            )
        )
        for item in scenarios
    ]

    npv_values = [
        safe_float(
            item.get(
                "npv"
            )
        )
        for item in scenarios
    ]

    annual_savings = [
        safe_float(
            item.get(
                "annual_savings"
            )
        )
        for item in scenarios
    ]

    x_values = list(
        range(len(names))
    )

    bar_width = 0.34

    figure, money_axis = plt.subplots(
        figsize=(10.5, 5.6)
    )

    money_axis.bar(
        [
            value - bar_width / 2
            for value in x_values
        ],
        investments,
        width=bar_width,
        label="Toplam Yatırım",
        color="#2563EB",
    )

    npv_colors = [
        "#16A34A"
        if value >= 0
        else "#DC2626"
        for value in npv_values
    ]

    money_axis.bar(
        [
            value + bar_width / 2
            for value in x_values
        ],
        npv_values,
        width=bar_width,
        label="Net Bugünkü Değer",
        color=npv_colors,
    )

    savings_axis = money_axis.twinx()

    savings_axis.plot(
        x_values,
        annual_savings,
        color="#F59E0B",
        linewidth=2.8,
        marker="o",
        markersize=7,
        label="Yıllık Tasarruf",
    )

    money_axis.axhline(
        0,
        color="#0F172A",
        linewidth=0.9,
    )

    money_axis.set_title(
        "Senaryoların Ekonomik Karşılaştırması",
        fontsize=16,
        fontweight="bold",
        pad=16,
    )

    money_axis.set_xlabel(
        "Sistem Senaryosu"
    )

    money_axis.set_ylabel(
        "Yatırım ve NPV (TL)"
    )

    savings_axis.set_ylabel(
        "Yıllık Tasarruf (TL)"
    )

    money_axis.set_xticks(
        x_values
    )

    money_axis.set_xticklabels(
        names
    )

    money_axis.grid(
        axis="y",
        alpha=0.25,
    )

    handles_1, labels_1 = (
        money_axis.get_legend_handles_labels()
    )

    handles_2, labels_2 = (
        savings_axis.get_legend_handles_labels()
    )

    money_axis.legend(
        handles_1 + handles_2,
        labels_1 + labels_2,
        loc="upper center",
        ncol=3,
    )

    return create_image_buffer(
        figure
    )


def get_available_visuals(
    solar_result: Optional[
        Dict[str, Any]
    ] = None,
    simulation_result: Optional[
        Dict[str, Any]
    ] = None,
    economics_result: Optional[
        Dict[str, Any]
    ] = None,
    scenario_result: Optional[
        Dict[str, Any]
    ] = None,
) -> List[str]:
    solar_result = solar_result or {}
    simulation_result = (
        simulation_result or {}
    )
    economics_result = (
        economics_result or {}
    )
    scenario_result = (
        scenario_result or {}
    )

    visual_names = []

    labels, energy_values = (
        get_monthly_pv_data(
            solar_result
        )
    )

    if labels and any(
        value > 0
        for value in energy_values
    ):
        visual_names.append(
            "Aylık PV üretimi"
        )

    simulation_rows = (
        get_simulation_rows(
            simulation_result
        )
    )

    if simulation_rows:
        visual_names.append(
            "24 saatlik enerji akışı"
        )

        visual_names.append(
            "Batarya SOC grafiği"
        )

    cash_flow_rows = (
        get_cash_flow_rows(
            economics_result
        )
    )

    if cash_flow_rows:
        visual_names.append(
            "Ekonomik nakit akışı"
        )

    scenarios = get_scenarios(
        scenario_result
    )

    if scenarios:
        visual_names.append(
            "Senaryo enerji karşılaştırması"
        )

        visual_names.append(
            "Senaryo ekonomik karşılaştırması"
        )

    return visual_names


def build_visual_styles():
    base_pdf_generator.register_fonts()

    styles = getSampleStyleSheet()

    font_name = (
        base_pdf_generator.FONT_NAME
    )

    font_bold_name = (
        base_pdf_generator.FONT_BOLD_NAME
    )

    return {
        "title": ParagraphStyle(
            "VisualAppendixTitle",
            parent=styles["Title"],
            fontName=font_bold_name,
            fontSize=22,
            leading=28,
            textColor=BRAND_DARK,
            alignment=TA_LEFT,
            spaceAfter=8,
        ),
        "subtitle": ParagraphStyle(
            "VisualAppendixSubtitle",
            parent=styles["BodyText"],
            fontName=font_name,
            fontSize=10.5,
            leading=15,
            textColor=TEXT_GRAY,
            alignment=TA_LEFT,
            spaceAfter=12,
        ),
        "section": ParagraphStyle(
            "VisualAppendixSection",
            parent=styles["Heading2"],
            fontName=font_bold_name,
            fontSize=15,
            leading=20,
            textColor=BRAND_BLUE,
            alignment=TA_LEFT,
            spaceAfter=8,
        ),
        "normal": ParagraphStyle(
            "VisualAppendixNormal",
            parent=styles["BodyText"],
            fontName=font_name,
            fontSize=9.5,
            leading=14,
            textColor=BRAND_DARK,
            alignment=TA_LEFT,
            spaceAfter=6,
        ),
        "small": ParagraphStyle(
            "VisualAppendixSmall",
            parent=styles["BodyText"],
            fontName=font_name,
            fontSize=8,
            leading=11,
            textColor=TEXT_GRAY,
            alignment=TA_LEFT,
        ),
    }


def draw_visual_page(
    canvas,
    document,
    report_title: str,
) -> None:
    canvas.saveState()

    page_width, page_height = A4

    canvas.setStrokeColor(
        BRAND_BLUE
    )

    canvas.setLineWidth(
        1.2
    )

    canvas.line(
        18 * mm,
        page_height - 16 * mm,
        page_width - 18 * mm,
        page_height - 16 * mm,
    )

    canvas.setFillColor(
        TEXT_GRAY
    )

    canvas.setFont(
        base_pdf_generator.FONT_NAME,
        7.5,
    )

    canvas.drawString(
        18 * mm,
        10 * mm,
        f"{report_title} - Görsel Analiz Eki",
    )

    canvas.drawRightString(
        page_width - 18 * mm,
        10 * mm,
        f"Sayfa {document.page}",
    )

    canvas.restoreState()


def create_visual_appendix_pdf(
    project: Dict[str, Any],
    solar_result: Optional[
        Dict[str, Any]
    ] = None,
    simulation_result: Optional[
        Dict[str, Any]
    ] = None,
    economics_result: Optional[
        Dict[str, Any]
    ] = None,
    scenario_result: Optional[
        Dict[str, Any]
    ] = None,
    report_title: str = (
        "Microgrid Pro Teknik ve Ekonomik "
        "Ön Fizibilite Raporu"
    ),
) -> Optional[bytes]:
    solar_result = solar_result or {}
    simulation_result = (
        simulation_result or {}
    )
    economics_result = (
        economics_result or {}
    )
    scenario_result = (
        scenario_result or {}
    )

    chart_definitions = [
        (
            "Aylık PV Üretimi",
            (
                "PVGIS veya proje üretim analizinden alınan "
                "aylık enerji üretim dağılımı."
            ),
            create_monthly_pv_chart(
                solar_result
            ),
        ),
        (
            "24 Saatlik Enerji Akışı",
            (
                "Temsilî gün için yük, PV üretimi ve "
                "şebeke enerji alışverişi."
            ),
            create_simulation_energy_chart(
                simulation_result
            ),
        ),
        (
            "Batarya Çalışması ve SOC",
            (
                "Bataryanın saatlik şarj, deşarj ve "
                "doluluk oranı değişimi."
            ),
            create_battery_soc_chart(
                simulation_result
            ),
        ),
        (
            "Ekonomik Nakit Akışı",
            (
                "Projenin yıllık ve kümülatif nakit "
                "akışı görünümü."
            ),
            create_economic_cash_flow_chart(
                economics_result
            ),
        ),
        (
            "Senaryo Enerji Performansı",
            (
                "Karşılaştırılan senaryoların öz yeterlilik, "
                "PV öz tüketimi ve şebeke bağımlılığı."
            ),
            create_scenario_energy_chart(
                scenario_result
            ),
        ),
        (
            "Senaryo Ekonomik Karşılaştırması",
            (
                "Karşılaştırılan senaryoların yatırım, NPV "
                "ve yıllık tasarruf değerleri."
            ),
            create_scenario_economic_chart(
                scenario_result
            ),
        ),
    ]

    available_charts = [
        item
        for item in chart_definitions
        if item[2] is not None
    ]

    if not available_charts:
        return None

    styles = build_visual_styles()

    buffer = io.BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=22 * mm,
        bottomMargin=18 * mm,
        title=(
            f"{report_title} - Görsel Analiz Eki"
        ),
        author="Microgrid Pro",
        subject=(
            "Mikroşebeke görsel analiz sonuçları"
        ),
    )

    story = []

    story.append(
        Paragraph(
            "Görsel Analiz Eki",
            styles["title"],
        )
    )

    project_name = (
        project.get("project_name")
        or "İsimsiz Proje"
    )

    generated_at = datetime.now().strftime(
        "%d.%m.%Y %H:%M"
    )

    story.append(
        Paragraph(
            (
                "Bu bölüm, Microgrid Pro analizlerinden "
                "üretilen grafiklerin profesyonel rapor "
                "görünümünde sunulduğu görsel ektir."
            ),
            styles["subtitle"],
        )
    )

    summary_table = Table(
        [
            [
                Paragraph(
                    "<b>Proje</b>",
                    styles["normal"],
                ),
                Paragraph(
                    html.escape(str(project_name)),
                    styles["normal"],
                ),
            ],
            [
                Paragraph(
                    "<b>Oluşturma Tarihi</b>",
                    styles["normal"],
                ),
                Paragraph(
                    generated_at,
                    styles["normal"],
                ),
            ],
            [
                Paragraph(
                    "<b>Grafik Sayısı</b>",
                    styles["normal"],
                ),
                Paragraph(
                    str(
                        len(
                            available_charts
                        )
                    ),
                    styles["normal"],
                ),
            ],
        ],
        colWidths=[
            48 * mm,
            128 * mm,
        ],
    )

    summary_table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (0, -1),
                    LIGHT_BLUE,
                ),
                (
                    "ROWBACKGROUNDS",
                    (1, 0),
                    (1, -1),
                    [
                        colors.white,
                        LIGHT_GRAY,
                    ],
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    MID_GRAY,
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP",
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    7,
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    7,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
            ]
        )
    )

    story.append(
        summary_table
    )

    story.append(
        Spacer(
            1,
            10,
        )
    )

    for index, (
        title,
        description,
        image_buffer,
    ) in enumerate(available_charts):
        if index > 0:
            story.append(
                PageBreak()
            )

        story.append(
            Paragraph(
                title,
                styles["section"],
            )
        )

        story.append(
            Paragraph(
                description,
                styles["normal"],
            )
        )

        story.append(
            Spacer(
                1,
                5,
            )
        )

        chart_image = Image(
            image_buffer,
            width=176 * mm,
            height=96 * mm,
        )

        chart_image.hAlign = "CENTER"

        story.append(
            chart_image
        )

        story.append(
            Spacer(
                1,
                7,
            )
        )

        story.append(
            Paragraph(
                (
                    "Grafik, uygulamadaki aktif analiz "
                    "sonuçlarından otomatik oluşturulmuştur. "
                    "Girdi değerleri değiştirildiğinde raporun "
                    "yeniden hazırlanması gerekir."
                ),
                styles["small"],
            )
        )

    document.build(
        story,
        onFirstPage=(
            lambda canvas, doc: (
                draw_visual_page(
                    canvas,
                    doc,
                    report_title,
                )
            )
        ),
        onLaterPages=(
            lambda canvas, doc: (
                draw_visual_page(
                    canvas,
                    doc,
                    report_title,
                )
            )
        ),
    )

    appendix_bytes = buffer.getvalue()

    buffer.close()

    return appendix_bytes


def merge_pdf_bytes(
    base_pdf_bytes: bytes,
    appendix_pdf_bytes: bytes,
) -> bytes:
    if PdfReader is None or PdfWriter is None:
        raise ImportError(
            "PDF dosyalarını birleştirmek için "
            "'pypdf' paketi gerekli. Terminalde "
            "'pip install pypdf' komutunu çalıştır."
        )

    writer = PdfWriter()

    base_reader = PdfReader(
        io.BytesIO(
            base_pdf_bytes
        )
    )

    appendix_reader = PdfReader(
        io.BytesIO(
            appendix_pdf_bytes
        )
    )

    for page in base_reader.pages:
        writer.add_page(
            page
        )

    for page in appendix_reader.pages:
        writer.add_page(
            page
        )

    writer.add_metadata(
        {
            "/Title": (
                "Microgrid Pro Teknik ve Ekonomik "
                "Ön Fizibilite Raporu"
            ),
            "/Author": "Microgrid Pro",
            "/Subject": (
                "Mikroşebeke teknik, ekonomik "
                "ve görsel analiz raporu"
            ),
        }
    )

    output_buffer = io.BytesIO()

    writer.write(
        output_buffer
    )

    result = output_buffer.getvalue()

    output_buffer.close()

    return result


def create_enhanced_project_pdf(
    project: Dict[str, Any],
    solar_result: Optional[
        Dict[str, Any]
    ] = None,
    battery_result: Optional[
        Dict[str, Any]
    ] = None,
    grid_result: Optional[
        Dict[str, Any]
    ] = None,
    simulation_result: Optional[
        Dict[str, Any]
    ] = None,
    economics_result: Optional[
        Dict[str, Any]
    ] = None,
    scenario_result: Optional[
        Dict[str, Any]
    ] = None,
    report_title: str = (
        "Microgrid Pro Teknik ve Ekonomik "
        "Ön Fizibilite Raporu"
    ),
) -> bytes:
    solar_result = solar_result or {}
    battery_result = (
        battery_result or {}
    )
    grid_result = grid_result or {}
    simulation_result = (
        simulation_result or {}
    )
    economics_result = (
        economics_result or {}
    )
    scenario_result = (
        scenario_result or {}
    )

    base_pdf_bytes = (
        base_pdf_generator.create_project_pdf(
            project=project,
            solar_result=solar_result,
            battery_result=battery_result,
            grid_result=grid_result,
            simulation_result=(
                simulation_result
            ),
            economics_result=(
                economics_result
            ),
            report_title=report_title,
        )
    )

    appendix_pdf_bytes = (
        create_visual_appendix_pdf(
            project=project,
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
            report_title=report_title,
        )
    )

    if not appendix_pdf_bytes:
        return base_pdf_bytes

    return merge_pdf_bytes(
        base_pdf_bytes=base_pdf_bytes,
        appendix_pdf_bytes=(
            appendix_pdf_bytes
        ),
    )