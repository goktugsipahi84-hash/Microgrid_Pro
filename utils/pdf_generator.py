from __future__ import annotations

import html
import io
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


BRAND_BLUE = colors.HexColor("#1D4ED8")
BRAND_DARK = colors.HexColor("#0F172A")
LIGHT_BLUE = colors.HexColor("#EFF6FF")
LIGHT_GRAY = colors.HexColor("#F8FAFC")
MID_GRAY = colors.HexColor("#CBD5E1")
TEXT_GRAY = colors.HexColor("#475569")
WARNING_BG = colors.HexColor("#FFF7ED")
WARNING_BORDER = colors.HexColor("#F59E0B")
SUCCESS_BG = colors.HexColor("#F0FDF4")
SUCCESS_BORDER = colors.HexColor("#16A34A")


FONT_NAME = "Helvetica"
FONT_BOLD_NAME = "Helvetica-Bold"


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


def safe_float(
    value: Any,
    default: float = 0.0
) -> float:
    try:
        if value is None or value == "":
            return default

        return float(value)

    except (TypeError, ValueError):
        return default


def safe_int(
    value: Any,
    default: int = 0
) -> int:
    try:
        if value is None or value == "":
            return default

        return int(float(value))

    except (TypeError, ValueError):
        return default


def safe_text(
    value: Any,
    default: str = "-"
) -> str:
    if value is None:
        return default

    text = str(value).strip()

    return text if text else default


def first_positive(*values: Any) -> float:
    for value in values:
        number = safe_float(
            value,
            0.0
        )

        if number > 0:
            return number

    return 0.0


def first_not_none(
    *values: Any,
    default: Any = None
) -> Any:
    for value in values:
        if value is not None and value != "":
            return value

    return default


def format_number(
    value: Any,
    digits: int = 2,
    suffix: str = ""
) -> str:
    number = safe_float(
        value,
        0.0
    )

    formatted = f"{number:,.{digits}f}"

    return f"{formatted} {suffix}".strip()


def format_integer(
    value: Any,
    suffix: str = ""
) -> str:
    number = safe_float(
        value,
        0.0
    )

    formatted = f"{number:,.0f}"

    return f"{formatted} {suffix}".strip()


def format_money(value: Any) -> str:
    return format_number(
        value,
        2,
        "TL"
    )


def format_percent(value: Any) -> str:
    return (
        f"%{safe_float(value, 0.0):.2f}"
    )


def format_optional_number(
    value: Any,
    digits: int = 2,
    suffix: str = ""
) -> str:
    if value is None or value == "":
        return "-"

    return format_number(
        value,
        digits,
        suffix
    )


def escape_text(value: Any) -> str:
    return html.escape(
        safe_text(value)
    )


def register_fonts() -> Tuple[str, str]:
    global FONT_NAME
    global FONT_BOLD_NAME

    font_pairs = [
        (
            "Arial",
            "Arial-Bold",
            Path("C:/Windows/Fonts/arial.ttf"),
            Path("C:/Windows/Fonts/arialbd.ttf")
        ),
        (
            "Calibri",
            "Calibri-Bold",
            Path("C:/Windows/Fonts/calibri.ttf"),
            Path("C:/Windows/Fonts/calibrib.ttf")
        ),
        (
            "DejaVuSans",
            "DejaVuSans-Bold",
            Path(
                "/usr/share/fonts/truetype/"
                "dejavu/DejaVuSans.ttf"
            ),
            Path(
                "/usr/share/fonts/truetype/"
                "dejavu/DejaVuSans-Bold.ttf"
            )
        ),
        (
            "ArialMac",
            "ArialMac-Bold",
            Path("/Library/Fonts/Arial.ttf"),
            Path("/Library/Fonts/Arial Bold.ttf")
        )
    ]

    registered_fonts = (
        pdfmetrics.getRegisteredFontNames()
    )

    for (
        regular_name,
        bold_name,
        regular_path,
        bold_path
    ) in font_pairs:

        if not (
            regular_path.exists()
            and bold_path.exists()
        ):
            continue

        try:
            if regular_name not in registered_fonts:
                pdfmetrics.registerFont(
                    TTFont(
                        regular_name,
                        str(regular_path)
                    )
                )

            if bold_name not in registered_fonts:
                pdfmetrics.registerFont(
                    TTFont(
                        bold_name,
                        str(bold_path)
                    )
                )

        except Exception:
            font_registered = False

        else:
            font_registered = True

        if font_registered:
            FONT_NAME = regular_name
            FONT_BOLD_NAME = bold_name

            return (
                FONT_NAME,
                FONT_BOLD_NAME
            )

    return (
        FONT_NAME,
        FONT_BOLD_NAME
    )


