import folium
import streamlit as st
from streamlit_folium import st_folium

from core.project_state import get_project
from services.location_search import search_location


DEFAULT_LATITUDE = 39.9208
DEFAULT_LONGITUDE = 32.8541


def safe_float(value, default_value):
    try:
        if value is None or value == "":
            return default_value

        return float(value)

    except (TypeError, ValueError):
        return default_value


def update_project_from_search(
    project,
    location_data
):
    """
    Adres aramasından gelen yaklaşık konumu
    proje bilgilerine aktarır.

    Adres araması kesin konum onayı değildir.
    """

    project["address"] = location_data.get(
        "formatted_address",
        project.get("address", "")
    )

    project["latitude"] = location_data.get(
        "latitude",
        project.get("latitude")
    )

    project["longitude"] = location_data.get(
        "longitude",
        project.get("longitude")
    )

    project["country"] = (
        location_data.get("country")
        or project.get("country", "Türkiye")
    )

    project["city"] = (
        location_data.get("city")
        or project.get("city", "")
    )

    project["district"] = (
        location_data.get("district")
        or project.get("district", "")
    )

    project["neighborhood"] = (
        location_data.get("neighborhood")
        or project.get("neighborhood", "")
    )

    project["postal_code"] = (
        location_data.get("postal_code")
        or project.get("postal_code", "")
    )

    project["location_confirmed"] = False


def initialize_map_state(project):
    default_values = {
        "pending_map_click": None,
        "last_click_info": None,
        "map_status_message": None,
        "map_coordinate_update": None,
        "map_revision": 0,

        "manual_location_latitude": safe_float(
            project.get("latitude"),
            DEFAULT_LATITUDE
        ),

        "manual_location_longitude": safe_float(
            project.get("longitude"),
            DEFAULT_LONGITUDE
        )
    }

    for key, value in default_values.items():
        if key not in st.session_state:
            st.session_state[key] = value


def queue_coordinate_update(
    latitude,
    longitude
):
    """
    Manuel koordinat alanlarını doğrudan değiştirmek yerine
    güncellemeyi bir sonraki Streamlit çalıştırmasına bırakır.

    Böylece widget oluşturulduktan sonra session_state anahtarını
    değiştirme hatası oluşmaz.
    """

    st.session_state[
        "map_coordinate_update"
    ] = {
        "latitude": float(latitude),
        "longitude": float(longitude)
    }


def apply_queued_coordinate_update():
    """
    Bekleyen koordinat güncellemesini manuel koordinat
    widgetları oluşturulmadan önce uygular.
    """

    coordinate_update = st.session_state.pop(
        "map_coordinate_update",
        None
    )

    if not coordinate_update:
        return

    st.session_state[
        "manual_location_latitude"
    ] = safe_float(
        coordinate_update.get("latitude"),
        DEFAULT_LATITUDE
    )

    st.session_state[
        "manual_location_longitude"
    ] = safe_float(
        coordinate_update.get("longitude"),
        DEFAULT_LONGITUDE
    )


def refresh_map_component():
    """
    Harita bileşenini yeni bir Streamlit anahtarıyla oluşturur.

    Böylece eski last_clicked verisi tekrar işlenmez ve
    kullanıcı aynı noktaya ikinci kez tıklayabilir.
    """

    st.session_state["map_revision"] = (
        int(
            st.session_state.get(
                "map_revision",
                0
            )
        )
        + 1
    )


def reset_map_selection(
    clear_last_click=True
):
    st.session_state[
        "pending_map_click"
    ] = None

    if clear_last_click:
        st.session_state[
            "last_click_info"
        ] = None

    refresh_map_component()


def set_map_message(
    message_type,
    message_text
):
    st.session_state[
        "map_status_message"
    ] = {
        "type": message_type,
        "text": message_text
    }


def show_status_message():
    message_data = st.session_state.pop(
        "map_status_message",
        None
    )

    if not message_data:
        return

    message_type = message_data.get(
        "type",
        "info"
    )

    message_text = message_data.get(
        "text",
        ""
    )

    if message_type == "success":
        st.success(
            message_text
        )

    elif message_type == "warning":
        st.warning(
            message_text
        )

    elif message_type == "error":
        st.error(
            message_text
        )

    else:
        st.info(
            message_text
        )


