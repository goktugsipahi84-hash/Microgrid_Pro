def get_profile_names():
    return [
        "Ev / Konut",
        "Ticari İşletme",
        "Sanayi / Fabrika",
        "Tarımsal Arazi",
        "Kampüs",
        "Hastane",
        "Açık Arazi / Off-grid"
    ]


def get_profile_defaults(profile_name):
    profiles = {
        "Ev / Konut": {
            "project_type": "Konut",

            "voltage": "230 V",
            "frequency": "50 Hz",
            "phase": "Monofaze",
            "contract_power": 10,
            "daily_energy": 18,
            "annual_energy": 6570,
            "peak_power": 6,
            "power_factor": 0.95,
            "critical_load": 30,

            "distribution_company": "",
            "subscriber_type": "Mesken",
            "tariff_type": "Tek Zamanlı",
            "day_price": 2.59,
            "peak_price": 2.59,
            "night_price": 2.59,

            "installation_type": "Çatı",
            "roof_area": 80,
            "usable_area": 50,
            "panel_tilt": 30,
            "panel_azimuth": 180,

            "battery_brand": "",
            "battery_model": "",
            "battery_chemistry": "LiFePO4",
            "battery_capacity": 10,
            "battery_efficiency": 95,
            "battery_dod": 80,
            "battery_soc_min": 20,
            "battery_soc_max": 100,

            "inflation": 30,
            "discount_rate": 20,
            "electricity_increase": 25,
            "analysis_year": 25,

            "manual_panel_count": 0,
            "manual_inverter_count": 0,
            "manual_battery_count": 0,

            "assistant_note": (
                "Ev tipi kullanım için tahmini değerler dolduruldu. "
                "Bu profilde amaç genellikle elektrik faturasını azaltmak ve temel yedek enerji sağlamaktır. "
                "Batarya zorunlu değildir ama kesinti yaşanıyorsa önerilir."
            )
        },

        "Ticari İşletme": {
            "project_type": "Ticari",

            "voltage": "400 V",
            "frequency": "50 Hz",
            "phase": "Trifaze",
            "contract_power": 50,
            "daily_energy": 150,
            "annual_energy": 54750,
            "peak_power": 35,
            "power_factor": 0.95,
            "critical_load": 45,

            "distribution_company": "",
            "subscriber_type": "Ticarethane",
            "tariff_type": "Tek Zamanlı",
            "day_price": 4.78,
            "peak_price": 4.78,
            "night_price": 4.78,

            "installation_type": "Çatı",
            "roof_area": 400,
            "usable_area": 260,
            "panel_tilt": 25,
            "panel_azimuth": 180,

            "battery_brand": "",
            "battery_model": "",
            "battery_chemistry": "LiFePO4",
            "battery_capacity": 50,
            "battery_efficiency": 95,
            "battery_dod": 80,
            "battery_soc_min": 20,
            "battery_soc_max": 100,

            "inflation": 30,
            "discount_rate": 20,
            "electricity_increase": 25,
            "analysis_year": 25,

            "manual_panel_count": 0,
            "manual_inverter_count": 0,
            "manual_battery_count": 0,

            "assistant_note": (
                "Ticari işletme için tahmini değerler dolduruldu. "
                "Bu profilde gündüz tüketimi yüksek olduğu için güneş enerjisi doğrudan öz tüketim açısından avantajlıdır."
            )
        },

        "Sanayi / Fabrika": {
            "project_type": "Sanayi",

            "voltage": "400 V",
            "frequency": "50 Hz",
            "phase": "Trifaze",
            "contract_power": 300,
            "daily_energy": 1200,
            "annual_energy": 438000,
            "peak_power": 250,
            "power_factor": 0.90,
            "critical_load": 60,

            "distribution_company": "",
            "subscriber_type": "Sanayi",
            "tariff_type": "Çok Zamanlı",
            "day_price": 3.94,
            "peak_price": 5.89,
            "night_price": 2.12,

            "installation_type": "Çatı",
            "roof_area": 3000,
            "usable_area": 2100,
            "panel_tilt": 20,
            "panel_azimuth": 180,

            "battery_brand": "",
            "battery_model": "",
            "battery_chemistry": "LiFePO4",
            "battery_capacity": 250,
            "battery_efficiency": 95,
            "battery_dod": 80,
            "battery_soc_min": 20,
            "battery_soc_max": 100,

            "inflation": 30,
            "discount_rate": 20,
            "electricity_increase": 25,
            "analysis_year": 25,

            "manual_panel_count": 0,
            "manual_inverter_count": 0,
            "manual_battery_count": 0,

            "assistant_note": (
                "Sanayi/fabrika için tahmini değerler dolduruldu. "
                "Bu profilde pik güç, trafo kapasitesi, reaktif enerji ve çok zamanlı tarife daha önemlidir. "
                "Batarya ileride peak shaving için değerlendirilebilir."
            )
        },

        "Tarımsal Arazi": {
            "project_type": "Tarımsal",

            "voltage": "400 V",
            "frequency": "50 Hz",
            "phase": "Trifaze",
            "contract_power": 75,
            "daily_energy": 220,
            "annual_energy": 80300,
            "peak_power": 55,
            "power_factor": 0.92,
            "critical_load": 40,

            "distribution_company": "",
            "subscriber_type": "Tarımsal Sulama",
            "tariff_type": "Tek Zamanlı",
            "day_price": 3.50,
            "peak_price": 3.50,
            "night_price": 3.50,

            "installation_type": "Arazi",
            "roof_area": 0,
            "usable_area": 800,
            "panel_tilt": 30,
            "panel_azimuth": 180,

            "battery_brand": "",
            "battery_model": "",
            "battery_chemistry": "LiFePO4",
            "battery_capacity": 80,
            "battery_efficiency": 95,
            "battery_dod": 80,
            "battery_soc_min": 20,
            "battery_soc_max": 100,

            "inflation": 30,
            "discount_rate": 20,
            "electricity_increase": 25,
            "analysis_year": 25,

            "manual_panel_count": 0,
            "manual_inverter_count": 0,
            "manual_battery_count": 0,

            "assistant_note": (
                "Tarımsal arazi için tahmini değerler dolduruldu. "
                "Sulama pompaları genellikle gündüz çalıştığı için güneş enerjisiyle iyi eşleşir. "
                "Batarya sulama saatlerine göre opsiyonel değerlendirilebilir."
            )
        },

        "Kampüs": {
            "project_type": "Kampüs",

            "voltage": "400 V",
            "frequency": "50 Hz",
            "phase": "Trifaze",
            "contract_power": 500,
            "daily_energy": 1800,
            "annual_energy": 657000,
            "peak_power": 420,
            "power_factor": 0.93,
            "critical_load": 55,

            "distribution_company": "",
            "subscriber_type": "Ticarethane",
            "tariff_type": "Çok Zamanlı",
            "day_price": 4.20,
            "peak_price": 5.50,
            "night_price": 2.40,

            "installation_type": "Hibrit",
            "roof_area": 4500,
            "usable_area": 3000,
            "panel_tilt": 25,
            "panel_azimuth": 180,

            "battery_brand": "",
            "battery_model": "",
            "battery_chemistry": "LiFePO4",
            "battery_capacity": 300,
            "battery_efficiency": 95,
            "battery_dod": 80,
            "battery_soc_min": 20,
            "battery_soc_max": 100,

            "inflation": 30,
            "discount_rate": 20,
            "electricity_increase": 25,
            "analysis_year": 25,

            "manual_panel_count": 0,
            "manual_inverter_count": 0,
            "manual_battery_count": 0,

            "assistant_note": (
                "Kampüs için tahmini değerler dolduruldu. "
                "Bu profilde birden fazla bina ve farklı yük profilleri olabilir. "
                "Çatı, otopark ve açık alan hibrit tasarım mantıklı olabilir."
            )
        },

        "Hastane": {
            "project_type": "Hastane",

            "voltage": "400 V",
            "frequency": "50 Hz",
            "phase": "Trifaze",
            "contract_power": 600,
            "daily_energy": 2500,
            "annual_energy": 912500,
            "peak_power": 500,
            "power_factor": 0.95,
            "critical_load": 80,

            "distribution_company": "",
            "subscriber_type": "Ticarethane",
            "tariff_type": "Çok Zamanlı",
            "day_price": 4.50,
            "peak_price": 5.80,
            "night_price": 2.60,

            "installation_type": "Çatı",
            "roof_area": 5000,
            "usable_area": 3200,
            "panel_tilt": 25,
            "panel_azimuth": 180,

            "battery_brand": "",
            "battery_model": "",
            "battery_chemistry": "LiFePO4",
            "battery_capacity": 500,
            "battery_efficiency": 95,
            "battery_dod": 80,
            "battery_soc_min": 20,
            "battery_soc_max": 100,

            "inflation": 30,
            "discount_rate": 20,
            "electricity_increase": 25,
            "analysis_year": 25,

            "manual_panel_count": 0,
            "manual_inverter_count": 0,
            "manual_battery_count": 0,

            "assistant_note": (
                "Hastane için tahmini değerler dolduruldu. "
                "Kritik yük oranı yüksek tutuldu. "
                "Batarya ve jeneratör desteği güvenilirlik açısından önemlidir."
            )
        },

        "Açık Arazi / Off-grid": {
            "project_type": "Off-grid",

            "voltage": "400 V",
            "frequency": "50 Hz",
            "phase": "Trifaze",
            "contract_power": 0,
            "daily_energy": 120,
            "annual_energy": 43800,
            "peak_power": 35,
            "power_factor": 0.90,
            "critical_load": 70,

            "distribution_company": "",
            "subscriber_type": "Off-grid",
            "tariff_type": "Şebekesiz",
            "day_price": 0,
            "peak_price": 0,
            "night_price": 0,

            "installation_type": "Arazi",
            "roof_area": 0,
            "usable_area": 600,
            "panel_tilt": 30,
            "panel_azimuth": 180,

            "battery_brand": "",
            "battery_model": "",
            "battery_chemistry": "LiFePO4",
            "battery_capacity": 150,
            "battery_efficiency": 95,
            "battery_dod": 80,
            "battery_soc_min": 20,
            "battery_soc_max": 100,

            "inflation": 30,
            "discount_rate": 20,
            "electricity_increase": 25,
            "analysis_year": 25,

            "manual_panel_count": 0,
            "manual_inverter_count": 0,
            "manual_battery_count": 0,

            "assistant_note": (
                "Açık arazi/off-grid için tahmini değerler dolduruldu. "
                "Bu profilde batarya zorunluya yakındır. "
                "Güneş + batarya + gerekirse jeneratör hibrit sistem önerilir."
            )
        }
    }

    return profiles.get(profile_name, {})


def apply_profile_defaults(project, profile_name):
    defaults = get_profile_defaults(profile_name)

    protected_keys = [
        "project_name",
        "company",
        "customer",
        "description",
        "country",
        "city",
        "district",
        "address",
        "latitude",
        "longitude"
    ]

    for key, value in defaults.items():
        if key in protected_keys or key == "assistant_note":
            continue

        # Eski profil sözlüklerindeki `critical_load` değeri
        # yüzde oranıdır. Artık kW alanına yazılmaz.
        if key == "critical_load":
            project["critical_load_percent"] = value
            project["critical_load"] = 0.0
            continue

        project[key] = value

    project["assistant_profile"] = profile_name
    project["assistant_note"] = defaults.get("assistant_note", "")

    return project