def build_styles() -> Dict[str, ParagraphStyle]:
    register_fonts()

    base_styles = getSampleStyleSheet()

    return {
        "title": ParagraphStyle(
            "ReportTitle",
            parent=base_styles["Title"],
            fontName=FONT_BOLD_NAME,
            fontSize=22,
            leading=27,
            textColor=BRAND_DARK,
            alignment=TA_LEFT,
            spaceAfter=8
        ),
        "subtitle": ParagraphStyle(
            "ReportSubtitle",
            parent=base_styles["Normal"],
            fontName=FONT_NAME,
            fontSize=10.5,
            leading=15,
            textColor=TEXT_GRAY,
            alignment=TA_LEFT,
            spaceAfter=12
        ),
        "section": ParagraphStyle(
            "SectionTitle",
            parent=base_styles["Heading2"],
            fontName=FONT_BOLD_NAME,
            fontSize=14,
            leading=18,
            textColor=BRAND_BLUE,
            spaceBefore=9,
            spaceAfter=7
        ),
        "normal": ParagraphStyle(
            "NormalCustom",
            parent=base_styles["BodyText"],
            fontName=FONT_NAME,
            fontSize=9.5,
            leading=14,
            textColor=BRAND_DARK,
            spaceAfter=5
        ),
        "table_cell": ParagraphStyle(
            "TableCell",
            parent=base_styles["BodyText"],
            fontName=FONT_NAME,
            fontSize=8.5,
            leading=11,
            textColor=BRAND_DARK
        ),
        "metric_label": ParagraphStyle(
            "MetricLabel",
            parent=base_styles["BodyText"],
            fontName=FONT_NAME,
            fontSize=7.8,
            leading=10,
            textColor=TEXT_GRAY,
            alignment=TA_CENTER
        ),
        "metric_value": ParagraphStyle(
            "MetricValue",
            parent=base_styles["BodyText"],
            fontName=FONT_BOLD_NAME,
            fontSize=11.5,
            leading=15,
            textColor=BRAND_DARK,
            alignment=TA_CENTER
        ),
        "note": ParagraphStyle(
            "NoteText",
            parent=base_styles["BodyText"],
            fontName=FONT_NAME,
            fontSize=8.5,
            leading=12,
            textColor=BRAND_DARK
        )
    }


def section_title(
    text: str,
    styles: Dict[str, ParagraphStyle]
) -> Paragraph:
    return Paragraph(
        escape_text(text),
        styles["section"]
    )


def key_value_table(
    rows: Iterable[Tuple[Any, Any]],
    styles: Dict[str, ParagraphStyle]
) -> Table:
    table_data = []

    for label, value in rows:
        table_data.append(
            [
                Paragraph(
                    escape_text(label),
                    styles["table_cell"]
                ),
                Paragraph(
                    escape_text(value),
                    styles["table_cell"]
                )
            ]
        )

    table = Table(
        table_data,
        colWidths=[
            58 * mm,
            118 * mm
        ],
        hAlign="LEFT",
        repeatRows=0
    )

    table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (0, -1),
                    LIGHT_BLUE
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (0, -1),
                    FONT_BOLD_NAME
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP"
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.4,
                    MID_GRAY
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    6
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    6
                ),
                (
                    "ROWBACKGROUNDS",
                    (1, 0),
                    (1, -1),
                    [
                        colors.white,
                        LIGHT_GRAY
                    ]
                )
            ]
        )
    )

    return table


def metric_table(
    metrics: Iterable[Tuple[str, str]],
    styles: Dict[str, ParagraphStyle]
) -> Table:
    columns = []

    for label, value in metrics:
        columns.append(
            [
                Paragraph(
                    escape_text(value),
                    styles["metric_value"]
                ),
                Spacer(1, 2),
                Paragraph(
                    escape_text(label),
                    styles["metric_label"]
                )
            ]
        )

    table = Table(
        [columns],
        colWidths=[
            44 * mm
            for _ in columns
        ],
        hAlign="LEFT"
    )

    table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, -1),
                    LIGHT_GRAY
                ),
                (
                    "BOX",
                    (0, 0),
                    (-1, -1),
                    0.7,
                    MID_GRAY
                ),
                (
                    "INNERGRID",
                    (0, 0),
                    (-1, -1),
                    0.7,
                    MID_GRAY
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "MIDDLE"
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    5
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    5
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    8
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    8
                )
            ]
        )
    )

    return table


