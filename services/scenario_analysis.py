from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from services.economics_analysis import (
    calculate_economic_analysis,
    calculate_investment,
    suggest_cost_assumptions
)


SCENARIO_DEFINITIONS = {
    "Ekonomik": {
        "description": (
            "Daha düşük ilk yatırım ve daha kısa geri ödeme "
            "süresine odaklanan sistem."
        ),
        "pv_coverage_factor": 0.55,
        "battery_daily_ratio": 0.00
    },
    "Dengeli": {
        "description": (
            "Enerji tasarrufu, batarya kullanımı ve yatırım "
            "maliyeti arasında denge kuran sistem."
        ),
        "pv_coverage_factor": 0.85,
        "battery_daily_ratio": 0.35
    },
    "Yüksek Bağımsızlık": {
        "description": (
            "Şebeke bağımlılığını azaltmaya ve yüksek öz "
            "yeterliliğe odaklanan sistem."
        ),
        "pv_coverage_factor": 1.15,
        "battery_daily_ratio": 0.80
    }
}


OBJECTIVES = [
    "En dengeli seçenek",
    "En düşük yatırım",
    "En kısa geri ödeme",
    "En yüksek NPV",
    "En yüksek öz yeterlilik"
]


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


def first_positive(
    *values: Any
) -> float:
    for value in values:
        number = safe_float(
            value,
            0.0
        )

        if number > 0:
            return number

    return 0.0


def detect_profile_name(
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
        "sanayi" in profile_text
        or "fabrika" in profile_text
        or "osb" in profile_text
    ):
        return "Sanayi"

    if (
        "ticari" in profile_text
        or "işletme" in profile_text
        or "isletme" in profile_text
        or "mağaza" in profile_text
        or "magaza" in profile_text
    ):
        return "Ticari İşletme"

    if (
        "tarım" in profile_text
        or "tarim" in profile_text
        or "sulama" in profile_text
    ):
        return "Tarımsal Tesis"

    if (
        "hastane" in profile_text
        or "kampüs" in profile_text
        or "kampus" in profile_text
        or "kritik" in profile_text
    ):
        return "Sürekli / Kritik Tesis"

    return "Konut"


def get_profile_self_consumption_base(
    profile_name: str
) -> float:
    profile_values = {
        "Konut": 0.52,
        "Ticari İşletme": 0.70,
        "Sanayi": 0.76,
        "Tarımsal Tesis": 0.60,
        "Sürekli / Kritik Tesis": 0.78
    }

    return profile_values.get(
        profile_name,
        0.60
    )


