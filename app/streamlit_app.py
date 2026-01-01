import streamlit as st
import duckdb
import altair as alt
import pandas as pd

st.set_page_config(
    page_title="MLBB Victory Command Center",
    page_icon="⚔️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    h1, h2, h3 {
        font-family: 'Segoe UI', sans-serif;
        font-weight: 700;
    }
    div[data-testid="metric-container"] {
        background-color: #1E1E1E;
        border: 1px solid #333;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.3);
        transition: transform 0.2s;
    }
    div[data-testid="metric-container"]:hover {
        transform: scale(1.02);
        border-color: #FFD700; 
    }
    hr {
        margin-top: 1rem;
        margin-bottom: 1rem;
        border: 0;
        border-top: 1px solid #444;
    }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("⚔️ Command Center")
    st.markdown("---")
    st.markdown("**Status Sistem:**")
    st.info("🟢 Database Connected")
    st.info("🟢 Weather Service Online")
    
    st.markdown("---")
    st.write("Aplikasi ini membantu Player menentukan waktu terbaik untuk *Push Rank* berdasarkan analisis data historis dan kondisi fisik.")

try:
    con = duckdb.connect("mlbb.duckdb")
    con.execute("INSTALL httpfs;")
    con.execute("LOAD httpfs;")
    con.execute("""
    SET s3_endpoint='localhost:9000';
    SET s3_access_key_id='minioadmin';
    SET s3_secret_access_key='minioadmin';
    SET s3_use_ssl=false;
    SET s3_url_style='path';
    """)
    
    df = con.execute("""
    SELECT *
    FROM gold_time_recommendation
    ORDER BY play_time_slot
    """).fetchdf()

    if df.empty:
        st.error("Data historis tidak ditemukan. Silakan cek pipeline data Anda.")
        st.stop()
        
    best = df.sort_values("winrate", ascending=False).iloc[0]

    weather = con.execute("""
    SELECT rain, CAST(date AS DATE) AS date
    FROM read_csv_auto('s3://bronze/weather/weather.csv')
    WHERE CAST(date AS DATE) <= CURRENT_DATE
    ORDER BY date DESC
    LIMIT 1
    """).fetchone()

    rain_now = weather[0] if weather else None
    
except Exception as e:
    st.error(f"Terjadi kesalahan koneksi database: {e}")
    st.stop()

def adjust_recommendation(base, rain):
    if rain is None:
        return base + " (Data Cuaca N/A)", "warning"
    if rain and base == "DISARANKAN PUSH RANK":
        return "BOLEH PUSH RANK (HATI-HATI: HUJAN)", "warning"
    if rain:
        return "SEBAIKNYA TUNDA PUSH RANK (HUJAN DERAS)", "error"
    if "SANGAT DISARANKAN" in base or "DISARANKAN" in base:
         return f"{base}", "success"
    return base, "info"

final_text, status_color = adjust_recommendation(
    best.recommendation,
    rain_now
)

st.title("Analisis & Prediksi Kemenangan")
st.markdown(f"Update Terakhir: **{pd.Timestamp.now().strftime('%d %B %Y')}**")

decision_container = st.container()
with decision_container:
    if status_color == "success":
        st.success(f"### {final_text}\n**Kondisi Prima:** Historis Winrate Tinggi & Cuaca Mendukung.")
    elif status_color == "warning":
        st.warning(f"### {final_text}\n**Perhatian:** Ada faktor risiko.")
    elif status_color == "error":
        st.error(f"### {final_text}\n**Peringatan:** Risiko loss streak tinggi.")
    else:
        st.info(f"### {final_text}")

st.markdown("---")

st.subheader("Statistik Kunci")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(label="Tipe Hari", value=best.day_type)
with col2:
    st.metric(label="Jam Emas (Golden Hour)", value=best.play_time_slot, delta="Recommended")
with col3:
    st.metric(label="Winrate", value=f"{best.winrate}%", delta_color="normal")
with col4:
    cuaca_val = "Hujan 🌧️" if rain_now else "Cerah ☀️"
    st.metric(label="Kondisi Langit", value=cuaca_val)

st.markdown("### Deep Dive Analytics")

tab1, tab2, tab3 = st.tabs(["Performa Winrate", "Volume Pertandingan", "Tabel Data"])

with tab1:
    col_filter, col_chart = st.columns([1, 3])
    
    with col_filter:
        st.markdown("**Filter Data**")
        day_filter = st.selectbox(
            "Pilih Tipe Hari:",
            options=["School Day", "Non School Day"],
            index=0
        )
        st.caption("Grafik akan menyesuaikan berdasarkan filter hari yang dipilih.")

    with col_chart:
        df_filtered = df[df["day_type"] == day_filter]
        
        chart_winrate = alt.Chart(df_filtered).mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5).encode(
            x=alt.X("play_time_slot:N", title="Slot Waktu", sort=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("winrate:Q", title="Win Rate (%)", scale=alt.Scale(domain=[0, 100])),
            color=alt.condition(
                alt.datum.winrate >= 55,
                alt.value("#00C851"),  
                alt.value("#ff4444")   
            ),
            tooltip=[
                alt.Tooltip("play_time_slot", title="Jam"),
                alt.Tooltip("winrate", title="Winrate", format=".1f"),
                alt.Tooltip("total_match", title="Jumlah Match")
            ]
        ).properties(
            height=350,
            title=f"Distribusi Winrate ({day_filter})"
        )
        
        rule = alt.Chart(pd.DataFrame({'y': [50]})).mark_rule(color='white', strokeDash=[5, 5]).encode(y='y')
        
        st.altair_chart(chart_winrate + rule, use_container_width=True)

with tab2:
    chart_volume = alt.Chart(df).mark_bar().encode(
        x=alt.X("play_time_slot:N", title="Jam Bermain", sort=["Pagi (06-11)", "Siang (11-15)", "Sore (15-18)", "Malam (18-24)"]),
        y=alt.Y("total_match:Q", title="Total Aktivitas"),
        tooltip=["play_time_slot", "total_match"],
        color=alt.Color("play_time_slot:N", legend=None) 
    ).properties(height=350, title="Kepadatan Jadwal Main")
    
    st.altair_chart(chart_volume, use_container_width=True)

with tab3:
    st.markdown("Detail lengkap data historis:")
    st.dataframe(
        df.style.highlight_max(axis=0, subset=['winrate'], color='#155724'),
        use_container_width=True
    )

st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: grey;'>
        <small>MLBB Push Rank Advisor | Powered by DuckDB & MinIO | Data Lake Architecture</small>
    </div>
    """, unsafe_allow_html=True
)