def append_section(
    story: List[Any],
    title: str,
    rows: Iterable[Tuple[Any, Any]],
    styles: Dict[str, ParagraphStyle]
) -> None:
    story.append(
        section_title(
            title,
            styles
        )
    )

    story.append(
        key_value_table(
            rows,
            styles
        )
    )

    story.append(
        Spacer(1, 7)
    )


def create_notice_table(
    text: str,
    styles: Dict[str, ParagraphStyle],
    background_color,
    border_color
) -> Table:
    table = Table(
        [
            [
                Paragraph(
                    text,
                    styles["note"]
                )
            ]
        ],
        colWidths=[
            176 * mm
        ]
    )

    table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, -1),
                    background_color
                ),
                (
                    "BOX",
                    (0, 0),
                    (-1, -1),
                    0.8,
                    border_color
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    9
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    9
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    8
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    8
                )
            ]
        )
    )

    return table


def draw_page(
    canvas,
    document,
    report_title: str
) -> None:
    canvas.saveState()

    page_width, page_height = A4

    canvas.setStrokeColor(
        BRAND_BLUE
    )

    canvas.setLineWidth(1.2)

    canvas.line(
        18 * mm,
        page_height - 16 * mm,
        page_width - 18 * mm,
        page_height - 16 * mm
    )

    canvas.setFillColor(
        TEXT_GRAY
    )

    canvas.setFont(
        FONT_NAME,
        7.5
    )

    canvas.drawString(
        18 * mm,
        10 * mm,
        safe_text(
            report_title,
            "Microgrid Pro Raporu"
        )
    )

    canvas.drawRightString(
        page_width - 18 * mm,
        10 * mm,
        f"Sayfa {document.page}"
    )

    canvas.restoreState()


def clean_filename(value: str) -> str:
    value = value.strip().lower()

    replacements = str.maketrans(
        {
            "ç": "c",
            "ğ": "g",
            "ı": "i",
            "ö": "o",
            "ş": "s",
            "ü": "u"
        }
    )

    value = value.translate(
        replacements
    )

    value = re.sub(
        r"[^a-z0-9]+",
        "_",
        value
    )

    return (
        value.strip("_")
        or "microgrid_pro_raporu"
    )