def create_map(
    project,
    pending_click
):
    center_latitude = safe_float(
        project.get("latitude"),
        DEFAULT_LATITUDE
    )

    center_longitude = safe_float(
        project.get("longitude"),
        DEFAULT_LONGITUDE
    )

    if pending_click:
        center_latitude = pending_click[
            "lat"
        ]

        center_longitude = pending_click[
            "lng"
        ]

    map_object = folium.Map(
        location=[
            center_latitude,
            center_longitude
        ],
        zoom_start=17,
        control_scale=True,
        tiles=None
    )

    folium.TileLayer(
        tiles="OpenStreetMap",
        name="Harita",
        control=True,
        overlay=False,
        show=True,
        max_native_zoom=19,
        max_zoom=20
    ).add_to(
        map_object
    )

    folium.TileLayer(
        tiles="CartoDB positron",
        name="Sade Harita",
        control=True,
        overlay=False,
        show=False,
        max_native_zoom=20,
        max_zoom=20
    ).add_to(
        map_object
    )

    folium.TileLayer(
        tiles=(
            "https://server.arcgisonline.com/"
            "ArcGIS/rest/services/"
            "World_Imagery/MapServer/"
            "tile/{z}/{y}/{x}"
        ),
        attr=(
            "Tiles © Esri — Esri, Maxar, "
            "Earthstar Geographics ve diğer "
            "veri sağlayıcıları"
        ),
        name="Uydu Görünümü",
        overlay=False,
        control=True,
        show=False,
        max_native_zoom=18,
        max_zoom=20
    ).add_to(
        map_object
    )

    project_latitude = project.get(
        "latitude"
    )

    project_longitude = project.get(
        "longitude"
    )

    has_project_coordinate = (
        project_latitude is not None
        and project_longitude is not None
    )

    if (
        project.get(
            "location_confirmed",
            False
        )
        and has_project_coordinate
    ):
        saved_latitude = safe_float(
            project_latitude,
            DEFAULT_LATITUDE
        )

        saved_longitude = safe_float(
            project_longitude,
            DEFAULT_LONGITUDE
        )

        folium.Marker(
            [
                saved_latitude,
                saved_longitude
            ],
            popup=(
                "Kayıtlı Mikroşebeke Noktası"
            ),
            tooltip=(
                "Kesin Proje Konumu"
            ),
            icon=folium.Icon(
                color="red",
                icon="bolt",
                prefix="fa"
            ),
            interactive=False
        ).add_to(
            map_object
        )

    elif has_project_coordinate:
        approximate_latitude = safe_float(
            project_latitude,
            DEFAULT_LATITUDE
        )

        approximate_longitude = safe_float(
            project_longitude,
            DEFAULT_LONGITUDE
        )

        folium.Marker(
            [
                approximate_latitude,
                approximate_longitude
            ],
            popup=(
                "Adres aramasından bulunan "
                "yaklaşık bölge"
            ),
            tooltip="Yaklaşık Konum",
            icon=folium.Icon(
                color="blue",
                icon="search",
                prefix="fa"
            ),
            interactive=False
        ).add_to(
            map_object
        )

    if pending_click:
        folium.Marker(
            [
                pending_click["lat"],
                pending_click["lng"]
            ],
            popup="Ön Seçim Noktası",
            tooltip="Ön Seçim",
            icon=folium.Icon(
                color="orange",
                icon="map-pin",
                prefix="fa"
            ),
            interactive=False
        ).add_to(
            map_object
        )

    folium.LayerControl().add_to(
        map_object
    )

    return map_object


