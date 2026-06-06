# app.py
# ============================================================
# ZISWAF-LOOP
# Tahap 1: Core Architecture, Authentication,
# Wakif/Investor Dashboard
# ============================================================
import folium
import plotly.graph_objects as go
import numpy_financial as npf

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

import io
from datetime import datetime, timedelta
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from streamlit_folium import st_folium
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import time

# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="ZISWAF-LOOP",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# ADVANCED CSS - GLASSMORPHISM + PREMIUM UI
# ============================================================

st.markdown(
    """
<style>

@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"]{
    font-family: 'Poppins', sans-serif;
}

.stApp{
    background:
    radial-gradient(circle at top left, rgba(0,255,170,0.20), transparent 35%),
    radial-gradient(circle at top right, rgba(0,150,255,0.20), transparent 35%),
    radial-gradient(circle at bottom left, rgba(255,255,255,0.08), transparent 30%),
    linear-gradient(135deg,#07121f,#0d1f2d,#132f3d);
    background-size: 400% 400%;
    animation: gradientMove 18s ease infinite;
}

@keyframes gradientMove{
    0%{background-position:0% 50%;}
    50%{background-position:100% 50%;}
    100%{background-position:0% 50%;}
}

.block-container{
    padding-top:1rem;
    padding-bottom:2rem;
}

.glass-card{
    background: rgba(255,255,255,0.08);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border:1px solid rgba(255,255,255,0.12);
    border-radius:24px;
    padding:25px;
    margin-bottom:15px;
    box-shadow:0 8px 32px rgba(0,0,0,0.25);
}

.metric-card{
    background: rgba(255,255,255,0.08);
    backdrop-filter: blur(15px);
    border-radius:20px;
    padding:15px;
    border:1px solid rgba(255,255,255,0.1);
    box-shadow:0 8px 25px rgba(0,0,0,0.15);
}

.hero-title{
    font-size:48px;
    font-weight:800;
    background: linear-gradient(90deg,#00F5A0,#00D9F5,#FFFFFF);
    -webkit-background-clip:text;
    -webkit-text-fill-color:transparent;
}

.hero-sub{
    color:#d7e3ee;
    font-size:18px;
}

div[data-testid="stMetric"]{
    background: rgba(255,255,255,0.08);
    border:1px solid rgba(255,255,255,0.1);
    padding:15px;
    border-radius:18px;
    backdrop-filter: blur(15px);
}

section[data-testid="stSidebar"]{
    background: rgba(8,16,24,0.90);
    border-right:1px solid rgba(255,255,255,0.08);
}

.stButton > button{
    width:100%;
    border:none;
    border-radius:15px;
    padding:0.8rem;
    font-weight:700;
    color:white;
    background: linear-gradient(
        90deg,
        #00C853,
        #00E676,
        #00BFA5
    );
    transition:0.3s;
}

.stButton > button:hover{
    transform: translateY(-2px);
    box-shadow:0 10px 25px rgba(0,255,170,0.35);
}

div[data-baseweb="input"]{
    border-radius:14px !important;
}

.login-container{
    background: rgba(255,255,255,0.08);
    backdrop-filter: blur(20px);
    padding:30px;
    border-radius:25px;
    border:1px solid rgba(255,255,255,0.10);
    box-shadow:0 8px 30px rgba(0,0,0,0.30);
}

.footer-tag{
    text-align:center;
    color:#9fb3c8;
    margin-top:20px;
}

</style>
    """,
    unsafe_allow_html=True
)

# ============================================================
# SESSION STATE INITIALIZATION
# ============================================================

def init_session_state():

    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False

    if "username" not in st.session_state:
        st.session_state.username = ""

    if "role" not in st.session_state:
        st.session_state.role = None

    if "ledger" not in st.session_state:
        st.session_state.ledger = []

    if "project_target" not in st.session_state:
        st.session_state.project_target = 5_000_000_000

    if "project_funding" not in st.session_state:
        st.session_state.project_funding = 1_350_000_000

    if "total_donors" not in st.session_state:
        st.session_state.total_donors = 842

# ============================================================
# MOCK DATABASE
# ============================================================