def create_project_pdf(
    project: Dict[str, Any],
    solar_result: Optional[Dict[str, Any]] = None,
    battery_result: Optional[Dict[str, Any]] = None,
    grid_result: Optional[Dict[str, Any]] = None,
    simulation_result: Optional[Dict[str, Any]] = None,
    economics_result: Optional[Dict[str, Any]] = None,
    report_title: str = (
        "Microgrid Pro Teknik ve Ekonomik "
        "Ön Fizibilite Raporu"
    )
) -> bytes:
    solar_result = solar_result or {}
    battery_result = battery_result or {}
    grid_result = grid_result or {}
    simulation_result = simulation_result or {}
    economics_result = economics_result or {}

    simulation_summary = simulation_result.get(
        "summary",
        {}
    )

    simulation_inputs = simulation_result.get(
        "inputs",
        {}
    )

    styles = build_styles()

    buffer = io.BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=22 * mm,
        bottomMargin=18 * mm,
        title=report_title,
        author="Microgrid Pro",
        subject=(
            "Mikroşebeke teknik ve ekonomik "
            "ön fizibilite raporu"
        )
    )

    annual_consumption = first_positive(
        project.get("annual_energy"),
        grid_result.get(
            "annual_consumption_kwh"
        )
    )

    annual_pv_production = first_positive(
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
        project.get(
            "recommended_pv_kwp"
        ),
        solar_result.get("pv_power_kwp")
    )

    battery_capacity = first_positive(
        project.get("battery_capacity"),
        battery_result.get(
            "installed_capacity_kwh"
        )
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

    npv_value = safe_float(
        first_not_none(
            project.get("economic_npv"),
            economics_result.get("npv"),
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

    simulation_present = bool(
        simulation_result
    ) or (
        "simulation_self_sufficiency_percent"
        in project
    )

    story: List[Any] = []

    story.append(
        Paragraph(
            escape_text(report_title),
            styles["title"]
        )
    )

    story.append(
        Paragraph(
            (
                "Bu belge, Microgrid Pro uygulamasındaki "
                "proje verileri ve analiz sonuçları kullanılarak "
                "otomatik oluşturulmuş bir ön fizibilite raporudur."
            ),
            styles["subtitle"]
        )
    )

    generated_at = datetime.now().strftime(
        "%d.%m.%Y %H:%M"
    )

    story.append(
        key_value_table(
            [
                (
                    "Proje",
                    safe_text(
                        project.get("project_name"),
                        "İsimsiz Proje"
                    )
                ),
                (
                    "Müşteri",
                    safe_text(
                        project.get("customer")
                    )
                ),
                (
                    "Şirket",
                    safe_text(
                        project.get("company")
                    )
                ),
                (
                    "Proje Türü",
                    safe_text(
                        project.get("project_type")
                    )
                ),
                (
                    "Rapor Tarihi",
                    generated_at
                )
            ],
            styles
        )
    )

    story.append(
        Spacer(1, 10)
    )

    story.append(
        metric_table(
            [
                (
                    "Yıllık Tüketim",
                    format_integer(
                        annual_consumption,
                        "kWh"
                    )
                ),
                (
                    "PV Kurulu Gücü",
                    format_number(
                        pv_power_kwp,
                        2,
                        "kWp"
                    )
                ),
                (
                    "Yıllık PV Üretimi",
                    format_integer(
                        annual_pv_production,
                        "kWh"
                    )
                ),
                (
                    "Batarya Kapasitesi",
                    format_number(
                        battery_capacity,
                        2,
                        "kWh"
                    )
                )
            ],
            styles
        )
    )

    story.append(
        Spacer(1, 6)
    )

    story.append(
        metric_table(
            [
                (
                    "Simülasyon Öz Yeterliliği",
                    (
                        format_percent(
                            simulation_self_sufficiency
                        )
                        if simulation_present
                        else "-"
                    )
                ),
                (
                    "Yıllık Tasarruf",
                    format_money(
                        annual_savings
                    )
                ),
                (
                    "Toplam Yatırım",
                    format_money(
                        total_investment
                    )
                ),
                (
                    "Basit Geri Ödeme",
                    (
                        format_number(
                            simple_payback,
                            2,
                            "yıl"
                        )
                        if simple_payback is not None
                        else "Hesaplanamadı"
                    )
                )
            ],
            styles
        )
    )

    story.append(
        Spacer(1, 10)
    )

    append_section(
        story,
        "1. Proje ve Konum Bilgileri",
        [
            (
                "Proje Adı",
                safe_text(
                    project.get("project_name")
                )
            ),
            (
                "Açıklama",
                safe_text(
                    project.get("description")
                )
            ),
            (
                "Ülke",
                safe_text(
                    project.get("country")
                )
            ),
            (
                "İl",
                safe_text(
                    project.get("city")
                )
            ),
            (
                "İlçe",
                safe_text(
                    project.get("district")
                )
            ),
            (
                "Mahalle",
                safe_text(
                    project.get("neighborhood")
                )
            ),
            (
                "Adres",
                safe_text(
                    project.get("address")
                )
            ),
            (
                "Enlem",
                format_optional_number(
                    project.get("latitude"),
                    6
                )
            ),
            (
                "Boylam",
                format_optional_number(
                    project.get("longitude"),
                    6
                )
            ),
            (
                "Konum Onayı",
                (
                    "Kullanıcı tarafından onaylandı"
                    if project.get(
                        "location_confirmed",
                        False
                    )
                    else "Henüz onaylanmadı"
                )
            )
        ],
        styles
    )

    append_section(
        story,
        "2. Elektrik Sistemi ve Tüketim",
        [
            (
                "Gerilim",
                safe_text(
                    project.get("voltage")
                )
            ),
            (
                "Frekans",
                safe_text(
                    project.get("frequency")
                )
            ),
            (
                "Faz Yapısı",
                safe_text(
                    project.get("phase")
                )
            ),
            (
                "Sözleşme Gücü",
                format_number(
                    project.get(
                        "contract_power"
                    ),
                    2,
                    "kW"
                )
            ),
            (
                "Pik Güç",
                format_number(
                    project.get("peak_power"),
                    2,
                    "kW"
                )
            ),
            (
                "Kritik Yük",
                format_number(
                    project.get(
                        "critical_load"
                    ),
                    2,
                    "kW"
                )
            ),
            (
                "Günlük Tüketim",
                format_number(
                    project.get(
                        "daily_energy"
                    ),
                    2,
                    "kWh"
                )
            ),
            (
                "Yıllık Tüketim",
                format_integer(
                    annual_consumption,
                    "kWh"
                )
            ),
            (
                "Güç Faktörü",
                format_number(
                    project.get(
                        "power_factor"
                    ),
                    2
                )
            )
        ],
        styles
    )

    pv_specific_yield = first_positive(
        solar_result.get(
            "specific_yield_kwh_kwp"
        ),
        (
            annual_pv_production
            / pv_power_kwp
            if pv_power_kwp > 0
            else 0
        )
    )

    append_section(
        story,
        "3. PV Sistemi",
        [
            (
                "Kurulu Güç",
                format_number(
                    pv_power_kwp,
                    2,
                    "kWp"
                )
            ),
            (
                "Yıllık Üretim",
                format_integer(
                    annual_pv_production,
                    "kWh"
                )
            ),
            (
                "Özgül Üretim",
                format_number(
                    pv_specific_yield,
                    2,
                    "kWh/kWp"
                )
            ),
            (
                "Panel Eğimi",
                format_number(
                    first_not_none(
                        solar_result.get(
                            "tilt_angle"
                        ),
                        project.get(
                            "panel_tilt"
                        ),
                        default=0
                    ),
                    0,
                    "°"
                )
            ),
            (
                "Panel Azimutu",
                format_number(
                    first_not_none(
                        solar_result.get(
                            "azimuth"
                        ),
                        project.get(
                            "panel_azimuth"
                        ),
                        default=0
                    ),
                    0,
                    "°"
                )
            ),
            (
                "Sistem Kayıpları",
                format_percent(
                    solar_result.get(
                        "system_losses",
                        0
                    )
                )
            ),
            (
                "Kurulum Tipi",
                safe_text(
                    project.get(
                        "installation_type"
                    )
                )
            ),
            (
                "Kullanılabilir Alan",
                format_number(
                    project.get(
                        "usable_area"
                    ),
                    2,
                    "m²"
                )
            ),
            (
                "Veri Kaynağı",
                safe_text(
                    solar_result.get(
                        "source"
                    ),
                    "Proje verisi"
                )
            )
        ],
        styles
    )

    append_section(
        story,
        "4. Batarya Sistemi",
        [
            (
                "Marka",
                safe_text(
                    project.get(
                        "battery_brand"
                    )
                )
            ),
            (
                "Model",
                safe_text(
                    project.get(
                        "battery_model"
                    )
                )
            ),
            (
                "Kimya",
                safe_text(
                    project.get(
                        "battery_chemistry"
                    )
                )
            ),
            (
                "Modül Adedi",
                format_integer(
                    project.get(
                        "manual_battery_count"
                    ),
                    "adet"
                )
            ),
            (
                "Toplam Kapasite",
                format_number(
                    battery_capacity,
                    2,
                    "kWh"
                )
            ),
            (
                "Kullanılabilir Kapasite",
                format_number(
                    first_not_none(
                        project.get(
                            "battery_usable_capacity"
                        ),
                        battery_result.get(
                            "installed_usable_energy_kwh"
                        ),
                        default=0
                    ),
                    2,
                    "kWh"
                )
            ),
            (
                "Batarya Gücü",
                format_number(
                    first_not_none(
                        project.get(
                            "battery_power_kw"
                        ),
                        battery_result.get(
                            "installed_power_kw"
                        ),
                        default=0
                    ),
                    2,
                    "kW"
                )
            ),
            (
                "Hedef Yedekleme",
                format_number(
                    first_not_none(
                        project.get(
                            "backup_hours"
                        ),
                        battery_result.get(
                            "backup_hours_requested"
                        ),
                        default=0
                    ),
                    2,
                    "saat"
                )
            ),
            (
                "Tahmini Yedekleme",
                format_number(
                    first_not_none(
                        project.get(
                            "estimated_backup_hours"
                        ),
                        battery_result.get(
                            "estimated_backup_hours"
                        ),
                        default=0
                    ),
                    2,
                    "saat"
                )
            ),
            (
                "DoD",
                format_percent(
                    project.get(
                        "battery_dod"
                    )
                )
            ),
            (
                "Verim",
                format_percent(
                    project.get(
                        "battery_efficiency"
                    )
                )
            )
        ],
        styles
    )

    story.append(
        PageBreak()
    )

    append_section(
        story,
        "5. Şebeke ve Tarife Analizi",
        [
            (
                "Dağıtım Şirketi",
                safe_text(
                    project.get(
                        "distribution_company"
                    )
                )
            ),
            (
                "Abone Türü",
                safe_text(
                    project.get(
                        "subscriber_type"
                    )
                )
            ),
            (
                "Tarife",
                safe_text(
                    project.get(
                        "tariff_type"
                    )
                )
            ),
            (
                "Gündüz Fiyatı",
                format_number(
                    project.get("day_price"),
                    2,
                    "TL/kWh"
                )
            ),
            (
                "Puant Fiyatı",
                format_number(
                    project.get(
                        "peak_price"
                    ),
                    2,
                    "TL/kWh"
                )
            ),
            (
                "Gece Fiyatı",
                format_number(
                    project.get(
                        "night_price"
                    ),
                    2,
                    "TL/kWh"
                )
            ),
            (
                "PV Öz Tüketim Oranı",
                format_percent(
                    project.get(
                        "pv_self_consumption_ratio"
                    )
                )
            ),
            (
                "Şebekeden Alınan Enerji",
                format_integer(
                    first_not_none(
                        project.get(
                            "annual_grid_consumption"
                        ),
                        grid_result.get(
                            "grid_consumption_kwh"
                        ),
                        default=0
                    ),
                    "kWh"
                )
            ),
            (
                "Şebekeye Verilen Enerji",
                format_integer(
                    first_not_none(
                        project.get(
                            "annual_exported_energy"
                        ),
                        grid_result.get(
                            "exported_energy_kwh"
                        ),
                        default=0
                    ),
                    "kWh"
                )
            ),
            (
                "Şebeke Bağımlılığı",
                format_percent(
                    first_not_none(
                        project.get(
                            "grid_dependency_percent"
                        ),
                        grid_result.get(
                            "grid_dependency_percent"
                        ),
                        default=0
                    )
                )
            ),
            (
                "PV Öncesi Yıllık Maliyet",
                format_money(
                    first_not_none(
                        project.get(
                            "annual_cost_before_pv"
                        ),
                        grid_result.get(
                            "annual_cost_before_pv"
                        ),
                        default=0
                    )
                )
            ),
            (
                "PV Sonrası Yıllık Maliyet",
                format_money(
                    first_not_none(
                        project.get(
                            "annual_cost_after_pv"
                        ),
                        grid_result.get(
                            "annual_net_cost_after_pv"
                        ),
                        grid_result.get(
                            "annual_cost_after_pv"
                        ),
                        default=0
                    )
                )
            ),
            (
                "Yıllık Tasarruf",
                format_money(
                    annual_savings
                )
            )
        ],
        styles
    )

    simulation_month_number = safe_int(
        first_not_none(
            project.get(
                "simulation_month"
            ),
            simulation_inputs.get(
                "selected_month"
            ),
            simulation_summary.get(
                "selected_month"
            ),
            default=0
        ),
        0
    )

    simulation_month_name = MONTH_NAMES.get(
        simulation_month_number,
        "-"
    )

    simulation_profile = safe_text(
        first_not_none(
            project.get(
                "simulation_profile"
            ),
            simulation_inputs.get(
                "load_profile_name"
            ),
            simulation_summary.get(
                "load_profile_name"
            ),
            default="-"
        )
    )

    append_section(
        story,
        "6. 24 Saatlik Mikroşebeke Simülasyonu",
        [
            (
                "Simülasyon Durumu",
                (
                    "Tamamlandı"
                    if simulation_present
                    else "Henüz çalıştırılmadı"
                )
            ),
            (
                "Temsilî Ay",
                simulation_month_name
            ),
            (
                "Yük Profili",
                simulation_profile
            ),
            (
                "Günlük Tüketim",
                format_number(
                    simulation_summary.get(
                        "daily_load_kwh",
                        0
                    ),
                    2,
                    "kWh"
                )
            ),
            (
                "Günlük PV Üretimi",
                format_number(
                    simulation_summary.get(
                        "daily_pv_kwh",
                        0
                    ),
                    2,
                    "kWh"
                )
            ),
            (
                "Doğrudan Kullanılan PV",
                format_number(
                    simulation_summary.get(
                        "direct_pv_kwh",
                        0
                    ),
                    2,
                    "kWh"
                )
            ),
            (
                "Batarya Şarj Enerjisi",
                format_number(
                    simulation_summary.get(
                        "battery_charge_kwh",
                        0
                    ),
                    2,
                    "kWh"
                )
            ),
            (
                "Batarya Deşarj Enerjisi",
                format_number(
                    simulation_summary.get(
                        "battery_discharge_kwh",
                        0
                    ),
                    2,
                    "kWh"
                )
            ),
            (
                "Şebekeden Alınan Enerji",
                format_number(
                    simulation_grid_import,
                    2,
                    "kWh"
                )
            ),
            (
                "Şebekeye Verilen Enerji",
                format_number(
                    simulation_grid_export,
                    2,
                    "kWh"
                )
            ),
            (
                "Karşılanamayan Yük",
                format_number(
                    simulation_unmet_load,
                    2,
                    "kWh"
                )
            ),
            (
                "Kısılan PV Enerjisi",
                format_number(
                    simulation_summary.get(
                        "curtailed_energy_kwh",
                        0
                    ),
                    2,
                    "kWh"
                )
            ),
            (
                "Öz Yeterlilik",
                format_percent(
                    simulation_self_sufficiency
                )
            ),
            (
                "PV Öz Tüketim Oranı",
                format_percent(
                    simulation_pv_self_consumption
                )
            ),
            (
                "Şebeke Bağımlılığı",
                format_percent(
                    simulation_summary.get(
                        "grid_dependency_percent",
                        0
                    )
                )
            ),
            (
                "Gün Sonu Batarya SOC",
                format_percent(
                    simulation_final_soc
                )
            ),
            (
                "Eşdeğer Günlük Çevrim",
                format_number(
                    first_not_none(
                        project.get(
                            "simulation_equivalent_cycle_count"
                        ),
                        simulation_summary.get(
                            "equivalent_cycle_count"
                        ),
                        default=0
                    ),
                    3
                )
            ),
            (
                "Pik Şebeke Çekişi",
                format_number(
                    simulation_summary.get(
                        "peak_grid_import_kw",
                        0
                    ),
                    2,
                    "kW"
                )
            ),
            (
                "Pik Karşılanamayan Yük",
                format_number(
                    simulation_summary.get(
                        "peak_unmet_load_kw",
                        0
                    ),
                    2,
                    "kW"
                )
            )
        ],
        styles
    )

    if simulation_present:
        if simulation_unmet_load > 0:
            simulation_notice = create_notice_table(
                (
                    "<b>Simülasyon uyarısı:</b> Temsilî günde "
                    f"{simulation_unmet_load:,.2f} kWh karşılanamayan "
                    "yük oluşmuştur. PV gücü, batarya kapasitesi, "
                    "başlangıç SOC değeri veya şebeke çalışma modu "
                    "yeniden değerlendirilmelidir."
                ),
                styles,
                WARNING_BG,
                WARNING_BORDER
            )

        else:
            simulation_notice = create_notice_table(
                (
                    "<b>Simülasyon sonucu:</b> Temsilî günlük "
                    "simülasyonda karşılanamayan yük oluşmamıştır. "
                    "Sistem seçilen giriş değerleri altında yükü "
                    "karşılayabilmektedir."
                ),
                styles,
                SUCCESS_BG,
                SUCCESS_BORDER
            )

        story.append(
            simulation_notice
        )

        story.append(
            Spacer(1, 9)
        )

    story.append(
        PageBreak()
    )

    append_section(
        story,
        "7. Ekonomik Fizibilite",
        [
            (
                "PV Birim Maliyeti",
                format_number(
                    project.get(
                        "pv_unit_cost"
                    ),
                    2,
                    "TL/kWp"
                )
            ),
            (
                "Batarya Birim Maliyeti",
                format_number(
                    project.get(
                        "battery_unit_cost"
                    ),
                    2,
                    "TL/kWh"
                )
            ),
            (
                "EMS ve Projelendirme",
                format_money(
                    project.get(
                        "ems_fixed_cost"
                    )
                )
            ),
            (
                "Toplam Yatırım",
                format_money(
                    total_investment
                )
            ),
            (
                "Yıllık Bakım Oranı",
                format_percent(
                    project.get(
                        "annual_om_percent"
                    )
                )
            ),
            (
                "Analiz Süresi",
                format_integer(
                    project.get(
                        "analysis_year"
                    ),
                    "yıl"
                )
            ),
            (
                "Enflasyon Varsayımı",
                format_percent(
                    project.get(
                        "inflation"
                    )
                )
            ),
            (
                "İskonto Oranı",
                format_percent(
                    project.get(
                        "discount_rate"
                    )
                )
            ),
            (
                "Elektrik Fiyat Artışı",
                format_percent(
                    project.get(
                        "electricity_increase"
                    )
                )
            ),
            (
                "Basit Geri Ödeme",
                (
                    format_number(
                        simple_payback,
                        2,
                        "yıl"
                    )
                    if simple_payback is not None
                    else "Hesaplanamadı"
                )
            ),
            (
                "İskontolu Geri Ödeme",
                format_optional_number(
                    first_not_none(
                        project.get(
                            "discounted_payback_year"
                        ),
                        economics_result.get(
                            "discounted_payback_year"
                        ),
                        default=None
                    ),
                    2,
                    "yıl"
                )
            ),
            (
                "Net Bugünkü Değer",
                format_money(
                    npv_value
                )
            ),
            (
                "İç Verim Oranı",
                format_percent(
                    first_not_none(
                        project.get(
                            "economic_irr_percent"
                        ),
                        economics_result.get(
                            "irr_percent"
                        ),
                        default=0
                    )
                )
            ),
            (
                "Toplam ROI",
                format_percent(
                    first_not_none(
                        project.get(
                            "economic_roi_percent"
                        ),
                        economics_result.get(
                            "roi_percent"
                        ),
                        default=0
                    )
                )
            ),
            (
                "Ömür Boyu Net Kazanç",
                format_money(
                    first_not_none(
                        project.get(
                            "lifetime_net_profit"
                        ),
                        economics_result.get(
                            "lifetime_net_profit"
                        ),
                        default=0
                    )
                )
            )
        ],
        styles
    )

    story.append(
        section_title(
            "8. Genel Değerlendirme",
            styles
        )
    )

    evaluation_parts = []

    if (
        annual_consumption > 0
        and annual_pv_production > 0
    ):
        production_ratio = (
            annual_pv_production
            / annual_consumption
            * 100
        )

        evaluation_parts.append(
            (
                "PV üretimi, yıllık elektrik tüketiminin "
                f"yaklaşık %{production_ratio:.1f} seviyesine "
                "karşılık gelmektedir."
            )
        )

    if battery_capacity > 0:
        evaluation_parts.append(
            (
                "Projede toplam "
                f"{battery_capacity:,.2f} kWh nominal "
                "batarya kapasitesi öngörülmüştür."
            )
        )

    if simulation_present:
        evaluation_parts.append(
            (
                "Temsilî günlük simülasyonda sistemin "
                f"öz yeterlilik oranı %{simulation_self_sufficiency:.1f}, "
                "PV öz tüketim oranı ise "
                f"%{simulation_pv_self_consumption:.1f} olarak hesaplanmıştır."
            )
        )

        if simulation_unmet_load > 0:
            evaluation_parts.append(
                (
                    "Simülasyonda karşılanamayan yük oluştuğu için "
                    "PV ve batarya boyutlandırmasının yeniden "
                    "incelenmesi önerilir."
                )
            )

        else:
            evaluation_parts.append(
                (
                    "Temsilî günlük simülasyonda karşılanamayan "
                    "yük oluşmamıştır."
                )
            )

    if npv_value > 0:
        evaluation_parts.append(
            (
                "Net bugünkü değerin pozitif olması, seçilen "
                "varsayımlar altında yatırımın ekonomik açıdan "
                "uygulanabilir göründüğünü göstermektedir."
            )
        )

    elif npv_value < 0:
        evaluation_parts.append(
            (
                "Net bugünkü değerin negatif olması nedeniyle "
                "yatırım maliyeti, enerji tasarrufu ve finansal "
                "varsayımların yeniden değerlendirilmesi önerilir."
            )
        )

    if not evaluation_parts:
        evaluation_parts.append(
            (
                "Bazı analiz sonuçları henüz tamamlanmadığından "
                "ayrıntılı otomatik değerlendirme oluşturulamamıştır."
            )
        )

    for item in evaluation_parts:
        story.append(
            Paragraph(
                f"- {escape_text(item)}",
                styles["normal"]
            )
        )

    story.append(
        Spacer(1, 8)
    )

    story.append(
        create_notice_table(
            (
                "<b>Önemli not:</b> Bu rapor ön fizibilite "
                "amacıyla hazırlanmıştır. Gerçek yatırım kararı "
                "öncesinde güncel saha ölçümleri, ölçülmüş yük "
                "profilleri, tedarikçi teklifleri, elektrik "
                "tarifeleri, bağlantı koşulları, mevzuat ve "
                "mühendislik hesapları ayrıca doğrulanmalıdır."
            ),
            styles,
            WARNING_BG,
            WARNING_BORDER
        )
    )

    document.build(
        story,
        onFirstPage=lambda canvas, doc: draw_page(
            canvas,
            doc,
            report_title
        ),
        onLaterPages=lambda canvas, doc: draw_page(
            canvas,
            doc,
            report_title
        )
    )

    pdf_bytes = buffer.getvalue()

    buffer.close()

    return pdf_bytes


def create_report_filename(
    project: Dict[str, Any]
) -> str:
    project_name = safe_text(
        project.get("project_name"),
        "microgrid_pro"
    )

    date_text = datetime.now().strftime(
        "%Y%m%d_%H%M"
    )

    return (
        f"{clean_filename(project_name)}"
        f"_rapor_{date_text}.pdf"
    )