def show_maps():
    project = get_project()

    project.setdefault(
        "location_confirmed",
        False
    )

    project.setdefault(
        "neighborhood",
        ""
    )

    project.setdefault(
        "postal_code",
        ""
    )

    initialize_map_state(
        project
    )

    # Bu işlem bütün manuel koordinat
    # widgetlarından önce yapılmalıdır.
    apply_queued_coordinate_update()

    st.title(
        "🗺️ Harita ve Konum Seçimi"
    )

    st.write(
        "Adres bilgileriyle yaklaşık bölgeyi bul. "
        "Ardından haritada ilk tıklamayla ön seçim yap, "
        "ikinci tıklamayla kesin proje konumunu kaydet."
    )

    show_status_message()

    st.divider()

    st.subheader(
        "📍 Adres Bilgileri"
    )

    address_col1, address_col2 = (
        st.columns(2)
    )

    with address_col1:
        project["country"] = (
            st.text_input(
                "Ülke",
                value=project.get(
                    "country",
                    "Türkiye"
                ),
                max_chars=120
            )
        )

        project["city"] = (
            st.text_input(
                "İl",
                value=project.get(
                    "city",
                    ""
                ),
                max_chars=120
            )
        )

        project["district"] = (
            st.text_input(
                "İlçe",
                value=project.get(
                    "district",
                    ""
                ),
                max_chars=120
            )
        )

    with address_col2:
        project["neighborhood"] = (
            st.text_input(
                "Mahalle",
                value=project.get(
                    "neighborhood",
                    ""
                ),
                max_chars=120
            )
        )

        project["address"] = (
            st.text_area(
                "Sokak / Açık Adres",
                value=project.get(
                    "address",
                    ""
                ),
                placeholder=(
                    "Örn: Mahalle, cadde veya sokak ve bina numarası"
                ),
                max_chars=500
            )
        )

    search_col1, search_col2 = (
        st.columns(
            [1, 2]
        )
    )

    with search_col1:
        search_button = st.button(
            "Bölgeyi Haritada Bul",
            type="primary",
            width="stretch"
        )

    with search_col2:
        st.info(
            "Adres araması yalnızca haritayı yaklaşık "
            "bölgeye götürür. Kesin konum, haritadan "
            "ikinci tıklamada veya manuel kayıtla onaylanır."
        )

    if search_button:
        location_data, error = (
            search_location(
                project.get(
                    "country",
                    "Türkiye"
                ),
                project.get(
                    "city",
                    ""
                ),
                project.get(
                    "district",
                    ""
                ),
                project.get(
                    "neighborhood",
                    ""
                ),
                project.get(
                    "address",
                    ""
                )
            )
        )

        if error:
            st.error(
                error
            )

        elif not location_data:
            st.error(
                "Konum servisi geçerli bir "
                "sonuç döndürmedi."
            )

        else:
            update_project_from_search(
                project,
                location_data
            )

            found_latitude = safe_float(
                location_data.get(
                    "latitude"
                ),
                DEFAULT_LATITUDE
            )

            found_longitude = safe_float(
                location_data.get(
                    "longitude"
                ),
                DEFAULT_LONGITUDE
            )

            queue_coordinate_update(
                found_latitude,
                found_longitude
            )

            reset_map_selection()

            set_map_message(
                "success",
                (
                    "Bölge bulundu. Henüz kesin konum "
                    "kaydedilmedi. Şimdi haritadan tam "
                    "noktayı seçebilirsin."
                )
            )

            st.rerun()

    st.divider()

    st.subheader(
        "✍️ Manuel Koordinat"
    )

    manual_col1, manual_col2 = (
        st.columns(2)
    )

    with manual_col1:
        manual_latitude = (
            st.number_input(
                "Enlem",
                min_value=-90.0,
                max_value=90.0,
                format="%.6f",
                key=(
                    "manual_location_latitude"
                )
            )
        )

    with manual_col2:
        manual_longitude = (
            st.number_input(
                "Boylam",
                min_value=-180.0,
                max_value=180.0,
                format="%.6f",
                key=(
                    "manual_location_longitude"
                )
            )
        )

    manual_button_col1, manual_button_col2 = (
        st.columns(2)
    )

    with manual_button_col1:
        if st.button(
            "Manuel Koordinatı Kaydet",
            type="primary",
            width="stretch"
        ):
            project["latitude"] = float(
                manual_latitude
            )

            project["longitude"] = float(
                manual_longitude
            )

            project[
                "location_confirmed"
            ] = True

            reset_map_selection()

            set_map_message(
                "success",
                (
                    "Manuel koordinat kesin proje "
                    "konumu olarak kaydedildi."
                )
            )

            st.rerun()

    with manual_button_col2:
        if st.button(
            "Kayıtlı Konumu Temizle",
            width="stretch"
        ):
            project["latitude"] = None
            project["longitude"] = None

            project[
                "location_confirmed"
            ] = False

            queue_coordinate_update(
                DEFAULT_LATITUDE,
                DEFAULT_LONGITUDE
            )

            reset_map_selection()

            set_map_message(
                "success",
                (
                    "Kayıtlı proje konumu "
                    "temizlendi."
                )
            )

            st.rerun()

    if project.get(
        "location_confirmed",
        False
    ):
        st.success(
            "✅ Kesin proje konumu kullanıcı "
            "tarafından onaylandı."
        )

    else:
        st.warning(
            "⏳ Henüz kesin proje konumu kaydedilmedi."
        )

    st.divider()

    st.subheader(
        "🖱️ Harita Üzerinden Tam Nokta Seç"
    )

    pending_click = st.session_state.get(
        "pending_map_click"
    )

    if pending_click is None:
        st.warning(
            "Durum: Haritada bir noktaya kısa tek "
            "tık yap. Bu tıklama ön seçim olacak."
        )

    else:
        st.info(
            f"Ön seçim alındı: "
            f"{pending_click['lat']:.6f}, "
            f"{pending_click['lng']:.6f}. "
            "Şimdi ikinci tıkladığın nokta kesin "
            "konum olarak kaydedilecek."
        )

    if st.button(
        "Harita Seçimini Sıfırla"
    ):
        reset_map_selection()

        set_map_message(
            "info",
            (
                "Harita üzerindeki ön seçim "
                "sıfırlandı."
            )
        )

        st.rerun()

    map_object = create_map(
        project,
        pending_click
    )

    map_key = (
        "location_select_map_"
        f"{st.session_state.get('map_revision', 0)}"
    )

    map_data = st_folium(
        map_object,
        height=540,
        width=None,
        key=map_key,
        returned_objects=[
            "last_clicked"
        ]
    )

    if (
        map_data
        and map_data.get(
            "last_clicked"
        )
    ):
        clicked_latitude = float(
            map_data[
                "last_clicked"
            ]["lat"]
        )

        clicked_longitude = float(
            map_data[
                "last_clicked"
            ]["lng"]
        )

        st.session_state[
            "last_click_info"
        ] = {
            "lat": clicked_latitude,
            "lng": clicked_longitude
        }

        if st.session_state.get(
            "pending_map_click"
        ) is None:
            st.session_state[
                "pending_map_click"
            ] = {
                "lat": clicked_latitude,
                "lng": clicked_longitude
            }

            refresh_map_component()

            set_map_message(
                "warning",
                (
                    "İlk tıklama ön seçim olarak alındı. "
                    "İkinci tıklayacağın yer kesin "
                    "konum olacak."
                )
            )

            st.rerun()

        else:
            project[
                "latitude"
            ] = clicked_latitude

            project[
                "longitude"
            ] = clicked_longitude

            project[
                "location_confirmed"
            ] = True

            # Manuel koordinat widgetları bu çalıştırmada
            # oluşturulduğu için burada doğrudan değiştirilmez.
            queue_coordinate_update(
                clicked_latitude,
                clicked_longitude
            )

            st.session_state[
                "pending_map_click"
            ] = None

            refresh_map_component()

            set_map_message(
                "success",
                (
                    "Kesin proje konumu kaydedildi: "
                    f"{clicked_latitude:.6f}, "
                    f"{clicked_longitude:.6f}"
                )
            )

            st.rerun()

    last_click_info = st.session_state.get(
        "last_click_info"
    )

    if last_click_info:
        st.caption(
            "Son algılanan harita tıklaması: "
            f"{last_click_info['lat']:.6f}, "
            f"{last_click_info['lng']:.6f}"
        )

    else:
        st.caption(
            "Henüz harita tıklaması algılanmadı."
        )

    st.divider()

    st.subheader(
        "📌 Kayıtlı Konum Özeti"
    )

    summary_col1, summary_col2 = (
        st.columns(2)
    )

    with summary_col1:
        st.info(
            f"""
**Ülke:** {project.get("country") or "-"}

**İl:** {project.get("city") or "-"}

**İlçe:** {project.get("district") or "-"}

**Mahalle:** {project.get("neighborhood") or "-"}

**Posta Kodu:** {project.get("postal_code") or "-"}

**Adres:** {project.get("address") or "-"}
"""
        )

    with summary_col2:
        if project.get(
            "location_confirmed",
            False
        ):
            final_latitude = safe_float(
                project.get("latitude"),
                DEFAULT_LATITUDE
            )

            final_longitude = safe_float(
                project.get("longitude"),
                DEFAULT_LONGITUDE
            )

            st.success(
                f"""
**Durum:** Kesin konum onaylandı ✅

**Enlem:** {final_latitude:.6f}

**Boylam:** {final_longitude:.6f}
"""
            )

        else:
            st.warning(
                """
**Durum:** Kesin konum bekleniyor ⏳

Adres araması yapılmış olsa bile koordinatlar henüz
proje konumu olarak onaylanmadı.
"""
            )

    st.caption(
        "Uydu görünümüne geçip tam çatı veya arazi "
        "üzerinde ilk tıklamayla ön seçim, ikinci "
        "tıklamayla kesin seçim yapabilirsin."
    )