def get_base_values(
    project: Dict[str, Any],
    session_state
) -> Dict[str, Any]:
    solar_result = session_state.get(
        "solar_result",
        {}
    )

    battery_result = session_state.get(
        "battery_result",
        {}
    )

    grid_result = session_state.get(
        "grid_result",
        {}
    )

    annual_consumption = first_positive(
        project.get(
            "annual_energy"
        ),
        grid_result.get(
            "annual_consumption_kwh"
        ),
        (
            safe_float(
                project.get(
                    "daily_energy"
                ),
                0
            ) * 365
        )
    )

    base_pv_power = first_positive(
        project.get(
            "pv_power_kwp"
        ),
        project.get(
            "actual_pv_kwp"
        ),
        solar_result.get(
            "pv_power_kwp"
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

    specific_yield = first_positive(
        solar_result.get(
            "specific_yield_kwh_kwp"
        )
    )

    if (
        specific_yield <= 0
        and base_pv_power > 0
        and annual_pv_production > 0
    ):
        specific_yield = (
            annual_pv_production
            / base_pv_power
        )

    if specific_yield <= 0:
        specific_yield = 1500.0

    base_battery_capacity = first_positive(
        project.get(
            "battery_capacity"
        ),
        battery_result.get(
            "installed_capacity_kwh"
        )
    )

    annual_cost_before = first_positive(
        project.get(
            "annual_cost_before_pv"
        ),
        grid_result.get(
            "annual_cost_before_pv"
        )
    )

    if (
        annual_cost_before > 0
        and annual_consumption > 0
    ):
        purchase_price = (
            annual_cost_before
            / annual_consumption
        )

    else:
        day_price = safe_float(
            project.get(
                "day_price"
            ),
            0
        )

        peak_price = safe_float(
            project.get(
                "peak_price"
            ),
            0
        )

        night_price = safe_float(
            project.get(
                "night_price"
            ),
            0
        )

        if (
            day_price > 0
            and peak_price > 0
            and night_price > 0
        ):
            purchase_price = (
                day_price * 0.50
                + peak_price * 0.30
                + night_price * 0.20
            )

        elif day_price > 0:
            purchase_price = day_price

        else:
            purchase_price = 3.0

    export_price = max(
        0.0,
        purchase_price * 0.50
    )

    cost_assumptions = (
        suggest_cost_assumptions(
            pv_power_kwp=max(
                base_pv_power,
                10
            ),
            battery_capacity_kwh=(
                base_battery_capacity
            )
        )
    )

    return {
        "annual_consumption": (
            annual_consumption
        ),
        "specific_yield": (
            specific_yield
        ),
        "purchase_price": (
            purchase_price
        ),
        "export_price": (
            export_price
        ),
        "profile_name": (
            detect_profile_name(
                project
            )
        ),
        "pv_unit_cost": first_positive(
            project.get(
                "pv_unit_cost"
            ),
            cost_assumptions.get(
                "pv_unit_cost"
            )
        ),
        "battery_unit_cost": first_positive(
            project.get(
                "battery_unit_cost"
            ),
            cost_assumptions.get(
                "battery_unit_cost"
            )
        ),
        "ems_fixed_cost": first_positive(
            project.get(
                "ems_fixed_cost"
            ),
            cost_assumptions.get(
                "ems_fixed_cost"
            )
        ),
        "contingency_percent": safe_float(
            project.get(
                "contingency_percent"
            ),
            cost_assumptions.get(
                "contingency_percent",
                10
            )
        ),
        "annual_om_percent": safe_float(
            project.get(
                "annual_om_percent"
            ),
            cost_assumptions.get(
                "annual_om_percent",
                1.5
            )
        ),
        "inflation_percent": safe_float(
            project.get(
                "inflation"
            ),
            30
        ),
        "discount_rate_percent": safe_float(
            project.get(
                "discount_rate"
            ),
            20
        ),
        "electricity_increase_percent": safe_float(
            project.get(
                "electricity_increase"
            ),
            25
        ),
        "analysis_years": max(
            1,
            safe_int(
                project.get(
                    "analysis_year"
                ),
                25
            )
        ),
        "pv_degradation_percent": safe_float(
            project.get(
                "pv_degradation_percent"
            ),
            cost_assumptions.get(
                "pv_degradation_percent",
                0.5
            )
        ),
        "battery_replacement_year": max(
            0,
            safe_int(
                project.get(
                    "battery_replacement_year"
                ),
                cost_assumptions.get(
                    "battery_replacement_year",
                    12
                )
            )
        ),
        "battery_replacement_ratio_percent": (
            safe_float(
                project.get(
                    "battery_replacement_ratio_percent"
                ),
                cost_assumptions.get(
                    "battery_replacement_ratio_percent",
                    70
                )
            )
        )
    }


def build_default_scenarios(
    annual_consumption: float,
    specific_yield: float
) -> List[Dict[str, Any]]:
    annual_consumption = max(
        0.0,
        safe_float(
            annual_consumption
        )
    )

    specific_yield = max(
        1.0,
        safe_float(
            specific_yield,
            1500
        )
    )

    daily_consumption = (
        annual_consumption
        / 365
        if annual_consumption > 0
        else 0
    )

    scenarios = []

    for (
        scenario_name,
        definition
    ) in SCENARIO_DEFINITIONS.items():
        pv_power_kwp = (
            annual_consumption
            * definition[
                "pv_coverage_factor"
            ]
            / specific_yield
        )

        battery_capacity_kwh = (
            daily_consumption
            * definition[
                "battery_daily_ratio"
            ]
        )

        scenarios.append(
            {
                "name": scenario_name,
                "description": definition[
                    "description"
                ],
                "pv_power_kwp": round(
                    max(
                        0.1,
                        pv_power_kwp
                    ),
                    2
                ),
                "battery_capacity_kwh": round(
                    max(
                        0.0,
                        battery_capacity_kwh
                    ),
                    2
                )
            }
        )

    return scenarios


def estimate_self_consumption_ratio(
    annual_consumption_kwh: float,
    annual_pv_production_kwh: float,
    battery_capacity_kwh: float,
    profile_name: str
) -> float:
    base_ratio = (
        get_profile_self_consumption_base(
            profile_name
        )
    )

    daily_consumption = max(
        1.0,
        annual_consumption_kwh / 365
    )

    battery_daily_ratio = (
        battery_capacity_kwh
        / daily_consumption
    )

    battery_bonus = min(
        0.28,
        battery_daily_ratio * 0.18
    )

    production_ratio = (
        annual_pv_production_kwh
        / annual_consumption_kwh
        if annual_consumption_kwh > 0
        else 0
    )

    oversize_penalty = 0.0

    if production_ratio > 1:
        oversize_penalty = min(
            0.25,
            (
                production_ratio - 1
            ) * 0.18
        )

    estimated_ratio = (
        base_ratio
        + battery_bonus
        - oversize_penalty
    )

    return min(
        0.98,
        max(
            0.20,
            estimated_ratio
        )
    )


def calculate_scenario(
    scenario_name: str,
    description: str,
    pv_power_kwp: float,
    battery_capacity_kwh: float,
    annual_consumption_kwh: float,
    specific_yield_kwh_kwp: float,
    purchase_price_tl_kwh: float,
    export_price_tl_kwh: float,
    profile_name: str,
    pv_unit_cost: float,
    battery_unit_cost: float,
    ems_fixed_cost: float,
    contingency_percent: float,
    annual_om_percent: float,
    inflation_percent: float,
    discount_rate_percent: float,
    electricity_increase_percent: float,
    analysis_years: int,
    pv_degradation_percent: float,
    battery_replacement_year: int,
    battery_replacement_ratio_percent: float
) -> Tuple[
    Optional[Dict[str, Any]],
    Optional[str]
]:
    pv_power_kwp = max(
        0.0,
        safe_float(
            pv_power_kwp
        )
    )

    battery_capacity_kwh = max(
        0.0,
        safe_float(
            battery_capacity_kwh
        )
    )

    annual_consumption_kwh = max(
        0.0,
        safe_float(
            annual_consumption_kwh
        )
    )

    specific_yield_kwh_kwp = max(
        0.0,
        safe_float(
            specific_yield_kwh_kwp
        )
    )

    if annual_consumption_kwh <= 0:
        return (
            None,
            "Yıllık tüketim 0 kWh'tan büyük olmalıdır."
        )

    if pv_power_kwp <= 0:
        return (
            None,
            f"{scenario_name} için PV gücü 0'dan büyük olmalıdır."
        )

    if specific_yield_kwh_kwp <= 0:
        return (
            None,
            "Özgül PV üretimi 0'dan büyük olmalıdır."
        )

    annual_pv_production = (
        pv_power_kwp
        * specific_yield_kwh_kwp
    )

    pv_self_consumption_ratio = (
        estimate_self_consumption_ratio(
            annual_consumption_kwh=(
                annual_consumption_kwh
            ),
            annual_pv_production_kwh=(
                annual_pv_production
            ),
            battery_capacity_kwh=(
                battery_capacity_kwh
            ),
            profile_name=profile_name
        )
    )

    self_consumed_pv = min(
        annual_consumption_kwh,
        annual_pv_production
        * pv_self_consumption_ratio
    )

    exported_energy = max(
        0.0,
        annual_pv_production
        - self_consumed_pv
    )

    grid_consumption = max(
        0.0,
        annual_consumption_kwh
        - self_consumed_pv
    )

    annual_savings = (
        self_consumed_pv
        * max(
            0.0,
            purchase_price_tl_kwh
        )
        + exported_energy
        * max(
            0.0,
            export_price_tl_kwh
        )
    )

    self_sufficiency_percent = (
        self_consumed_pv
        / annual_consumption_kwh
        * 100
    )

    grid_dependency_percent = (
        grid_consumption
        / annual_consumption_kwh
        * 100
    )

    pv_coverage_percent = (
        annual_pv_production
        / annual_consumption_kwh
        * 100
    )

    investment = calculate_investment(
        pv_power_kwp=pv_power_kwp,
        battery_capacity_kwh=(
            battery_capacity_kwh
        ),
        pv_unit_cost=pv_unit_cost,
        battery_unit_cost=(
            battery_unit_cost
        ),
        ems_fixed_cost=ems_fixed_cost,
        contingency_percent=(
            contingency_percent
        )
    )

    effective_replacement_year = (
        battery_replacement_year
        if battery_capacity_kwh > 0
        else 0
    )

    economic_result, economic_error = (
        calculate_economic_analysis(
            total_investment=investment[
                "total_investment"
            ],
            battery_investment=investment[
                "battery_investment"
            ],
            annual_savings=annual_savings,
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
            analysis_years=analysis_years,
            pv_degradation_percent=(
                pv_degradation_percent
            ),
            battery_replacement_year=(
                effective_replacement_year
            ),
            battery_replacement_ratio_percent=(
                battery_replacement_ratio_percent
            )
        )
    )

    if economic_error:
        return (
            None,
            (
                f"{scenario_name} ekonomik hesabı "
                f"tamamlanamadı: {economic_error}"
            )
        )

    result = {
        "name": scenario_name,
        "description": description,
        "pv_power_kwp": pv_power_kwp,
        "battery_capacity_kwh": (
            battery_capacity_kwh
        ),
        "annual_consumption_kwh": (
            annual_consumption_kwh
        ),
        "annual_pv_production_kwh": (
            annual_pv_production
        ),
        "pv_coverage_percent": (
            pv_coverage_percent
        ),
        "pv_self_consumption_percent": (
            pv_self_consumption_ratio
            * 100
        ),
        "self_consumed_pv_kwh": (
            self_consumed_pv
        ),
        "exported_energy_kwh": (
            exported_energy
        ),
        "grid_consumption_kwh": (
            grid_consumption
        ),
        "self_sufficiency_percent": (
            self_sufficiency_percent
        ),
        "grid_dependency_percent": (
            grid_dependency_percent
        ),
        "annual_savings": (
            annual_savings
        ),
        "pv_investment": investment[
            "pv_investment"
        ],
        "battery_investment": investment[
            "battery_investment"
        ],
        "ems_fixed_cost": investment[
            "ems_fixed_cost"
        ],
        "contingency_cost": investment[
            "contingency_cost"
        ],
        "total_investment": investment[
            "total_investment"
        ],
        "simple_payback_year": (
            economic_result.get(
                "simple_payback_year"
            )
        ),
        "discounted_payback_year": (
            economic_result.get(
                "discounted_payback_year"
            )
        ),
        "npv": economic_result.get(
            "npv",
            0
        ),
        "irr_percent": economic_result.get(
            "irr_percent"
        ),
        "roi_percent": economic_result.get(
            "roi_percent",
            0
        ),
        "profitability_index": (
            economic_result.get(
                "profitability_index",
                0
            )
        ),
        "lifetime_net_profit": (
            economic_result.get(
                "lifetime_net_profit",
                0
            )
        ),
        "cash_flow_rows": (
            economic_result.get(
                "cash_flow_rows",
                []
            )
        )
    }

    return (
        result,
        None
    )


def normalize_higher_is_better(
    values: List[float]
) -> List[float]:
    if not values:
        return []

    minimum_value = min(
        values
    )

    maximum_value = max(
        values
    )

    if maximum_value == minimum_value:
        return [
            1.0
            for _ in values
        ]

    return [
        (
            value - minimum_value
        )
        / (
            maximum_value
            - minimum_value
        )
        for value in values
    ]


def normalize_lower_is_better(
    values: List[float]
) -> List[float]:
    higher_scores = (
        normalize_higher_is_better(
            values
        )
    )

    return [
        1.0 - score
        for score in higher_scores
    ]


def select_best_scenario(
    scenarios: List[Dict[str, Any]],
    objective: str
) -> Optional[Dict[str, Any]]:
    if not scenarios:
        return None

    if objective == "En düşük yatırım":
        return min(
            scenarios,
            key=lambda item: item.get(
                "total_investment",
                float("inf")
            )
        )

    if objective == "En kısa geri ödeme":
        valid_scenarios = [
            item
            for item in scenarios
            if item.get(
                "simple_payback_year"
            ) is not None
        ]

        if valid_scenarios:
            return min(
                valid_scenarios,
                key=lambda item: item.get(
                    "simple_payback_year",
                    float("inf")
                )
            )

        return scenarios[0]

    if objective == "En yüksek NPV":
        return max(
            scenarios,
            key=lambda item: item.get(
                "npv",
                float("-inf")
            )
        )

    if objective == "En yüksek öz yeterlilik":
        return max(
            scenarios,
            key=lambda item: item.get(
                "self_sufficiency_percent",
                0
            )
        )

    self_sufficiency_values = [
        safe_float(
            item.get(
                "self_sufficiency_percent"
            ),
            0
        )
        for item in scenarios
    ]

    npv_values = [
        safe_float(
            item.get(
                "npv"
            ),
            0
        )
        for item in scenarios
    ]

    investment_values = [
        safe_float(
            item.get(
                "total_investment"
            ),
            0
        )
        for item in scenarios
    ]

    payback_values = []

    for item in scenarios:
        payback = item.get(
            "simple_payback_year"
        )

        if payback is None:
            payback_values.append(
                999.0
            )

        else:
            payback_values.append(
                safe_float(
                    payback,
                    999.0
                )
            )

    self_sufficiency_scores = (
        normalize_higher_is_better(
            self_sufficiency_values
        )
    )

    npv_scores = (
        normalize_higher_is_better(
            npv_values
        )
    )

    investment_scores = (
        normalize_lower_is_better(
            investment_values
        )
    )

    payback_scores = (
        normalize_lower_is_better(
            payback_values
        )
    )

    for index, scenario in enumerate(
        scenarios
    ):
        scenario["comparison_score"] = (
            self_sufficiency_scores[
                index
            ] * 0.35
            + npv_scores[
                index
            ] * 0.30
            + payback_scores[
                index
            ] * 0.20
            + investment_scores[
                index
            ] * 0.15
        ) * 100

    return max(
        scenarios,
        key=lambda item: item.get(
            "comparison_score",
            0
        )
    )