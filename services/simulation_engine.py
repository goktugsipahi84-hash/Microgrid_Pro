from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple


MONTH_DAYS = {
    1: 31,
    2: 28,
    3: 31,
    4: 30,
    5: 31,
    6: 30,
    7: 31,
    8: 31,
    9: 30,
    10: 31,
    11: 30,
    12: 31
}


MONTHLY_PV_SHARES = {
    1: 0.050,
    2: 0.060,
    3: 0.080,
    4: 0.100,
    5: 0.115,
    6: 0.125,
    7: 0.130,
    8: 0.115,
    9: 0.090,
    10: 0.065,
    11: 0.040,
    12: 0.030
}


LOAD_PROFILES = {
    "Konut": [
        0.55, 0.45, 0.40, 0.38, 0.40, 0.55,
        0.80, 1.10, 1.00, 0.75, 0.65, 0.60,
        0.62, 0.65, 0.70, 0.75, 0.85, 1.15,
        1.45, 1.55, 1.40, 1.10, 0.85, 0.65
    ],
    "Ticari İşletme": [
        0.12, 0.10, 0.10, 0.10, 0.12, 0.18,
        0.35, 0.65, 0.95, 1.00, 1.05, 1.05,
        1.00, 1.05, 1.05, 1.00, 0.90, 0.65,
        0.35, 0.20, 0.15, 0.12, 0.10, 0.10
    ],
    "Sanayi": [
        0.70, 0.68, 0.67, 0.66, 0.67, 0.72,
        0.85, 1.00, 1.05, 1.08, 1.10, 1.08,
        1.05, 1.08, 1.10, 1.08, 1.02, 0.95,
        0.88, 0.82, 0.78, 0.75, 0.72, 0.70
    ],
    "Tarımsal Tesis": [
        0.15, 0.12, 0.10, 0.10, 0.15, 0.35,
        0.75, 1.05, 1.15, 1.20, 1.20, 1.15,
        1.10, 1.10, 1.15, 1.10, 0.95, 0.70,
        0.45, 0.30, 0.22, 0.18, 0.15, 0.12
    ],
    "Sürekli / Kritik Tesis": [
        0.82, 0.80, 0.78, 0.78, 0.80, 0.85,
        0.90, 0.98, 1.02, 1.05, 1.05, 1.04,
        1.03, 1.04, 1.05, 1.04, 1.02, 0.98,
        0.94, 0.90, 0.88, 0.86, 0.84, 0.82
    ]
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


def normalize_profile(
    values: List[float]
) -> List[float]:
    total = sum(values)

    if total <= 0:
        return [
            1 / 24
            for _ in range(24)
        ]

    return [
        value / total
        for value in values
    ]


def get_profile_names() -> List[str]:
    return list(
        LOAD_PROFILES.keys()
    )


def detect_simulation_profile(
    project: Dict[str, Any]
) -> str:
    profile_text = " ".join(
        [
            str(
                project.get(
                    "assistant_profile",
                    ""
                )
            ),
            str(
                project.get(
                    "project_type",
                    ""
                )
            ),
            str(
                project.get(
                    "subscriber_type",
                    ""
                )
            )
        ]
    ).lower()

    if (
        "hastane" in profile_text
        or "kritik" in profile_text
        or "kampüs" in profile_text
        or "kampus" in profile_text
    ):
        return "Sürekli / Kritik Tesis"

    if (
        "sanayi" in profile_text
        or "fabrika" in profile_text
        or "osb" in profile_text
    ):
        return "Sanayi"

    if (
        "ticari" in profile_text
        or "işletme" in profile_text
        or "magaza" in profile_text
        or "mağaza" in profile_text
    ):
        return "Ticari İşletme"

    if (
        "tarım" in profile_text
        or "tarımsal" in profile_text
        or "sulama" in profile_text
    ):
        return "Tarımsal Tesis"

    return "Konut"


def create_load_profile(
    daily_consumption_kwh: float,
    profile_name: str
) -> List[float]:
    daily_consumption_kwh = max(
        0,
        safe_float(
            daily_consumption_kwh
        )
    )

    raw_profile = LOAD_PROFILES.get(
        profile_name,
        LOAD_PROFILES["Konut"]
    )

    normalized_profile = normalize_profile(
        raw_profile
    )

    return [
        daily_consumption_kwh * ratio
        for ratio in normalized_profile
    ]


def get_monthly_pv_energy(
    annual_pv_production_kwh: float,
    selected_month: int,
    monthly_data: Optional[List[Dict[str, Any]]] = None
) -> float:
    annual_pv_production_kwh = max(
        0,
        safe_float(
            annual_pv_production_kwh
        )
    )

    if monthly_data:
        for item in monthly_data:
            month_value = int(
                safe_float(
                    item.get("month"),
                    0
                )
            )

            if month_value == selected_month:
                monthly_energy = safe_float(
                    item.get("energy_kwh"),
                    0
                )

                if monthly_energy > 0:
                    return monthly_energy

    month_share = MONTHLY_PV_SHARES.get(
        selected_month,
        1 / 12
    )

    return (
        annual_pv_production_kwh
        * month_share
    )


def get_daylight_hours(
    selected_month: int
) -> Tuple[float, float]:
    if selected_month in [12, 1, 2]:
        return 8.0, 17.0

    if selected_month in [3, 4, 10, 11]:
        return 7.0, 18.5

    return 6.0, 20.0


def create_pv_profile(
    daily_pv_energy_kwh: float,
    selected_month: int
) -> List[float]:
    daily_pv_energy_kwh = max(
        0,
        safe_float(
            daily_pv_energy_kwh
        )
    )

    sunrise, sunset = get_daylight_hours(
        selected_month
    )

    raw_values = []

    for hour in range(24):
        hour_center = hour + 0.5

        if (
            hour_center <= sunrise
            or hour_center >= sunset
        ):
            raw_values.append(0.0)
            continue

        daylight_position = (
            hour_center - sunrise
        ) / (
            sunset - sunrise
        )

        solar_value = math.sin(
            math.pi * daylight_position
        ) ** 1.6

        raw_values.append(
            max(
                0,
                solar_value
            )
        )

    normalized_values = normalize_profile(
        raw_values
    )

    return [
        daily_pv_energy_kwh * ratio
        for ratio in normalized_values
    ]


def simulate_daily_energy_flow(
    annual_consumption_kwh: float,
    annual_pv_production_kwh: float,
    selected_month: int,
    load_profile_name: str,
    battery_capacity_kwh: float,
    battery_power_kw: float,
    minimum_soc_percent: float,
    maximum_soc_percent: float,
    initial_soc_percent: float,
    round_trip_efficiency_percent: float,
    grid_available: bool = True,
    grid_export_allowed: bool = True,
    monthly_pv_data: Optional[List[Dict[str, Any]]] = None
) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:

    annual_consumption_kwh = safe_float(
        annual_consumption_kwh
    )

    annual_pv_production_kwh = safe_float(
        annual_pv_production_kwh
    )

    battery_capacity_kwh = safe_float(
        battery_capacity_kwh
    )

    battery_power_kw = safe_float(
        battery_power_kw
    )

    minimum_soc_percent = safe_float(
        minimum_soc_percent
    )

    maximum_soc_percent = safe_float(
        maximum_soc_percent
    )

    initial_soc_percent = safe_float(
        initial_soc_percent
    )

    round_trip_efficiency_percent = safe_float(
        round_trip_efficiency_percent
    )

    if annual_consumption_kwh <= 0:
        return (
            None,
            "Yıllık tüketim 0 kWh'tan büyük olmalıdır."
        )

    if annual_pv_production_kwh < 0:
        return (
            None,
            "Yıllık PV üretimi negatif olamaz."
        )

    if selected_month not in MONTH_DAYS:
        return (
            None,
            "Geçerli bir ay seçilmelidir."
        )

    if battery_capacity_kwh < 0:
        return (
            None,
            "Batarya kapasitesi negatif olamaz."
        )

    if battery_power_kw < 0:
        return (
            None,
            "Batarya gücü negatif olamaz."
        )

    if not (
        0 <= minimum_soc_percent < maximum_soc_percent <= 100
    ):
        return (
            None,
            "Minimum ve maksimum SOC değerlerini kontrol et."
        )

    if not (
        minimum_soc_percent
        <= initial_soc_percent
        <= maximum_soc_percent
    ):
        return (
            None,
            "Başlangıç SOC değeri minimum ve maksimum SOC arasında olmalıdır."
        )

    if not (
        1 <= round_trip_efficiency_percent <= 100
    ):
        return (
            None,
            "Batarya çevrim verimi %1 ile %100 arasında olmalıdır."
        )

    daily_consumption_kwh = (
        annual_consumption_kwh
        / 365
    )

    monthly_pv_energy_kwh = get_monthly_pv_energy(
        annual_pv_production_kwh=(
            annual_pv_production_kwh
        ),
        selected_month=selected_month,
        monthly_data=monthly_pv_data
    )

    daily_pv_energy_kwh = (
        monthly_pv_energy_kwh
        / MONTH_DAYS[selected_month]
    )

    hourly_load = create_load_profile(
        daily_consumption_kwh=(
            daily_consumption_kwh
        ),
        profile_name=load_profile_name
    )

    hourly_pv = create_pv_profile(
        daily_pv_energy_kwh=(
            daily_pv_energy_kwh
        ),
        selected_month=selected_month
    )

    minimum_energy_kwh = (
        battery_capacity_kwh
        * minimum_soc_percent
        / 100
    )

    maximum_energy_kwh = (
        battery_capacity_kwh
        * maximum_soc_percent
        / 100
    )

    battery_energy_kwh = (
        battery_capacity_kwh
        * initial_soc_percent
        / 100
    )

    battery_energy_kwh = min(
        maximum_energy_kwh,
        max(
            minimum_energy_kwh,
            battery_energy_kwh
        )
    )

    one_way_efficiency = math.sqrt(
        round_trip_efficiency_percent
        / 100
    )

    hourly_rows = []

    total_direct_pv_kwh = 0.0
    total_battery_charge_kwh = 0.0
    total_battery_discharge_kwh = 0.0
    total_grid_import_kwh = 0.0
    total_grid_export_kwh = 0.0
    total_unmet_load_kwh = 0.0
    total_curtailed_energy_kwh = 0.0

    for hour in range(24):
        load_kwh = hourly_load[hour]
        pv_kwh = hourly_pv[hour]

        direct_pv_kwh = min(
            load_kwh,
            pv_kwh
        )

        surplus_pv_kwh = max(
            0,
            pv_kwh - load_kwh
        )

        remaining_load_kwh = max(
            0,
            load_kwh - pv_kwh
        )

        battery_charge_input_kwh = 0.0
        battery_discharge_output_kwh = 0.0
        grid_import_kwh = 0.0
        grid_export_kwh = 0.0
        unmet_load_kwh = 0.0
        curtailed_energy_kwh = 0.0

        if (
            battery_capacity_kwh > 0
            and battery_power_kw > 0
            and surplus_pv_kwh > 0
        ):
            storage_room_kwh = max(
                0,
                maximum_energy_kwh
                - battery_energy_kwh
            )

            maximum_charge_input_by_capacity = (
                storage_room_kwh
                / one_way_efficiency
                if one_way_efficiency > 0
                else 0
            )

            battery_charge_input_kwh = min(
                surplus_pv_kwh,
                battery_power_kw,
                maximum_charge_input_by_capacity
            )

            battery_energy_kwh += (
                battery_charge_input_kwh
                * one_way_efficiency
            )

            surplus_pv_kwh -= (
                battery_charge_input_kwh
            )

        if surplus_pv_kwh > 0:
            if grid_export_allowed:
                grid_export_kwh = surplus_pv_kwh

            else:
                curtailed_energy_kwh = surplus_pv_kwh

        if (
            battery_capacity_kwh > 0
            and battery_power_kw > 0
            and remaining_load_kwh > 0
        ):
            available_battery_energy_kwh = max(
                0,
                battery_energy_kwh
                - minimum_energy_kwh
            )

            maximum_discharge_output_by_energy = (
                available_battery_energy_kwh
                * one_way_efficiency
            )

            battery_discharge_output_kwh = min(
                remaining_load_kwh,
                battery_power_kw,
                maximum_discharge_output_by_energy
            )

            if one_way_efficiency > 0:
                battery_energy_kwh -= (
                    battery_discharge_output_kwh
                    / one_way_efficiency
                )

            remaining_load_kwh -= (
                battery_discharge_output_kwh
            )

        if remaining_load_kwh > 0:
            if grid_available:
                grid_import_kwh = (
                    remaining_load_kwh
                )

            else:
                unmet_load_kwh = (
                    remaining_load_kwh
                )

        if battery_capacity_kwh > 0:
            soc_percent = (
                battery_energy_kwh
                / battery_capacity_kwh
                * 100
            )

        else:
            soc_percent = 0.0

        total_direct_pv_kwh += (
            direct_pv_kwh
        )

        total_battery_charge_kwh += (
            battery_charge_input_kwh
        )

        total_battery_discharge_kwh += (
            battery_discharge_output_kwh
        )

        total_grid_import_kwh += (
            grid_import_kwh
        )

        total_grid_export_kwh += (
            grid_export_kwh
        )

        total_unmet_load_kwh += (
            unmet_load_kwh
        )

        total_curtailed_energy_kwh += (
            curtailed_energy_kwh
        )

        hourly_rows.append(
            {
                "hour": hour,
                "hour_label": f"{hour:02d}:00",
                "load_kwh": load_kwh,
                "pv_kwh": pv_kwh,
                "direct_pv_kwh": direct_pv_kwh,
                "battery_charge_kwh": (
                    battery_charge_input_kwh
                ),
                "battery_discharge_kwh": (
                    battery_discharge_output_kwh
                ),
                "grid_import_kwh": (
                    grid_import_kwh
                ),
                "grid_export_kwh": (
                    grid_export_kwh
                ),
                "unmet_load_kwh": (
                    unmet_load_kwh
                ),
                "curtailed_energy_kwh": (
                    curtailed_energy_kwh
                ),
                "battery_energy_kwh": (
                    battery_energy_kwh
                ),
                "soc_percent": soc_percent
            }
        )

    total_load_kwh = sum(
        hourly_load
    )

    total_pv_kwh = sum(
        hourly_pv
    )

    pv_used_on_site_kwh = max(
        0,
        total_pv_kwh
        - total_grid_export_kwh
        - total_curtailed_energy_kwh
    )

    if total_pv_kwh > 0:
        pv_self_consumption_percent = (
            pv_used_on_site_kwh
            / total_pv_kwh
            * 100
        )

    else:
        pv_self_consumption_percent = 0.0

    renewable_served_load_kwh = max(
        0,
        total_load_kwh
        - total_grid_import_kwh
        - total_unmet_load_kwh
    )

    if total_load_kwh > 0:
        self_sufficiency_percent = (
            renewable_served_load_kwh
            / total_load_kwh
            * 100
        )

        grid_dependency_percent = (
            total_grid_import_kwh
            / total_load_kwh
            * 100
        )

        unmet_load_percent = (
            total_unmet_load_kwh
            / total_load_kwh
            * 100
        )

    else:
        self_sufficiency_percent = 0.0
        grid_dependency_percent = 0.0
        unmet_load_percent = 0.0

    usable_battery_capacity_kwh = max(
        0,
        maximum_energy_kwh
        - minimum_energy_kwh
    )

    if usable_battery_capacity_kwh > 0:
        equivalent_cycle_count = (
            total_battery_discharge_kwh
            / usable_battery_capacity_kwh
        )

    else:
        equivalent_cycle_count = 0.0

    peak_grid_import_kw = max(
        (
            row["grid_import_kwh"]
            for row in hourly_rows
        ),
        default=0.0
    )

    peak_unmet_load_kw = max(
        (
            row["unmet_load_kwh"]
            for row in hourly_rows
        ),
        default=0.0
    )

    summary = {
        "selected_month": selected_month,
        "load_profile_name": load_profile_name,
        "daily_load_kwh": total_load_kwh,
        "daily_pv_kwh": total_pv_kwh,
        "monthly_pv_energy_kwh": (
            monthly_pv_energy_kwh
        ),
        "direct_pv_kwh": (
            total_direct_pv_kwh
        ),
        "battery_charge_kwh": (
            total_battery_charge_kwh
        ),
        "battery_discharge_kwh": (
            total_battery_discharge_kwh
        ),
        "grid_import_kwh": (
            total_grid_import_kwh
        ),
        "grid_export_kwh": (
            total_grid_export_kwh
        ),
        "unmet_load_kwh": (
            total_unmet_load_kwh
        ),
        "curtailed_energy_kwh": (
            total_curtailed_energy_kwh
        ),
        "pv_used_on_site_kwh": (
            pv_used_on_site_kwh
        ),
        "pv_self_consumption_percent": (
            pv_self_consumption_percent
        ),
        "self_sufficiency_percent": (
            self_sufficiency_percent
        ),
        "grid_dependency_percent": (
            grid_dependency_percent
        ),
        "unmet_load_percent": (
            unmet_load_percent
        ),
        "equivalent_cycle_count": (
            equivalent_cycle_count
        ),
        "peak_grid_import_kw": (
            peak_grid_import_kw
        ),
        "peak_unmet_load_kw": (
            peak_unmet_load_kw
        ),
        "final_soc_percent": (
            hourly_rows[-1]["soc_percent"]
            if hourly_rows
            else initial_soc_percent
        )
    }

    return {
        "summary": summary,
        "hourly_data": hourly_rows,
        "inputs": {
            "annual_consumption_kwh": (
                annual_consumption_kwh
            ),
            "annual_pv_production_kwh": (
                annual_pv_production_kwh
            ),
            "selected_month": selected_month,
            "load_profile_name": (
                load_profile_name
            ),
            "battery_capacity_kwh": (
                battery_capacity_kwh
            ),
            "battery_power_kw": (
                battery_power_kw
            ),
            "minimum_soc_percent": (
                minimum_soc_percent
            ),
            "maximum_soc_percent": (
                maximum_soc_percent
            ),
            "initial_soc_percent": (
                initial_soc_percent
            ),
            "round_trip_efficiency_percent": (
                round_trip_efficiency_percent
            ),
            "grid_available": grid_available,
            "grid_export_allowed": (
                grid_export_allowed
            )
        }
    }, None