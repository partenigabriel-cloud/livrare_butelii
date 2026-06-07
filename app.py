import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium

# Configurare pagină pentru ecrane de mobil/tabletă
st.set_page_config(page_title="Distribuție Butelii", layout="wide")

st.title("🚚 Sistem Organizare Livrări Butelii")

# 1. DATE FICTIVE (În mod normal, acestea vin automat din Google Sheets)
@st.cache_data(ttl=10) # Se reîmprospătează la fiecare 10 secunde
def incarca_comenzi():
    # Simulăm mesaje primite de la clienți
    date = {
        'ID': [1, 2, 3, 4],
        'Telefon': ['0740111222', '0751333444', '0722555666', '0733777888'],
        'Mesaj/Adresă': ['Strada Eroilor, Husi - Urgent', 'Strada Stefan cel Mare, Husi', 'Duda-Epureni', 'Pădureni'],
        'Zona': ['Huși-Oraș', 'Huși-Oraș', 'Zonă Rurală', 'Zonă Rurală'],
        'Lat': [46.6741, 46.6795, 46.7022, 46.6125],  # Coordonate aproximative pentru hartă
        'Lon': [28.0654, 28.0580, 28.0410, 28.0811],
        'Status': ['În așteptare', 'În așteptare', 'În așteptare', 'În așteptare']
    }
    return pd.DataFrame(date)

if 'comenzi_df' not in st.session_state:
    st.session_state.comenzi_df = incarca_comenzi()

df = st.session_state.comenzi_df

# 2. FILTRE ȘI ORGANIZARE PE ZONE
st.subheader("📁 Filtrare Rapidă Traseu")
zona_selectata = st.selectbox("Selectează Zona pentru încărcare:", ["Toate", "Huși-Oraș", "Zonă Rurală"])

if zona_selectata != "Toate":
    df_filtrat = df[df['Zona'] == zona_selectata]
else:
    df_filtrat = df

# 3. AFISARE HARTĂ INTERACTIVĂ
st.subheader("🗺️ Vizualizare Traseu Clienți")
if not df_filtrat.empty:
    # Centrăm harta pe Huși
    harta = folium.Map(location=[46.6741, 28.0654], zoom_start=12)
    
    # Adăugăm fiecare client pe hartă
    for idx, row in df_filtrat.iterrows():
        culoare = "red" if "Urgent" in row['Mesaj/Adresă'] else "blue"
        folium.Marker(
            location=[row['Lat'], row['Lon']],
            popup=f"Tel: {row['Telefon']}<br>{row['Mesaj/Adresă']}",
            icon=folium.Icon(color=culoare, icon="info-sign")
        ).add_to(harta)
    
    # Randăm harta în Streamlit
    st_folium(harta, width=700, height=400)
else:
    st.info("Nu sunt comenzi în această zonă.")

# 4. TABEL DE MANAGEMENT ȘI MARCARE LIVRARE
st.subheader("📋 Listă Comenzi Active")

for idx, row in df_filtrat.iterrows():
    # Creăm un rând vizual pentru fiecare comandă, optimizat pentru deget pe telefon
    with st.container():
        col1, col2, col3 = st.columns([2, 4, 2])
        with col1:
            st.markdown(f"**📞 {row['Telefon']}**")
        with col2:
            st.write(row['Mesaj/Adresă'])
        with col3:
            # Buton mare pentru marcare livrare
            if st.button(f"✅ Finalizat", key=f"btn_{row['ID']}"):
                st.success(f"Comanda {row['ID']} a fost eliminată din traseu!")
                # Aici în codul final vom șterge sau schimba statusul în Google Sheets
        st.markdown("---")
