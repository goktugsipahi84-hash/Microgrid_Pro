def safe_float(value, default=0.0):
    try:
        if value is None:
            return default

        return float(value)

    except (TypeError, ValueError):
        return default


def safe_int(value, default=0):
    try:
        if value is None:
            return default

        return int(value)

    except (TypeError, ValueError):
        return default


def suggest_cost_assumptions(
    pv_power_kwp,
    battery_capacity_kwh
):
    """
    Buradaki maliyetler piyasa fiyatı değildir.

    Kullanıcının hiçbir veri girmediği durumda ekonomik analizi
    başlatmak için kullanılan değiştirilebilir örnek varsayımlardır.
    """

    pv_power_kwp = safe_float(pv_power_kwp)
    battery_capacity_kwh = safe_float(
        battery_capacity_kwh
    )

    if pv_power_kwp <= 20:
        pv_unit_cost = 26000.0
        ems_fixed_cost = 50000.0

    elif pv_power_kwp <= 100:
        pv_unit_cost = 22000.0
        ems_fixed_cost = 100000.0

    else:
        pv_unit_cost = 19000.0
        ems_fixed_cost = 250000.0

    if battery_capacity_kwh <= 50:
        battery_unit_cost = 16000.0

    elif battery_capacity_kwh <= 250:
        battery_unit_cost = 13500.0

    else:
        battery_unit_cost = 11500.0

    return {
        "pv_unit_cost": pv_unit_cost,
        "battery_unit_cost": battery_unit_cost,
        "ems_fixed_cost": ems_fixed_cost,
        "contingency_percent": 10.0,
        "annual_om_percent": 1.5,
        "pv_degradation_percent": 0.5,
        "battery_replacement_year": (
            12 if battery_capacity_kwh > 0 else 0
        ),
        "battery_replacement_ratio_percent": (
            70.0 if battery_capacity_kwh > 0 else 0.0
        )
    }


def calculate_investment(
    pv_power_kwp,
    battery_capacity_kwh,
    pv_unit_cost,
    battery_unit_cost,
    ems_fixed_cost,
    contingency_percent
):
    pv_power_kwp = safe_float(pv_power_kwp)
    battery_capacity_kwh = safe_float(
        battery_capacity_kwh
    )

    pv_unit_cost = safe_float(pv_unit_cost)
    battery_unit_cost = safe_float(
        battery_unit_cost
    )

    ems_fixed_cost = safe_float(
        ems_fixed_cost
    )

    contingency_percent = safe_float(
        contingency_percent
    )

    pv_investment = (
        pv_power_kwp
        * pv_unit_cost
    )

    battery_investment = (
        battery_capacity_kwh
        * battery_unit_cost
    )

    base_investment = (
        pv_investment
        + battery_investment
        + ems_fixed_cost
    )

    contingency_cost = (
        base_investment
        * contingency_percent
        / 100
    )

    total_investment = (
        base_investment
        + contingency_cost
    )

    return {
        "pv_investment": pv_investment,
        "battery_investment": battery_investment,
        "ems_fixed_cost": ems_fixed_cost,
        "base_investment": base_investment,
        "contingency_cost": contingency_cost,
        "total_investment": total_investment
    }


def calculate_npv(
    rate,
    cash_flows
):
    npv_value = 0.0

    for year, cash_flow in enumerate(cash_flows):
        npv_value += (
            cash_flow
            / ((1 + rate) ** year)
        )

    return npv_value


def calculate_irr(cash_flows):
    """
    Ek bağımlılık kullanmadan yaklaşık IRR hesabı.
    """

    if not cash_flows:
        return None

    has_positive = any(
        cash_flow > 0
        for cash_flow in cash_flows
    )

    has_negative = any(
        cash_flow < 0
        for cash_flow in cash_flows
    )

    if not has_positive or not has_negative:
        return None

    lower_rate = -0.99
    upper_rate = 10.0

    lower_npv = calculate_npv(
        lower_rate,
        cash_flows
    )

    upper_npv = calculate_npv(
        upper_rate,
        cash_flows
    )

    if lower_npv * upper_npv > 0:
        return None

    for _ in range(150):
        middle_rate = (
            lower_rate
            + upper_rate
        ) / 2

        middle_npv = calculate_npv(
            middle_rate,
            cash_flows
        )

        if abs(middle_npv) < 0.01:
            return middle_rate * 100

        if lower_npv * middle_npv <= 0:
            upper_rate = middle_rate
            upper_npv = middle_npv

        else:
            lower_rate = middle_rate
            lower_npv = middle_npv

    return (
        (lower_rate + upper_rate)
        / 2
    ) * 100