USER_DB = {
    "wakif": {
        "password": "12345",
        "role": "Wakif/Investor"
    },
    "investor": {
        "password": "12345",
        "role": "Wakif/Investor"
    },
    "nazhir": {
        "password": "admin123",
        "role": "Nazhir (Admin)"
    }
}

# ============================================================
# AUTH FUNCTIONS
# ============================================================

def login_user(username, password):

    if username in USER_DB:
        if USER_DB[username]["password"] == password:

            st.session_state.logged_in = True
            st.session_state.username = username
            st.session_state.role = USER_DB[username]["role"]

            return True

    return False


def register_user(username, password, role):

    if username in USER_DB:
        return False

    USER_DB[username] = {
        "password": password,
        "role": role
    }

    return True


def logout():
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.role = None
    st.rerun()

# ============================================================
# AUTH PAGE
# ============================================================

def authentication_page():

    st.markdown(
        """
        <div class="glass-card">
            <div class="hero-title">♻️ ZISWAF-LOOP</div>
            <div class="hero-sub">
                Infrastruktur Circular Economy Berbasis Green Waqf & AIoT
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="glass-card">

        <h2>🎯 Demo Account untuk Dewan Juri</h2>

        <p>
        Silakan gunakan akun berikut untuk mencoba seluruh fitur
        ZISWAF-LOOP.
        </p>

        <hr>

        <h3>👤 Wakif</h3>

        <ul>
            <li><b>Username:</b> wakif</li>
            <li><b>Password:</b> 12345</li>
            <li>
                Hak Akses:
                Donasi Wakaf Digital,
                Monitoring Pendanaan,
                Carbon Credit Tracker,
                Environmental Impact Dashboard.
            </li>
        </ul>

        <hr>

        <h3>💰 Investor</h3>

        <ul>
            <li><b>Username:</b> investor</li>
            <li><b>Password:</b> 12345</li>
            <li>
                Hak Akses:
                Monitoring Investasi Green Waqf,
                Carbon Credit Monitoring,
                Circular Economy Dashboard.
            </li>
        </ul>

        <hr>

        <h3>🛠️ Nazhir (Administrator)</h3>

        <ul>
            <li><b>Username:</b> nazhir</li>
            <li><b>Password:</b> admin123</li>
            <li>
                Hak Akses:
                IoT Telemetry,
                GIS Spatial Monitoring,
                AI Forecasting,
                Financial Engine,
                Risk Analytics,
                Executive Reporting.
            </li>
        </ul>

        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns([1,1.2,1])

    with col2:

        tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])

        with tab1:

            st.markdown('<div class="login-container">', unsafe_allow_html=True)

            username = st.text_input("Username")
            password = st.text_input("Password", type="password")

            if st.button("Masuk ke Platform"):

                if login_user(username, password):
                    st.success("Login berhasil.")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error("Username atau password salah.")

            st.markdown('</div>', unsafe_allow_html=True)

        with tab2:

            st.markdown('<div class="login-container">', unsafe_allow_html=True)

            new_user = st.text_input("Username Baru")

            new_pass = st.text_input(
                "Password Baru",
                type="password"
            )

            role = st.selectbox(
                "Pilih Role",
                [
                    "Wakif/Investor",
                    "Nazhir (Admin)"
                ]
            )

            if st.button("Buat Akun"):

                if register_user(new_user, new_pass, role):
                    st.success("Registrasi berhasil.")
                else:
                    st.warning("Username sudah digunakan.")

            st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(
        """
        <div class="footer-tag">
        ZISWAF-LOOP • Green Waqf • Circular Economy • AIoT
        </div>
        """,
        unsafe_allow_html=True
    )

# ============================================================
# PROJECT OVERVIEW
# ============================================================

def green_waqf_catalog():

    st.markdown(
        """
        <div class="glass-card">
        <h2>🌱 Green Waqf Infrastructure (SWR006)</h2>
        <p>
        Pendanaan pembangunan Bio-Digester Komunal berbasis Circular Economy.
        </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    target = st.session_state.project_target
    current = st.session_state.project_funding

    progress = current / target

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric(
            "Target Pendanaan",
            f"Rp {target:,.0f}"
        )

    with c2:
        st.metric(
            "Dana Terkumpul",
            f"Rp {current:,.0f}"
        )

    with c3:
        st.metric(
            "Total Donatur",
            st.session_state.total_donors
        )

    st.markdown("### Progress Pendanaan")

    st.progress(min(progress, 1.0))

    st.markdown(
        f"""
        <div class="glass-card">
        <h3>{progress*100:.2f}% Tercapai</h3>
        </div>
        """,
        unsafe_allow_html=True
    )

    timeline = pd.DataFrame({
        "Bulan":[
            "Jan","Feb","Mar","Apr",
            "Mei","Jun","Jul","Agu"
        ],
        "Pendanaan":[
            150,280,450,620,
            850,1020,1180,1350
        ]
    })

    fig = px.area(
        timeline,
        x="Bulan",
        y="Pendanaan",
        title="Growth Funding Trend (Miliar Rupiah)"
    )

    fig.update_layout(
        template="plotly_dark",
        height=450
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# ============================================================
# PAYMENT GATEWAY
# ============================================================

def smart_payment_gateway():

    st.markdown(
        """
        <div class="glass-card">
        <h2>💳 Smart Payment Gateway</h2>
        <p>
        Wakaf Digital untuk Pendanaan Infrastruktur Circular Economy.
        </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    nominal = st.number_input(
        "Nominal Wakaf (Rp)",
        min_value=10000,
        value=100000,
        step=50000
    )

    if st.button("🚀 Wakaf Sekarang"):

        with st.spinner(
            "Memproses transaksi Green Waqf..."
        ):

            time.sleep(2)

            transaction = {
                "username": st.session_state.username,
                "amount": nominal,
                "timestamp": time.strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            }

            st.session_state.ledger.append(transaction)

            st.session_state.project_funding += nominal
            st.session_state.total_donors += 1

        st.success(
            f"Wakaf Rp {nominal:,.0f} berhasil disalurkan."
        )

    if len(st.session_state.ledger) > 0:

        st.subheader("Ledger Donasi")

        df = pd.DataFrame(
            st.session_state.ledger
        )

        st.dataframe(
            df,
            use_container_width=True
        )

# ============================================================
# IMPACT TRACKER
# ============================================================

def impact_tracker():

    st.markdown(
        """
        <div class="glass-card">
        <h2>🌍 Carbon Credit & Impact Tracker</h2>
        </div>
        """,
        unsafe_allow_html=True
    )

    total_donation = sum(
        x["amount"]
        for x in st.session_state.ledger
    )

    carbon_credit = total_donation * 0.000002
    waste_offset = total_donation * 0.015

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric(
            "Total Wakaf",
            f"Rp {total_donation:,.0f}",
            delta="Aktif"
        )

    with c2:
        st.metric(
            "Carbon Credit Generated",
            f"{carbon_credit:.2f} Ton CO2e",
            delta=f"+{carbon_credit:.2f}"
        )

    with c3:
        st.metric(
            "Organic Waste Offset",
            f"{waste_offset:.0f} Kg",
            delta=f"+{waste_offset:.0f}"
        )

    if total_donation > 0:

        impact_df = pd.DataFrame({
            "Kategori":[
                "Carbon Credit",
                "Waste Offset"
            ],
            "Nilai":[
                carbon_credit,
                waste_offset
            ]
        })

        fig = px.bar(
            impact_df,
            x="Kategori",
            y="Nilai",
            title="Environmental Impact"
        )

        fig.update_layout(
            template="plotly_dark",
            height=450
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

# ============================================================
# WAKIF DASHBOARD
# ============================================================

def wakif_dashboard():

    with st.sidebar:

        st.markdown("## ♻️ ZISWAF-LOOP")

        st.success(
            f"Login sebagai\n\n{st.session_state.username}"
        )

        menu = st.radio(
            "Navigasi",
            [
                "Katalog Green Waqf",
                "Smart Payment Gateway",
                "Carbon Credit & Impact Tracker"
            ]
        )

        st.divider()

        if st.button("Logout"):
            logout()

    st.markdown(
        f"""
        <div class="glass-card">
        <h1>Selamat Datang, {st.session_state.username}</h1>
        <p>
        Dashboard Green Waqf Infrastructure & Circular Economy
        </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if menu == "Katalog Green Waqf":
        green_waqf_catalog()

    elif menu == "Smart Payment Gateway":
        smart_payment_gateway()

    elif menu == "Carbon Credit & Impact Tracker":
        impact_tracker()

# ============================================================
# NAZHIR PLACEHOLDER
# ============================================================

# ============================================================
# COMMAND CENTER NAZHIR (ENTERPRISE EDITION)
# ============================================================

def generate_iot_data():

    dates = pd.date_range(
        end=datetime.now(),
        periods=7,
        freq="D"
    )

    load_cell = np.random.randint(
        450,
        1400,
        size=7
    )

    methane = np.random.randint(
        45,
        90,
        size=7
    )

    df = pd.DataFrame({
        "Tanggal": dates,
        "Load_Cell_Kg": load_cell,
        "Methane_Percent": methane
    })

    return df


def live_iot_telemetry():

    st.markdown(
        """
        <div class="glass-card">
        <h2>📡 Live IoT Telemetry & Anomaly Engine</h2>
        <p>
        Monitoring Real-Time Infrastruktur Bio-Digester
        berbasis Sensor Load Cell & MQ-4 Methane.
        </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    df = generate_iot_data()

    latest_load = int(
        df["Load_Cell_Kg"].iloc[-1]
    )

    latest_methane = int(
        df["Methane_Percent"].iloc[-1]
    )

    anomaly_detected = latest_methane > 75

    c1, c2 = st.columns(2)

    with c1:

        if anomaly_detected:
            st.error(
                f"⚠️ Methane Level: {latest_methane}%"
            )
        else:
            st.success(
                f"✅ Methane Level: {latest_methane}%"
            )

    with c2:

        st.metric(
            "Organic Waste Input",
            f"{latest_load:,} Kg"
        )

    if anomaly_detected:

        st.error(
            "🚨 PERINGATAN KRITIS: TEKANAN GAS METANA MELAMPAUI BATAS AMAN"
        )

        methane_color = "#ff1744"

    else:

        methane_color = "#00e676"

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=df["Tanggal"],
            y=df["Load_Cell_Kg"],
            fill="tozeroy",
            mode="lines",
            name="Load Cell (Kg)",
            line=dict(
                color="#00d9f5",
                width=4
            )
        )
    )

    fig.add_trace(
        go.Scatter(
            x=df["Tanggal"],
            y=df["Methane_Percent"],
            fill="tozeroy",
            mode="lines",
            name="Methane (%)",
            line=dict(
                color=methane_color,
                width=4
            )
        )
    )

    fig.update_layout(
        template="plotly_dark",
        height=550,
        title="IoT Telemetry Analytics",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.dataframe(
        df,
        use_container_width=True
    )


# ============================================================
# GIS SPATIAL DASHBOARD
# ============================================================

def gis_spatial_dashboard():

    st.markdown(
        """
        <div class="glass-card">
        <h2>🗺️ GIS Spatial Dashboard</h2>
        <p>
        Monitoring Persebaran Infrastruktur Bio-Digester
        ZISWAF-LOOP.
        </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    m = folium.Map(
        location=[-6.9147, 107.6098],
        zoom_start=8,
        tiles="CartoDB positron"
    )

    nodes = [

        {
            "name":"Node Pasar Induk Bandung",
            "lat":-6.9147,
            "lon":107.6098,
            "capacity":"68%",
            "status":"AMAN"
        },

        {
            "name":"Node Cimahi Circular Hub",
            "lat":-6.8722,
            "lon":107.5423,
            "capacity":"84%",
            "status":"WASPADA"
        },

        {
            "name":"Node Purwakarta Bio Center",
            "lat":-6.5569,
            "lon":107.4438,
            "capacity":"43%",
            "status":"AMAN"
        }
    ]

    for node in nodes:

        popup_html = f"""
        <div style="
            width:240px;
            padding:12px;
            font-family:Poppins;
        ">

        <h4 style="color:#00C853;">
        ♻️ {node['name']}
        </h4>

        <hr>

        <b>Kapasitas Terisi:</b>
        {node['capacity']}

        <br><br>

        <b>Status Operasional:</b>
        {node['status']}

        <br><br>

        <span style="color:#2196F3;">
        ZISWAF-LOOP Smart Node
        </span>

        </div>
        """

        folium.Marker(
            location=[
                node["lat"],
                node["lon"]
            ],
            popup=folium.Popup(
                popup_html,
                max_width=300
            ),
            tooltip=node["name"],
            icon=folium.Icon(
                color="green",
                icon="recycle",
                prefix="fa"
            )
        ).add_to(m)

    st_folium(
        m,
        use_container_width=True, # Menggunakan lebar penuh layar
        height=650,
        returned_objects=[]
    )

# ============================================================
# AI PREDICTIVE ANALYTICS
# ============================================================

def run_ai_forecast():

    np.random.seed(42)

    days = np.arange(
        1,
        31
    )

    production = (
        500
        + (days * 8)
        + np.random.normal(
            0,
            15,
            size=len(days)
        )
    )

    X = days.reshape(-1, 1)
    y = production

    model = LinearRegression()

    model.fit(X, y)

    y_pred_train = model.predict(X)

    score = r2_score(
        y,
        y_pred_train
    )

    future_days = np.arange(
        31,
        46
    )

    future_pred = model.predict(
        future_days.reshape(-1, 1)
    )

    return (
        days,
        production,
        future_days,
        future_pred,
        score
    )


def ai_predictive_dashboard():

    st.markdown(
        """
        <div class="glass-card">
        <h2>🤖 AI Predictive Analytics Engine</h2>
        <p>
        Forecasting Produksi Biogas Menggunakan
        Machine Learning.
        </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    (
        historical_days,
        historical_prod,
        future_days,
        future_pred,
        score
    ) = run_ai_forecast()

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric(
            "AI Accuracy (R²)",
            f"{score:.2f}"
        )

    with c2:
        st.metric(
            "Forecast Horizon",
            "15 Hari"
        )

    with c3:
        st.metric(
            "Prediksi Akhir",
            f"{future_pred[-1]:.0f} m³"
        )

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=historical_days,
            y=historical_prod,
            mode="lines+markers",
            name="Data Historis Aktual",
            line=dict(
                color="#2196F3",
                width=4
            )
        )
    )

    fig.add_trace(
        go.Scatter(
            x=future_days,
            y=future_pred,
            mode="lines+markers",
            name="AI Forecast",
            line=dict(
                color="#FFD54F",
                width=4,
                dash="dash"
            )
        )
    )

    fig.update_layout(
        template="plotly_dark",
        height=600,
        title="AI Biogas Production Forecast",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )




# ============================================================
# FINANCIAL ENGINE (REVISI DINAMIS)
# ============================================================

def generate_pdf_report(npv_val, sbep_val, risk_rating, status):
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(72, 750, "ZISWAF-LOOP EXECUTIVE SUMMARY")
    
    pdf.setFont("Helvetica", 12)
    pdf.drawString(72, 700, f"Project Status : {status}")
    pdf.drawString(72, 675, f"Net Present Value (NPV) : Rp {npv_val:,.0f}")
    pdf.drawString(72, 650, f"Social Break Even Point : {sbep_val:.1f} Bulan")
    pdf.drawString(72, 625, f"AI Risk Rating : {risk_rating}")
    pdf.drawString(72, 580, "Sistem: Circular Economy Green Waqf Infrastructure")
    
    pdf.save()
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes

def financial_dashboard():
    st.markdown('<div class="glass-card"><h2>💼 Financial & Executive Reporting Engine</h2></div>', unsafe_allow_html=True)
    
    st.subheader("📊 Cost Benefit Analysis Engine")
    c1, c2, c3 = st.columns(3)
    with c1: discount_rate = st.slider("Discount Rate (r) %", 1, 20, 8)
    with c2: annual_opex = st.slider("OPEX Tahunan (Rp)", 50000000, 2000000000, 250000000, step=50000000)
    with c3: annual_benefit = st.slider("Benefit Tahunan (Rp)", 100000000, 5000000000, 900000000, step=100000000)
    
    net_cashflow = annual_benefit - annual_opex
    cashflows = [0] + [net_cashflow]*5 # Asumsi C0 = 0, NPV 5 Tahun
    npv_value = npf.npv(discount_rate / 100, cashflows)
    sbep_month = (annual_opex / annual_benefit) * 12 if annual_benefit > 0 else 0
    
    col1, col2, col3 = st.columns(3)
    with col1: st.metric("Net Present Value", f"Rp {npv_value:,.0f}")
    with col2: st.metric("Social Break Even Point", f"{sbep_month:.1f} Bulan")
    
    feasibility = "FEASIBLE" if npv_value > 0 else "NOT FEASIBLE"
    with col3: st.metric("Project Status", feasibility)
    
    st.divider()
    st.subheader("🛡️ AI Risk Rating Engine")
    rating, safety_level, f_score, o_score, e_score = calculate_risk_rating()
    r1, r2, r3 = st.columns(3)
    with r1: st.metric("Financial Risk", f"{f_score}/100")
    with r2: st.metric("Operational Risk", f"{o_score}/100")
    with r3: st.metric("ESG Risk", f"{e_score}/100")
    st.markdown(f"### ⭐ Risk Rating: {rating}")
    st.progress(safety_level / 100)
    
    st.divider()
    st.subheader("📄 Executive PDF Report")
    
    # BAGIAN YANG DIPERBAIKI (Memasukkan 4 variabel dinamis)
    pdf_data = generate_pdf_report(npv_value, sbep_month, rating, feasibility)
    
    st.download_button("📥 Download Executive Report PDF", data=pdf_data, file_name="ZISWAF_LOOP_REPORT.pdf", mime="application/pdf", use_container_width=True)

# ============================================================
# AI RISK ENGINE
# ============================================================

def calculate_risk_rating():

    financial_score = np.random.randint(82, 98)
    operational_score = np.random.randint(80, 97)
    esg_score = np.random.randint(85, 99)

    final_score = (
        financial_score * 0.40
        + operational_score * 0.30
        + esg_score * 0.30
    )

    if final_score >= 95:
        rating = "AAA"
    elif final_score >= 90:
        rating = "AA+"
    elif final_score >= 85:
        rating = "AA"
    elif final_score >= 80:
        rating = "A"
    else:
        rating = "BBB"

    safety_level = min(
        int(final_score),
        100
    )

    return (
        rating,
        safety_level,
        financial_score,
        operational_score,
        esg_score
    )


# ============================================================
# FINANCIAL & RISK DASHBOARD
# ============================================================




# ============================================================
# UPDATE DASHBOARD NAZHIR
# ============================================================

def nazhir_dashboard():

    with st.sidebar:

        st.markdown(
            "## 🎛️ Command Center"
        )

        st.success(
            f"Admin: {st.session_state.username}"
        )

        st.divider()

        if st.button("Logout"):
            logout()

    st.markdown(
        """
        <div class="glass-card">
        <h1>🚀 ZISWAF-LOOP NATIONAL COMMAND CENTER</h1>
        <p>
        Integrated Circular Economy,
        Green Waqf, AIoT & Financial Intelligence Platform
        </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "📡 IoT Telemetry",
            "🗺️ GIS Spatial",
            "🤖 AI Predictive",
            "💼 Financial & Risk"
        ]
    )

    with tab1:
        live_iot_telemetry()

    with tab2:
        gis_spatial_dashboard()

    with tab3:
        ai_predictive_dashboard()

    with tab4:
        financial_dashboard()

def main():

    init_session_state()

    if not st.session_state.logged_in:
        authentication_page()

    else:

        if st.session_state.role == "Nazhir (Admin)":
            nazhir_dashboard()

        else:
            wakif_dashboard()


if __name__ == "__main__":
    main()