import json
import math
from pathlib import Path


DATABASE_PATH = Path(__file__).resolve().parent.parent / "database"


def load_json(filename):

    file_path = DATABASE_PATH / filename

    with open(file_path, "r", encoding="utf-8") as file:

        return json.load(file)


def get_item_by_id(items, item_id):

    if item_id is None:

        return None

    for item in items:

        if item["id"] == item_id:

            return item

    return None


def calculate_recommended_pv_power(annual_energy_kwh, solar_yield_kwh_per_kwp=1500):

    if annual_energy_kwh <= 0:

        return 0

    return annual_energy_kwh / solar_yield_kwh_per_kwp


def calculate_panel_area(panel):

    return (panel["length_mm"] / 1000) * (panel["width_mm"] / 1000)


def select_default_panel():

    panels = load_json("panels.json")

    if not panels:

        return None

    return max(panels, key=lambda panel: panel["power_wp"])


def select_default_inverter(required_pv_kwp):

    inverters = load_json("inverters.json")

    if not inverters or required_pv_kwp <= 0:

        return None, 0

    sorted_inverters = sorted(inverters, key=lambda inv: inv["power_kw"])

    selected = sorted_inverters[-1]

    for inverter in sorted_inverters:

        if inverter["power_kw"] >= required_pv_kwp * 0.8:

            selected = inverter

            break

    inverter_count = math.ceil((required_pv_kwp * 0.85) / selected["power_kw"])

    return selected, inverter_count


def select_default_battery(daily_energy_kwh, backup_hours=4):

    batteries = load_json("batteries.json")

    if not batteries or daily_energy_kwh <= 0:

        return None, 0

    hourly_average = daily_energy_kwh / 24

    required_backup_kwh = hourly_average * backup_hours

    sorted_batteries = sorted(
        batteries,
        key=lambda battery: battery["usable_capacity_kwh"]
    )

    selected = sorted_batteries[-1]

    for battery in sorted_batteries:

        if battery["usable_capacity_kwh"] >= required_backup_kwh:

            selected = battery

            break

    battery_count = math.ceil(
        required_backup_kwh / selected["usable_capacity_kwh"]
    )

    return selected, battery_count


def generate_recommendation(project):

    panels = load_json("panels.json")

    inverters = load_json("inverters.json")

    batteries = load_json("batteries.json")

    annual_energy = float(project.get("annual_energy", 0))

    daily_energy = float(project.get("daily_energy", 0))

    usable_area = float(project.get("usable_area", 0))

    roof_area = float(project.get("roof_area", 0))

    available_area = usable_area if usable_area > 0 else roof_area

    recommended_pv_kwp = calculate_recommended_pv_power(annual_energy)

    selected_panel = get_item_by_id(
        panels,
        project.get("selected_panel_id")
    )

    if selected_panel is None:

        selected_panel = select_default_panel()

    panel_count = 0

    actual_pv_kwp = 0

    required_area = 0

    if selected_panel and recommended_pv_kwp > 0:

        panel_power_kw = selected_panel["power_wp"] / 1000

        panel_area_m2 = calculate_panel_area(selected_panel)

        panel_count = math.ceil(recommended_pv_kwp / panel_power_kw)

        if int(project.get("manual_panel_count", 0)) > 0:

            panel_count = int(project["manual_panel_count"])

        required_area = panel_count * panel_area_m2

        if available_area > 0 and required_area > available_area:

            max_panel_count = math.floor(available_area / panel_area_m2)

            panel_count = max_panel_count

            required_area = panel_count * panel_area_m2

        actual_pv_kwp = panel_count * panel_power_kw

    selected_inverter = get_item_by_id(
        inverters,
        project.get("selected_inverter_id")
    )

    if selected_inverter is None:

        selected_inverter, inverter_count = select_default_inverter(actual_pv_kwp)

    else:

        inverter_count = math.ceil((actual_pv_kwp * 0.85) / selected_inverter["power_kw"]) if actual_pv_kwp > 0 else 0

    if int(project.get("manual_inverter_count", 0)) > 0:

        inverter_count = int(project["manual_inverter_count"])

    selected_battery = get_item_by_id(
        batteries,
        project.get("selected_battery_id")
    )

    if selected_battery is None:

        selected_battery, battery_count = select_default_battery(daily_energy)

    else:

        hourly_average = daily_energy / 24 if daily_energy > 0 else 0

        required_backup_kwh = hourly_average * 4

        battery_count = math.ceil(
            required_backup_kwh / selected_battery["usable_capacity_kwh"]
        ) if selected_battery["usable_capacity_kwh"] > 0 else 0

    if int(project.get("manual_battery_count", 0)) > 0:

        battery_count = int(project["manual_battery_count"])

    estimated_annual_production = actual_pv_kwp * 1500

    total_battery_capacity = 0

    if selected_battery:

        total_battery_capacity = battery_count * selected_battery["usable_capacity_kwh"]

    return {
        "recommended_pv_kwp": recommended_pv_kwp,
        "actual_pv_kwp": actual_pv_kwp,
        "panel": selected_panel,
        "panel_count": panel_count,
        "required_area_m2": required_area,
        "inverter": selected_inverter,
        "inverter_count": inverter_count,
        "battery": selected_battery,
        "battery_count": battery_count,
        "total_battery_capacity": total_battery_capacity,
        "estimated_annual_production": estimated_annual_production,
        "panels": panels,
        "inverters": inverters,
        "batteries": batteries
    }