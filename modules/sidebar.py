import streamlit as st
from streamlit_option_menu import option_menu


def show_sidebar():
    with st.sidebar:
        st.markdown(
            "## ⚡ Microgrid Pro"
        )

        st.caption(
            "Mikroşebeke Tasarım ve Fizibilite Platformu"
        )

        st.divider()

        selected_page = option_menu(
            menu_title=None,

            options=[
                "Dashboard",
                "Genel Bilgiler",
                "Harita",
                "PV Sistemi",
                "Batarya",
                "Şebeke",
                "Sistem Önerisi",
                "Simülasyon",
                "Senaryo Karşılaştırma",
                "Ekonomik Analiz",
                "Proje Kontrolü",
                "Sistem Testi",
                "Rapor",
                "Proje Dosyaları"
            ],

            icons=[
                "house-door",
                "clipboard-data",
                "geo-alt",
                "sun",
                "battery-charging",
                "lightning-charge",
                "cpu",
                "activity",
                "bar-chart",
                "cash-stack",
                "shield-check",
                "check2-square",
                "file-earmark-pdf",
                "folder"
            ],

            menu_icon="grid",
            default_index=0,

            styles={
                "container": {
                    "padding": "0",
                    "margin": "0",
                    "background-color": "transparent"
                },

                "icon": {
                    "color": "#CBD5E1",
                    "font-size": "17px"
                },

                "nav-link": {
                    "font-size": "15px",
                    "text-align": "left",
                    "margin": "4px 0",
                    "padding": "10px 12px",
                    "border-radius": "8px",
                    "color": "#E2E8F0",
                    "background-color": "transparent",
                    "white-space": "nowrap"
                },

                "nav-link-selected": {
                    "background-color": "#2563EB",
                    "color": "#FFFFFF",
                    "font-weight": "600"
                }
            }
        )

        st.divider()

        st.caption(
            "Teknik Tasarım • Enerji Analizi • Ekonomik Fizibilite"
        )

    return selected_page