def calculate_economic_analysis(
    total_investment,
    battery_investment,
    annual_savings,
    annual_om_percent,
    inflation_percent,
    discount_rate_percent,
    electricity_increase_percent,
    analysis_years,
    pv_degradation_percent,
    battery_replacement_year=0,
    battery_replacement_ratio_percent=0
):
    total_investment = safe_float(
        total_investment
    )

    battery_investment = safe_float(
        battery_investment
    )

    annual_savings = safe_float(
        annual_savings
    )

    annual_om_percent = safe_float(
        annual_om_percent
    )

    inflation_percent = safe_float(
        inflation_percent
    )

    discount_rate_percent = safe_float(
        discount_rate_percent
    )

    electricity_increase_percent = safe_float(
        electricity_increase_percent
    )

    analysis_years = safe_int(
        analysis_years
    )

    pv_degradation_percent = safe_float(
        pv_degradation_percent
    )

    battery_replacement_year = safe_int(
        battery_replacement_year
    )

    battery_replacement_ratio_percent = safe_float(
        battery_replacement_ratio_percent
    )

    if total_investment <= 0:
        return None, (
            "Toplam yatırım maliyeti 0 TL'den büyük olmalıdır."
        )

    if analysis_years <= 0:
        return None, (
            "Analiz süresi en az 1 yıl olmalıdır."
        )

    discount_rate = (
        discount_rate_percent
        / 100
    )

    inflation_rate = (
        inflation_percent
        / 100
    )

    electricity_increase_rate = (
        electricity_increase_percent
        / 100
    )

    pv_degradation_rate = (
        pv_degradation_percent
        / 100
    )

    base_annual_om = (
        total_investment
        * annual_om_percent
        / 100
    )

    cash_flow_rows = []

    cumulative_cash_flow = (
        -total_investment
    )

    discounted_cumulative_cash_flow = (
        -total_investment
    )

    cash_flows = [
        -total_investment
    ]

    simple_payback_year = None
    discounted_payback_year = None

    previous_cumulative = (
        cumulative_cash_flow
    )

    previous_discounted_cumulative = (
        discounted_cumulative_cash_flow
    )

    for year in range(
        1,
        analysis_years + 1
    ):
        saving_growth = (
            (1 + electricity_increase_rate)
            ** (year - 1)
        )

        production_factor = (
            (1 - pv_degradation_rate)
            ** (year - 1)
        )

        gross_savings = (
            annual_savings
            * saving_growth
            * production_factor
        )

        annual_om_cost = (
            base_annual_om
            * (
                (1 + inflation_rate)
                ** (year - 1)
            )
        )

        battery_replacement_cost = 0.0

        if (
            battery_replacement_year > 0
            and year == battery_replacement_year
            and battery_investment > 0
        ):
            battery_replacement_cost = (
                battery_investment
                * battery_replacement_ratio_percent
                / 100
            )

        net_cash_flow = (
            gross_savings
            - annual_om_cost
            - battery_replacement_cost
        )

        discounted_cash_flow = (
            net_cash_flow
            / (
                (1 + discount_rate)
                ** year
            )
        )

        cumulative_cash_flow += (
            net_cash_flow
        )

        discounted_cumulative_cash_flow += (
            discounted_cash_flow
        )

        cash_flows.append(
            net_cash_flow
        )

        if (
            simple_payback_year is None
            and cumulative_cash_flow >= 0
            and net_cash_flow > 0
        ):
            remaining_at_start = abs(
                previous_cumulative
            )

            simple_payback_year = (
                year - 1
                + (
                    remaining_at_start
                    / net_cash_flow
                )
            )

        if (
            discounted_payback_year is None
            and discounted_cumulative_cash_flow >= 0
            and discounted_cash_flow > 0
        ):
            discounted_remaining = abs(
                previous_discounted_cumulative
            )

            discounted_payback_year = (
                year - 1
                + (
                    discounted_remaining
                    / discounted_cash_flow
                )
            )

        cash_flow_rows.append(
            {
                "year": year,
                "gross_savings": gross_savings,
                "om_cost": annual_om_cost,
                "battery_replacement_cost": (
                    battery_replacement_cost
                ),
                "net_cash_flow": net_cash_flow,
                "discounted_cash_flow": (
                    discounted_cash_flow
                ),
                "cumulative_cash_flow": (
                    cumulative_cash_flow
                ),
                "discounted_cumulative_cash_flow": (
                    discounted_cumulative_cash_flow
                )
            }
        )

        previous_cumulative = (
            cumulative_cash_flow
        )

        previous_discounted_cumulative = (
            discounted_cumulative_cash_flow
        )

    future_cash_flow_present_value = sum(
        row["discounted_cash_flow"]
        for row in cash_flow_rows
    )

    npv_value = (
        -total_investment
        + future_cash_flow_present_value
    )

    total_net_cash_flow = sum(
        row["net_cash_flow"]
        for row in cash_flow_rows
    )

    lifetime_net_profit = (
        total_net_cash_flow
        - total_investment
    )

    roi_percent = (
        lifetime_net_profit
        / total_investment
    ) * 100

    profitability_index = (
        future_cash_flow_present_value
        / total_investment
    )

    irr_percent = calculate_irr(
        cash_flows
    )

    first_year_net_benefit = (
        cash_flow_rows[0]["net_cash_flow"]
        if cash_flow_rows
        else 0
    )

    return {
        "total_investment": total_investment,
        "base_annual_om": base_annual_om,
        "first_year_net_benefit": first_year_net_benefit,
        "simple_payback_year": simple_payback_year,
        "discounted_payback_year": (
            discounted_payback_year
        ),
        "npv": npv_value,
        "irr_percent": irr_percent,
        "roi_percent": roi_percent,
        "profitability_index": profitability_index,
        "lifetime_net_profit": lifetime_net_profit,
        "cash_flow_rows": cash_flow_rows
    }, None