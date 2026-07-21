from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List


STATUS_WEIGHTS = {
    "success": 1.0,
    "info": 0.75,
    "warning": 0.45,
    "error": 0.0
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


def add_check(
    checks: List[Dict[str, Any]],
    category: str,
    title: str,
    status: str,
    message: str,
    recommendation: str = "",
    value_text: str = ""
) -> None:
    checks.append(
        {
            "category": category,
            "title": title,
            "status": status,
            "message": message,
            "recommendation": recommendation,
            "value_text": value_text
        }
    )


def validate_basic_project(
    project: Dict[str, Any],
    checks: List[Dict[str, Any]]
) -> None:
    project_name = str(
        project.get(
            "project_name",
            ""
        )
    ).strip()

    project_type = str(
        project.get(
            "project_type",
            ""
        )
    ).strip()

    annual_energy = safe_float(
        project.get(
            "annual_energy"
        ),
        0
    )

    if (
        project_name
        and project_type
        and annual_energy > 0
    ):
        add_check(
            checks=checks,
            category="Proje Bilgileri",
            title="Temel proje bilgileri",
            status="success",
            message=(
                "Proje adı, proje türü ve yıllık tüketim "
                "bilgileri girilmiş."
            ),
            value_text=(
                f"{project_name} — "
                f"{annual_energy:,.0f} kWh/yıl"
            )
        )

    else:
        missing_fields = []

        if not project_name:
            missing_fields.append(
                "proje adı"
            )

        if not project_type:
            missing_fields.append(
                "proje türü"
            )

        if annual_energy <= 0:
            missing_fields.append(
                "yıllık tüketim"
            )

        add_check(
            checks=checks,
            category="Proje Bilgileri",
            title="Temel proje bilgileri",
            status="error",
            message=(
                "Bazı temel proje bilgileri eksik: "
                + ", ".join(missing_fields)
            ),
            recommendation=(
                "Genel Bilgiler sayfasından eksik "
                "alanları tamamla."
            )
        )


def validate_location(
    project: Dict[str, Any],
    checks: List[Dict[str, Any]]
) -> None:
    location_confirmed = bool(
        project.get(
            "location_confirmed",
            False
        )
    )

    latitude = project.get(
        "latitude"
    )

    longitude = project.get(
        "longitude"
    )

    if (
        location_confirmed
        and latitude is not None
        and longitude is not None
    ):
        add_check(
            checks=checks,
            category="Konum",
            title="Proje konumu",
            status="success",
            message=(
                "Kesin proje konumu kullanıcı "
                "tarafından onaylanmış."
            ),
            value_text=(
                f"{safe_float(latitude):.6f}, "
                f"{safe_float(longitude):.6f}"
            )
        )

    else:
        add_check(
            checks=checks,
            category="Konum",
            title="Proje konumu",
            status="warning",
            message=(
                "Kesin proje konumu henüz onaylanmamış."
            ),
            recommendation=(
                "Harita sayfasından tam noktayı seçip "
                "konumu kaydet."
            )
        )


def validate_energy_consistency(
    project: Dict[str, Any],
    checks: List[Dict[str, Any]]
) -> None:
    daily_energy = safe_float(
        project.get(
            "daily_energy"
        ),
        0
    )

    annual_energy = safe_float(
        project.get(
            "annual_energy"
        ),
        0
    )

    if (
        daily_energy <= 0
        or annual_energy <= 0
    ):
        add_check(
            checks=checks,
            category="Tüketim",
            title="Günlük ve yıllık tüketim uyumu",
            status="warning",
            message=(
                "Günlük veya yıllık tüketim bilgisi "
                "bulunmadığı için tutarlılık kontrolü yapılamadı."
            ),
            recommendation=(
                "Günlük ve yıllık tüketim değerlerini gir."
            )
        )

        return

    calculated_annual = (
        daily_energy * 365
    )

    difference_percent = (
        abs(
            annual_energy
            - calculated_annual
        )
        / annual_energy
        * 100
    )

    if difference_percent <= 10:
        add_check(
            checks=checks,
            category="Tüketim",
            title="Günlük ve yıllık tüketim uyumu",
            status="success",
            message=(
                "Günlük ve yıllık tüketim değerleri "
                "birbiriyle uyumlu."
            ),
            value_text=(
                f"Fark: %{difference_percent:.1f}"
            )
        )

    elif difference_percent <= 25:
        add_check(
            checks=checks,
            category="Tüketim",
            title="Günlük ve yıllık tüketim uyumu",
            status="warning",
            message=(
                "Günlük tüketimden hesaplanan yıllık değer "
                "ile girilen yıllık tüketim arasında fark var."
            ),
            recommendation=(
                "Tüketim verilerinin aynı dönemi temsil "
                "ettiğini kontrol et."
            ),
            value_text=(
                f"Girilen: {annual_energy:,.0f} kWh — "
                f"Hesaplanan: {calculated_annual:,.0f} kWh"
            )
        )

    else:
        add_check(
            checks=checks,
            category="Tüketim",
            title="Günlük ve yıllık tüketim uyumu",
            status="error",
            message=(
                "Günlük ve yıllık tüketim değerleri "
                "arasında yüksek tutarsızlık bulunuyor."
            ),
            recommendation=(
                "Tüketim değerlerinden en az birini "
                "yeniden doğrula."
            ),
            value_text=(
                f"Fark: %{difference_percent:.1f}"
            )
        )


def validate_load_factor(
    project: Dict[str, Any],
    checks: List[Dict[str, Any]]
) -> None:
    annual_energy = safe_float(
        project.get(
            "annual_energy"
        ),
        0
    )

    peak_power = first_positive(
        project.get(
            "peak_power"
        ),
        project.get(
            "contract_power"
        )
    )

    if (
        annual_energy <= 0
        or peak_power <= 0
    ):
        add_check(
            checks=checks,
            category="Tüketim",
            title="Yük faktörü",
            status="info",
            message=(
                "Yük faktörü için yeterli tüketim veya "
                "güç bilgisi bulunmuyor."
            )
        )

        return

    load_factor = (
        annual_energy
        / (
            peak_power * 8760
        )
    )

    if load_factor > 1:
        add_check(
            checks=checks,
            category="Tüketim",
            title="Yük faktörü",
            status="error",
            message=(
                "Hesaplanan yük faktörü %100 değerini aşıyor. "
                "Yıllık tüketim veya pik güç hatalı olabilir."
            ),
            recommendation=(
                "Pik güç ve yıllık tüketim değerlerini kontrol et."
            ),
            value_text=(
                f"%{load_factor * 100:.1f}"
            )
        )

    elif load_factor < 0.05:
        add_check(
            checks=checks,
            category="Tüketim",
            title="Yük faktörü",
            status="warning",
            message=(
                "Yük faktörü oldukça düşük görünüyor."
            ),
            recommendation=(
                "Pik gücün yalnızca çok kısa süreli bir değeri "
                "temsil edip etmediğini kontrol et."
            ),
            value_text=(
                f"%{load_factor * 100:.1f}"
            )
        )

    else:
        add_check(
            checks=checks,
            category="Tüketim",
            title="Yük faktörü",
            status="success",
            message=(
                "Yıllık tüketim ile pik güç arasındaki "
                "ilişki makul görünüyor."
            ),
            value_text=(
                f"%{load_factor * 100:.1f}"
            )
        )


def validate_power_factor(
    project: Dict[str, Any],
    checks: List[Dict[str, Any]]
) -> None:
    power_factor = safe_float(
        project.get(
            "power_factor"
        ),
        0
    )

    if power_factor <= 0:
        add_check(
            checks=checks,
            category="Elektrik Sistemi",
            title="Güç faktörü",
            status="info",
            message=(
                "Güç faktörü bilgisi girilmemiş."
            )
        )

    elif power_factor > 1:
        add_check(
            checks=checks,
            category="Elektrik Sistemi",
            title="Güç faktörü",
            status="error",
            message=(
                "Güç faktörü 1 değerinden büyük olamaz."
            ),
            recommendation=(
                "Güç faktörü girişini düzelt."
            ),
            value_text=(
                f"{power_factor:.3f}"
            )
        )

    elif power_factor < 0.80:
        add_check(
            checks=checks,
            category="Elektrik Sistemi",
            title="Güç faktörü",
            status="warning",
            message=(
                "Güç faktörü düşük görünüyor."
            ),
            recommendation=(
                "Reaktif güç kompanzasyonu ihtiyacını "
                "ayrıca değerlendir."
            ),
            value_text=(
                f"{power_factor:.3f}"
            )
        )

    else:
        add_check(
            checks=checks,
            category="Elektrik Sistemi",
            title="Güç faktörü",
            status="success",
            message=(
                "Güç faktörü kabul edilebilir aralıkta görünüyor."
            ),
            value_text=(
                f"{power_factor:.3f}"
            )
        )


def validate_pv_system(
    project: Dict[str, Any],
    session_state,
    checks: List[Dict[str, Any]]
) -> None:
    solar_result = session_state.get(
        "solar_result",
        {}
    )

    pv_power = first_positive(
        project.get(
            "pv_power_kwp"
        ),
        project.get(
            "actual_pv_kwp"
        ),
        project.get(
            "recommended_pv_kwp"
        ),
        solar_result.get(
            "pv_power_kwp"
        )
    )

    annual_production = first_positive(
        project.get(
            "pv_annual_production"
        ),
        solar_result.get(
            "annual_energy_kwh"
        )
    )

    if (
        pv_power <= 0
        or annual_production <= 0
    ):
        add_check(
            checks=checks,
            category="PV Sistemi",
            title="PV üretim analizi",
            status="warning",
            message=(
                "PV kurulu gücü veya üretim sonucu bulunmuyor."
            ),
            recommendation=(
                "PV Sistemi sayfasından üretim hesabını çalıştır."
            )
        )

        return

    specific_yield = (
        annual_production
        / pv_power
    )

    if (
        specific_yield < 800
        or specific_yield > 2200
    ):
        add_check(
            checks=checks,
            category="PV Sistemi",
            title="PV özgül üretim kontrolü",
            status="warning",
            message=(
                "PV özgül üretim değeri genel ön kontrol "
                "aralığının dışında görünüyor."
            ),
            recommendation=(
                "Konum, eğim, azimut, sistem kaybı ve kurulu "
                "güç değerlerini kontrol et."
            ),
            value_text=(
                f"{specific_yield:,.0f} kWh/kWp"
            )
        )

    else:
        add_check(
            checks=checks,
            category="PV Sistemi",
            title="PV özgül üretim kontrolü",
            status="success",
            message=(
                "PV özgül üretim değeri genel ön kontrol "
                "aralığında görünüyor."
            ),
            value_text=(
                f"{specific_yield:,.0f} kWh/kWp"
            )
        )

    usable_area = first_positive(
        project.get(
            "usable_area"
        ),
        project.get(
            "roof_area"
        )
    )

    required_area = first_positive(
        project.get(
            "pv_required_area"
        ),
        project.get(
            "total_panel_area"
        ),
        project.get(
            "recommended_area"
        ),
        project.get(
            "panel_area_total"
        )
    )

    if (
        usable_area > 0
        and required_area > 0
    ):
        if required_area > usable_area:
            add_check(
                checks=checks,
                category="PV Sistemi",
                title="PV alan yeterliliği",
                status="error",
                message=(
                    "PV panelleri için gereken alan, "
                    "kullanılabilir alanı aşıyor."
                ),
                recommendation=(
                    "Panel sayısını azalt veya kullanılabilir "
                    "kurulum alanını yeniden değerlendir."
                ),
                value_text=(
                    f"Gerekli: {required_area:,.1f} m² — "
                    f"Mevcut: {usable_area:,.1f} m²"
                )
            )

        else:
            add_check(
                checks=checks,
                category="PV Sistemi",
                title="PV alan yeterliliği",
                status="success",
                message=(
                    "Kullanılabilir alan PV sistemi için "
                    "yeterli görünüyor."
                ),
                value_text=(
                    f"Kullanım: "
                    f"%{required_area / usable_area * 100:.1f}"
                )
            )


def validate_inverter_ratio(
    project: Dict[str, Any],
    checks: List[Dict[str, Any]]
) -> None:
    pv_power = first_positive(
        project.get(
            "pv_power_kwp"
        ),
        project.get(
            "actual_pv_kwp"
        )
    )

    inverter_power = first_positive(
        project.get(
            "inverter_power_kw"
        ),
        project.get(
            "selected_inverter_power_kw"
        ),
        project.get(
            "inverter_ac_power_kw"
        )
    )

    if (
        pv_power <= 0
        or inverter_power <= 0
    ):
        return

    ratio = (
        pv_power
        / inverter_power
    )

    if ratio < 0.80:
        add_check(
            checks=checks,
            category="PV Sistemi",
            title="PV / inverter güç oranı",
            status="warning",
            message=(
                "İnverter gücü PV kurulu gücüne göre "
                "yüksek görünüyor."
            ),
            recommendation=(
                "İnverter seçimini ekonomik ve teknik "
                "açıdan yeniden kontrol et."
            ),
            value_text=(
                f"{ratio:.2f}"
            )
        )

    elif ratio > 1.50:
        add_check(
            checks=checks,
            category="PV Sistemi",
            title="PV / inverter güç oranı",
            status="warning",
            message=(
                "DC/AC oranı yüksek görünüyor ve güç "
                "kırpılması oluşabilir."
            ),
            recommendation=(
                "İnverter üretici sınırlarını ve dizi "
                "tasarımını kontrol et."
            ),
            value_text=(
                f"{ratio:.2f}"
            )
        )

    else:
        add_check(
            checks=checks,
            category="PV Sistemi",
            title="PV / inverter güç oranı",
            status="success",
            message=(
                "PV ve inverter güç oranı ön kontrol "
                "açısından uygun görünüyor."
            ),
            value_text=(
                f"{ratio:.2f}"
            )
        )


def validate_battery_system(
    project: Dict[str, Any],
    session_state,
    checks: List[Dict[str, Any]]
) -> None:
    battery_result = session_state.get(
        "battery_result",
        {}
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

    if battery_capacity <= 0:
        add_check(
            checks=checks,
            category="Batarya",
            title="Batarya tasarımı",
            status="info",
            message=(
                "Projede batarya sistemi bulunmuyor "
                "veya batarya analizi tamamlanmamış."
            )
        )

        return

    if battery_power <= 0:
        add_check(
            checks=checks,
            category="Batarya",
            title="Batarya güç bilgisi",
            status="error",
            message=(
                "Batarya kapasitesi mevcut ancak batarya "
                "gücü tanımlanmamış."
            ),
            recommendation=(
                "Batarya güç değerini ve seçilen model "
                "bilgilerini kontrol et."
            )
        )

    else:
        c_rate = (
            battery_power
            / battery_capacity
        )

        if c_rate > 2:
            add_check(
                checks=checks,
                category="Batarya",
                title="Batarya güç / kapasite oranı",
                status="warning",
                message=(
                    "Batarya güç-kapasite oranı oldukça yüksek."
                ),
                recommendation=(
                    "Seçilen bataryanın izin verilen şarj ve "
                    "deşarj gücünü kontrol et."
                ),
                value_text=(
                    f"{c_rate:.2f} C"
                )
            )

        else:
            add_check(
                checks=checks,
                category="Batarya",
                title="Batarya güç / kapasite oranı",
                status="success",
                message=(
                    "Batarya güç-kapasite oranı ön kontrol "
                    "açısından makul görünüyor."
                ),
                value_text=(
                    f"{c_rate:.2f} C"
                )
            )

    minimum_soc = safe_float(
        first_not_none(
            project.get(
                "battery_soc_min"
            ),
            project.get(
                "minimum_soc"
            ),
            default=20
        ),
        20
    )

    maximum_soc = safe_float(
        first_not_none(
            project.get(
                "battery_soc_max"
            ),
            project.get(
                "maximum_soc"
            ),
            default=100
        ),
        100
    )

    if not (
        0 <= minimum_soc
        < maximum_soc
        <= 100
    ):
        add_check(
            checks=checks,
            category="Batarya",
            title="Batarya SOC sınırları",
            status="error",
            message=(
                "Minimum ve maksimum SOC sınırları geçersiz."
            ),
            recommendation=(
                "SOC değerlerini 0 ile 100 arasında ve "
                "minimum değer maksimumdan küçük olacak "
                "şekilde düzenle."
            ),
            value_text=(
                f"Min %{minimum_soc:.1f} — "
                f"Maks %{maximum_soc:.1f}"
            )
        )

    else:
        add_check(
            checks=checks,
            category="Batarya",
            title="Batarya SOC sınırları",
            status="success",
            message=(
                "Batarya SOC çalışma sınırları geçerli."
            ),
            value_text=(
                f"Min %{minimum_soc:.1f} — "
                f"Maks %{maximum_soc:.1f}"
            )
        )

    usable_capacity = first_positive(
        project.get(
            "battery_usable_capacity"
        ),
        battery_result.get(
            "installed_usable_energy_kwh"
        )
    )

    critical_load = first_positive(
        project.get(
            "critical_load"
        ),
        battery_result.get(
            "critical_load_kw"
        )
    )

    backup_hours = first_positive(
        project.get(
            "backup_hours"
        ),
        battery_result.get(
            "backup_hours_requested"
        )
    )

    if (
        usable_capacity > 0
        and critical_load > 0
        and backup_hours > 0
    ):
        required_energy = (
            critical_load
            * backup_hours
        )

        if usable_capacity < required_energy:
            add_check(
                checks=checks,
                category="Batarya",
                title="Kritik yük yedekleme kapasitesi",
                status="warning",
                message=(
                    "Bataryanın kullanılabilir enerjisi, "
                    "hedeflenen kritik yük yedeklemesinin altında."
                ),
                recommendation=(
                    "Batarya kapasitesini artır veya kritik "
                    "yük ve yedekleme süresini yeniden değerlendir."
                ),
                value_text=(
                    f"Gerekli: {required_energy:,.1f} kWh — "
                    f"Mevcut: {usable_capacity:,.1f} kWh"
                )
            )

        else:
            add_check(
                checks=checks,
                category="Batarya",
                title="Kritik yük yedekleme kapasitesi",
                status="success",
                message=(
                    "Batarya kullanılabilir enerjisi hedeflenen "
                    "kritik yük süresini karşılayabiliyor."
                ),
                value_text=(
                    f"Karşılama: "
                    f"%{usable_capacity / required_energy * 100:.1f}"
                )
            )


def validate_grid_analysis(
    project: Dict[str, Any],
    session_state,
    checks: List[Dict[str, Any]]
) -> None:
    grid_result = session_state.get(
        "grid_result",
        {}
    )

    grid_available = bool(
        grid_result
    ) or (
        project.get(
            "annual_cost_before_pv"
        )
        is not None
    )

    if not grid_available:
        add_check(
            checks=checks,
            category="Şebeke",
            title="Şebeke ve tarife analizi",
            status="warning",
            message=(
                "Şebeke ve tarife analizi tamamlanmamış."
            ),
            recommendation=(
                "Şebeke sayfasından tarife analizini çalıştır."
            )
        )

        return

    annual_cost_before = safe_float(
        first_not_none(
            project.get(
                "annual_cost_before_pv"
            ),
            grid_result.get(
                "annual_cost_before_pv"
            ),
            default=0
        ),
        0
    )

    annual_savings = safe_float(
        first_not_none(
            project.get(
                "annual_energy_savings"
            ),
            grid_result.get(
                "annual_savings"
            ),
            default=0
        ),
        0
    )

    if (
        annual_cost_before > 0
        and annual_savings
        > annual_cost_before * 1.05
    ):
        add_check(
            checks=checks,
            category="Şebeke",
            title="Yıllık tasarruf tutarlılığı",
            status="warning",
            message=(
                "Hesaplanan yıllık tasarruf, PV öncesi "
                "toplam enerji maliyetini aşıyor."
            ),
            recommendation=(
                "Satış geliri, öz tüketim oranı ve tarife "
                "fiyatlarını kontrol et."
            ),
            value_text=(
                f"Tasarruf: {annual_savings:,.0f} TL — "
                f"Önceki maliyet: {annual_cost_before:,.0f} TL"
            )
        )

    else:
        add_check(
            checks=checks,
            category="Şebeke",
            title="Şebeke ve tarife analizi",
            status="success",
            message=(
                "Şebeke ve tarife analizi mevcut."
            ),
            value_text=(
                f"Yıllık tasarruf: "
                f"{annual_savings:,.0f} TL"
            )
        )


def validate_simulation(
    project: Dict[str, Any],
    session_state,
    checks: List[Dict[str, Any]]
) -> None:
    simulation_result = session_state.get(
        "simulation_result",
        {}
    )

    simulation_summary = simulation_result.get(
        "summary",
        {}
    )

    simulation_present = bool(
        simulation_result
    ) or (
        "simulation_self_sufficiency_percent"
        in project
    )

    if not simulation_present:
        add_check(
            checks=checks,
            category="Simülasyon",
            title="24 saatlik enerji simülasyonu",
            status="warning",
            message=(
                "24 saatlik enerji akış simülasyonu "
                "henüz çalıştırılmamış."
            ),
            recommendation=(
                "Simülasyon sayfasından temsilî günlük "
                "analizi çalıştır."
            )
        )

        return

    unmet_load = safe_float(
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

    self_sufficiency = safe_float(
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

    if unmet_load > 0.001:
        add_check(
            checks=checks,
            category="Simülasyon",
            title="Yük karşılama kontrolü",
            status="error",
            message=(
                "Temsilî günlük simülasyonda "
                "karşılanamayan yük oluşmuş."
            ),
            recommendation=(
                "PV gücünü, batarya kapasitesini, başlangıç "
                "SOC değerini veya şebeke çalışma modunu incele."
            ),
            value_text=(
                f"{unmet_load:,.3f} kWh"
            )
        )

    else:
        add_check(
            checks=checks,
            category="Simülasyon",
            title="Yük karşılama kontrolü",
            status="success",
            message=(
                "Temsilî günlük simülasyonda "
                "karşılanamayan yük bulunmuyor."
            ),
            value_text=(
                f"Öz yeterlilik: "
                f"%{self_sufficiency:.1f}"
            )
        )


def validate_economics(
    project: Dict[str, Any],
    session_state,
    checks: List[Dict[str, Any]]
) -> None:
    economics_result = session_state.get(
        "economics_result",
        {}
    )

    total_investment = first_positive(
        project.get(
            "total_investment"
        ),
        economics_result.get(
            "total_investment"
        )
    )

    if total_investment <= 0:
        add_check(
            checks=checks,
            category="Ekonomik Analiz",
            title="Ekonomik fizibilite",
            status="warning",
            message=(
                "Ekonomik fizibilite analizi tamamlanmamış."
            ),
            recommendation=(
                "Ekonomik Analiz sayfasından yatırım ve "
                "nakit akışı hesabını çalıştır."
            )
        )

        return

    npv_value = safe_float(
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

    simple_payback = first_not_none(
        project.get(
            "simple_payback_year"
        ),
        economics_result.get(
            "simple_payback_year"
        ),
        default=None
    )

    analysis_years = safe_float(
        project.get(
            "analysis_year"
        ),
        25
    )

    if npv_value < 0:
        add_check(
            checks=checks,
            category="Ekonomik Analiz",
            title="Net bugünkü değer",
            status="warning",
            message=(
                "Net bugünkü değer negatif görünüyor."
            ),
            recommendation=(
                "Yatırım maliyeti, yıllık tasarruf, iskonto "
                "oranı ve elektrik fiyat artışı varsayımlarını "
                "yeniden değerlendir."
            ),
            value_text=(
                f"{npv_value:,.0f} TL"
            )
        )

    else:
        add_check(
            checks=checks,
            category="Ekonomik Analiz",
            title="Net bugünkü değer",
            status="success",
            message=(
                "Net bugünkü değer pozitif veya başabaş "
                "seviyesinde görünüyor."
            ),
            value_text=(
                f"{npv_value:,.0f} TL"
            )
        )

    if simple_payback is not None:
        payback_value = safe_float(
            simple_payback,
            0
        )

        if (
            payback_value <= 0
            or payback_value > analysis_years
        ):
            add_check(
                checks=checks,
                category="Ekonomik Analiz",
                title="Geri ödeme süresi",
                status="warning",
                message=(
                    "Yatırım analiz süresi içerisinde "
                    "geri ödenmiyor veya geri ödeme değeri geçersiz."
                ),
                recommendation=(
                    "Maliyet ve tasarruf varsayımlarını kontrol et."
                ),
                value_text=(
                    f"{payback_value:.2f} yıl"
                )
            )

        else:
            add_check(
                checks=checks,
                category="Ekonomik Analiz",
                title="Geri ödeme süresi",
                status="success",
                message=(
                    "Yatırım analiz süresi içerisinde "
                    "geri ödeniyor."
                ),
                value_text=(
                    f"{payback_value:.2f} yıl"
                )
            )


def calculate_summary(
    checks: List[Dict[str, Any]]
) -> Dict[str, Any]:
    status_counts = {
        "success": 0,
        "info": 0,
        "warning": 0,
        "error": 0
    }

    total_weight = 0.0

    for check in checks:
        status = check.get(
            "status",
            "info"
        )

        status_counts[status] = (
            status_counts.get(
                status,
                0
            )
            + 1
        )

        total_weight += STATUS_WEIGHTS.get(
            status,
            0.5
        )

    readiness_score = (
        total_weight
        / len(checks)
        * 100
        if checks
        else 0
    )

    if status_counts["error"] > 0:
        overall_status = "Kritik kontroller gerekli"

    elif status_counts["warning"] > 0:
        overall_status = "İyileştirme gerekli"

    else:
        overall_status = "Ön kontroller uygun"

    return {
        "total_checks": len(checks),
        "success_count": status_counts["success"],
        "info_count": status_counts["info"],
        "warning_count": status_counts["warning"],
        "error_count": status_counts["error"],
        "readiness_score": round(
            readiness_score,
            1
        ),
        "overall_status": overall_status
    }


def validate_project(
    project: Dict[str, Any],
    session_state
) -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []

    validate_basic_project(
        project,
        checks
    )

    validate_location(
        project,
        checks
    )

    validate_energy_consistency(
        project,
        checks
    )

    validate_load_factor(
        project,
        checks
    )

    validate_power_factor(
        project,
        checks
    )

    validate_pv_system(
        project,
        session_state,
        checks
    )

    validate_inverter_ratio(
        project,
        checks
    )

    validate_battery_system(
        project,
        session_state,
        checks
    )

    validate_grid_analysis(
        project,
        session_state,
        checks
    )

    validate_simulation(
        project,
        session_state,
        checks
    )

    validate_economics(
        project,
        session_state,
        checks
    )

    summary = calculate_summary(
        checks
    )

    return {
        "generated_at": datetime.now().isoformat(
            timespec="seconds"
        ),
        "summary": summary,
        "checks": checks
    }