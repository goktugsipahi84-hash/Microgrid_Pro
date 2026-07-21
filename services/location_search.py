from geopy.exc import GeocoderServiceError, GeocoderTimedOut
from geopy.geocoders import Nominatim


MAX_QUERY_LENGTH = 500


def _clean_text(value, max_length):
    if value is None:
        return ""

    return " ".join(str(value).strip().split())[:max_length]


def build_address_query(country, city, district, neighborhood, address):
    parts = [
        _clean_text(address, 250),
        _clean_text(neighborhood, 100),
        _clean_text(district, 100),
        _clean_text(city, 100),
        _clean_text(country, 100),
    ]

    return ", ".join(part for part in parts if part)[:MAX_QUERY_LENGTH]


def search_location(country, city, district, neighborhood, address):
    query = build_address_query(country, city, district, neighborhood, address)

    if not query:
        return None, "Aranacak adres bilgisi boş olamaz."

    try:
        geolocator = Nominatim(
            user_agent="microgrid-pro-location-search/1.0",
            timeout=10,
        )

        location = geolocator.geocode(
            query,
            addressdetails=True,
            exactly_one=True,
            timeout=10,
        )

        if location is None:
            return None, (
                "Konum bulunamadı. İl, ilçe veya mahalle bilgisini "
                "daha net yazmayı dene."
            )

        raw = location.raw if isinstance(location.raw, dict) else {}
        raw_address = raw.get("address", {})
        if not isinstance(raw_address, dict):
            raw_address = {}

        latitude = float(location.latitude)
        longitude = float(location.longitude)

        if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
            return None, "Konum servisi geçersiz koordinat döndürdü."

        return {
            "query": query,
            "formatted_address": _clean_text(location.address, 500),
            "latitude": latitude,
            "longitude": longitude,
            "country": _clean_text(raw_address.get("country", country), 120),
            "city": _clean_text(
                raw_address.get("province")
                or raw_address.get("state")
                or raw_address.get("city")
                or city,
                120,
            ),
            "district": _clean_text(
                raw_address.get("town")
                or raw_address.get("county")
                or raw_address.get("district")
                or district,
                120,
            ),
            "neighborhood": _clean_text(
                raw_address.get("suburb")
                or raw_address.get("neighbourhood")
                or raw_address.get("quarter")
                or neighborhood,
                120,
            ),
            "postal_code": _clean_text(raw_address.get("postcode", ""), 20),
        }, None

    except GeocoderTimedOut:
        return None, "Konum servisi zaman aşımına uğradı. Tekrar dene."
    except GeocoderServiceError:
        return None, "Konum servisine ulaşılamadı. Daha sonra tekrar dene."
    except (TypeError, ValueError, KeyError):
        return None, "Konum servisi yanıtı güvenli biçimde işlenemedi."
