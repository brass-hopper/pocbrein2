import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random

# ============================================
# PAGINA CONFIGURATIE
# ============================================
st.set_page_config(
    page_title="Baanbrekers Survey Dashboard",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# CUSTOM STYLING
# ============================================
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
    
    /* Global font */
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    /* Header styling */
    .main-header {
        background: linear-gradient(135deg, #1e3a5f 0%, #2d5a87 100%);
        padding: 2rem;
        border-radius: 16px;
        margin-bottom: 2rem;
        color: white;
    }
    
    .main-header h1 {
        margin: 0;
        font-size: 2.2rem;
        font-weight: 700;
    }
    
    .main-header p {
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
        font-size: 1.1rem;
    }
    
    /* Metric cards */
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        border-left: 4px solid #2d5a87;
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1e3a5f;
        line-height: 1;
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: #666;
        margin-top: 0.5rem;
    }
    
    .metric-delta {
        font-size: 0.85rem;
        margin-top: 0.3rem;
    }
    
    .delta-positive { color: #10b981; }
    .delta-negative { color: #ef4444; }
    
    /* Section headers */
    .section-header {
        font-size: 1.3rem;
        font-weight: 600;
        color: #1e3a5f;
        margin: 2rem 0 1rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #e5e7eb;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #f8fafc 0%, #f1f5f9 100%);
    }
    
    [data-testid="stSidebar"] .block-container {
        padding-top: 2rem;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Table styling */
    .dataframe {
        font-size: 0.9rem;
    }
    
    /* Plotly chart containers */
    .stPlotlyChart {
        background: white;
        border-radius: 12px;
        padding: 1rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    }
</style>
""", unsafe_allow_html=True)

# ============================================
# DUMMY DATA GENEREREN
# ============================================
@st.cache_data
def generate_dummy_data():
    """Genereer realistische dummy survey data"""
    
    # Configuratie
    provincies = ["Noord-Brabant", "Groningen", "Utrecht", "Gelderland", "Zuid-Holland"]
    n_responses = 156
    
    # 25 vraag-labels (voorbeelden)
    vragen = [
        "Werksfeer",
        "Samenwerking met collega's",
        "Communicatie binnen team",
        "Ondersteuning leidinggevende",
        "Doorgroeimogelijkheden",
        "Werk-privé balans",
        "Waardering voor werk",
        "Duidelijkheid taken",
        "Beschikbare middelen",
        "Fysieke werkomgeving",
        "Flexibiliteit werktijden",
        "Opleidingsmogelijkheden",
        "Salaris en arbeidsvoorwaarden",
        "Veiligheid op werk",
        "Innovatie en vernieuwing",
        "Betrokkenheid bij beslissingen",
        "Informatievoorziening",
        "Werkdruk",
        "Autonomie in werk",
        "Collegialiteit",
        "Kwaliteit van dienstverlening",
        "Trots op organisatie",
        "Toekomstperspectief",
        "Diversiteit en inclusie",
        "Duurzaamheid"
    ]
    
    # Genereer responses
    responses = []
    for i in range(n_responses):
        # Random provincie met gewogen verdeling
        weights = [0.35, 0.15, 0.20, 0.18, 0.12]
        provincie = random.choices(provincies, weights=weights)[0]
        
        # Random datum in afgelopen 3 maanden
        days_ago = random.randint(0, 90)
        submitted = datetime.now() - timedelta(days=days_ago)
        
        responses.append({
            "response_id": i + 1,
            "submission_id": 73522000 + i,
            "submitted_on": submitted,
            "province": provincie,
            "device_type": random.choice(["Computer", "Mobile", "Tablet"]),
            "completion_status": random.choices(["Completed", "Partial"], weights=[0.92, 0.08])[0]
        })
    
    df_responses = pd.DataFrame(responses)
    
    # Genereer antwoorden per response
    answers = []
    for resp in responses:
        # Bepaal basis-sentiment voor deze respondent (sommige positiever dan anderen)
        base_sentiment = random.gauss(3.5, 0.8)
        
        # Provincie-effect (sommige provincies scoren hoger)
        province_effect = {
            "Noord-Brabant": 0.3,
            "Groningen": -0.1,
            "Utrecht": 0.2,
            "Gelderland": 0.1,
            "Zuid-Holland": 0.0
        }
        
        for q_num, vraag in enumerate(vragen, 1):
            # Score met wat variatie
            score = base_sentiment + province_effect[resp["province"]] + random.gauss(0, 0.7)
            score = max(1, min(5, round(score)))
            
            # Belang is vaak hoog (mensen vinden dingen belangrijk)
            importance = random.gauss(3.8, 0.9)
            importance = max(1, min(5, round(importance)))
            
            answers.append({
                "response_id": resp["response_id"],
                "question_number": q_num,
                "question_label": vraag,
                "score": score,
                "importance": importance
            })
    
    df_answers = pd.DataFrame(answers)
    
    return df_responses, df_answers, vragen, provincies


# Data laden
df_responses, df_answers, vragen, provincies = generate_dummy_data()

# ============================================
# SIDEBAR - FILTERS
# ============================================
with st.sidebar:
    st.image("https://via.placeholder.com/200x60/1e3a5f/ffffff?text=Baanbrekers", width=200)
    st.markdown("---")
    
    st.markdown("### 🎯 Filters")
    
    # Provincie filter
    selected_provinces = st.multiselect(
        "Selecteer provincie(s)",
        options=provincies,
        default=provincies,
        help="Filter op één of meerdere provincies"
    )
    
    # Periode filter
    st.markdown("#### 📅 Periode")
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input(
            "Van",
            value=datetime.now() - timedelta(days=90),
            max_value=datetime.now()
        )
    with col2:
        end_date = st.date_input(
            "Tot",
            value=datetime.now(),
            max_value=datetime.now()
        )
    
    # Vergelijking toggle
    st.markdown("---")
    st.markdown("### 📊 Vergelijking")
    enable_comparison = st.checkbox("Vergelijk twee groepen", value=False)
    
    if enable_comparison:
        compare_province = st.selectbox(
            "Vergelijk met",
            options=[p for p in provincies if p not in selected_provinces[:1]],
            index=0
        )
    
    st.markdown("---")
    st.markdown("### ℹ️ Info")
    st.info(f"""
    **Data periode:** 
    {start_date.strftime('%d %b')} - {end_date.strftime('%d %b %Y')}
    
    **Laatste update:** 
    {datetime.now().strftime('%d %b %Y, %H:%M')}
    """)

# ============================================
# DATA FILTERING
# ============================================
# Filter responses op selectie
mask = (
    (df_responses["province"].isin(selected_provinces)) &
    (df_responses["submitted_on"].dt.date >= start_date) &
    (df_responses["submitted_on"].dt.date <= end_date) &
    (df_responses["completion_status"] == "Completed")
)
filtered_responses = df_responses[mask]
filtered_response_ids = filtered_responses["response_id"].tolist()
filtered_answers = df_answers[df_answers["response_id"].isin(filtered_response_ids)]

# ============================================
# MAIN CONTENT
# ============================================

# Header
st.markdown("""
<div class="main-header">
    <h1>🚀 Baanbrekers Survey Dashboard</h1>
    <p>Inzicht in medewerkerstevredenheid en prioriteiten</p>
</div>
""", unsafe_allow_html=True)

# ============================================
# KPI METRICS
# ============================================
col1, col2, col3, col4 = st.columns(4)

with col1:
    total_responses = len(filtered_responses)
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-value">{total_responses}</div>
        <div class="metric-label">Totaal responses</div>
        <div class="metric-delta delta-positive">+12 deze week</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    avg_score = filtered_answers["score"].mean()
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-value">{avg_score:.1f}</div>
        <div class="metric-label">Gemiddelde score</div>
        <div class="metric-delta delta-positive">+0.2 vs vorige maand</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    avg_importance = filtered_answers["importance"].mean()
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-value">{avg_importance:.1f}</div>
        <div class="metric-label">Gem. belang</div>
        <div class="metric-delta">stabiel</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    completion_rate = len(filtered_responses) / len(df_responses[
        (df_responses["submitted_on"].dt.date >= start_date) &
        (df_responses["submitted_on"].dt.date <= end_date)
    ]) * 100
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-value">{completion_rate:.0f}%</div>
        <div class="metric-label">Voltooiingsgraad</div>
        <div class="metric-delta delta-positive">+3% vs vorige maand</div>
    </div>
    """, unsafe_allow_html=True)

# ============================================
# GRAFIEKEN RIJ 1
# ============================================
st.markdown('<div class="section-header">📈 Score vs Belang Matrix</div>', unsafe_allow_html=True)

# Bereken gemiddelden per vraag
question_stats = filtered_answers.groupby("question_label").agg({
    "score": "mean",
    "importance": "mean"
}).reset_index()

# Maak quadrant chart
fig_matrix = px.scatter(
    question_stats,
    x="score",
    y="importance",
    text="question_label",
    title="",
    labels={"score": "Gemiddelde Score", "importance": "Gemiddeld Belang"},
)

# Styling
fig_matrix.update_traces(
    textposition="top center",
    marker=dict(size=15, color="#2d5a87"),
    textfont=dict(size=10)
)

# Voeg quadrant lijnen toe
fig_matrix.add_hline(y=3.5, line_dash="dash", line_color="#94a3b8", opacity=0.5)
fig_matrix.add_vline(x=3.5, line_dash="dash", line_color="#94a3b8", opacity=0.5)

# Quadrant labels
fig_matrix.add_annotation(x=2.2, y=4.7, text="🔴 Aandachtspunt", showarrow=False, font=dict(color="#ef4444", size=12))
fig_matrix.add_annotation(x=4.5, y=4.7, text="🟢 Sterke punten", showarrow=False, font=dict(color="#10b981", size=12))
fig_matrix.add_annotation(x=2.2, y=1.5, text="⚪ Lage prioriteit", showarrow=False, font=dict(color="#94a3b8", size=12))
fig_matrix.add_annotation(x=4.5, y=1.5, text="🟡 Onderhouden", showarrow=False, font=dict(color="#f59e0b", size=12))

fig_matrix.update_layout(
    height=500,
    xaxis=dict(range=[1, 5.5], dtick=1),
    yaxis=dict(range=[1, 5.5], dtick=1),
    plot_bgcolor="white",
    font=dict(family="Plus Jakarta Sans")
)

st.plotly_chart(fig_matrix, use_container_width=True)

# ============================================
# GRAFIEKEN RIJ 2
# ============================================
col1, col2 = st.columns(2)

with col1:
    st.markdown('<div class="section-header">📊 Scores per vraag</div>', unsafe_allow_html=True)
    
    # Sorteer op score
    question_stats_sorted = question_stats.sort_values("score", ascending=True)
    
    # Kleuren op basis van score
    colors = ["#ef4444" if s < 3 else "#f59e0b" if s < 3.5 else "#10b981" for s in question_stats_sorted["score"]]
    
    fig_bars = go.Figure(go.Bar(
        x=question_stats_sorted["score"],
        y=question_stats_sorted["question_label"],
        orientation='h',
        marker_color=colors,
        text=question_stats_sorted["score"].round(1),
        textposition="outside"
    ))
    
    fig_bars.update_layout(
        height=600,
        xaxis=dict(range=[0, 5.5], title="Score"),
        yaxis=dict(title=""),
        plot_bgcolor="white",
        font=dict(family="Plus Jakarta Sans"),
        margin=dict(l=200)
    )
    
    st.plotly_chart(fig_bars, use_container_width=True)

with col2:
    st.markdown('<div class="section-header">🗓️ Responses over tijd</div>', unsafe_allow_html=True)
    
    # Groepeer per week
    responses_over_time = filtered_responses.copy()
    responses_over_time["week"] = responses_over_time["submitted_on"].dt.to_period("W").astype(str)
    weekly_counts = responses_over_time.groupby("week").size().reset_index(name="count")
    
    fig_time = px.area(
        weekly_counts,
        x="week",
        y="count",
        title="",
        labels={"week": "Week", "count": "Aantal responses"}
    )
    
    fig_time.update_traces(
        fill='tozeroy',
        line_color="#2d5a87",
        fillcolor="rgba(45, 90, 135, 0.2)"
    )
    
    fig_time.update_layout(
        height=600,
        plot_bgcolor="white",
        font=dict(family="Plus Jakarta Sans"),
        xaxis=dict(tickangle=45)
    )
    
    st.plotly_chart(fig_time, use_container_width=True)

# ============================================
# PROVINCIE VERGELIJKING
# ============================================
st.markdown('<div class="section-header">🗺️ Vergelijking per provincie</div>', unsafe_allow_html=True)

# Bereken gemiddelden per provincie
province_stats = df_answers.merge(
    df_responses[["response_id", "province"]], 
    on="response_id"
)
province_avg = province_stats.groupby(["province", "question_label"]).agg({
    "score": "mean",
    "importance": "mean"
}).reset_index()

# Pivot voor heatmap
pivot_scores = province_avg.pivot(index="question_label", columns="province", values="score")

fig_heatmap = px.imshow(
    pivot_scores,
    labels=dict(x="Provincie", y="Vraag", color="Score"),
    aspect="auto",
    color_continuous_scale="RdYlGn",
    zmin=1,
    zmax=5
)

fig_heatmap.update_layout(
    height=700,
    font=dict(family="Plus Jakarta Sans"),
)

st.plotly_chart(fig_heatmap, use_container_width=True)

# ============================================
# DETAIL TABEL
# ============================================
st.markdown('<div class="section-header">📋 Detail overzicht</div>', unsafe_allow_html=True)

# Tabs voor verschillende weergaven
tab1, tab2 = st.tabs(["Per vraag", "Per response"])

with tab1:
    detail_df = question_stats.copy()
    detail_df.columns = ["Vraag", "Gem. Score", "Gem. Belang"]
    detail_df["Gap"] = detail_df["Gem. Belang"] - detail_df["Gem. Score"]
    detail_df = detail_df.sort_values("Gap", ascending=False)
    detail_df["Gem. Score"] = detail_df["Gem. Score"].round(2)
    detail_df["Gem. Belang"] = detail_df["Gem. Belang"].round(2)
    detail_df["Gap"] = detail_df["Gap"].round(2)
    
    st.dataframe(
        detail_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Gap": st.column_config.NumberColumn(
                "Gap (Belang - Score)",
                help="Verschil tussen belang en score. Hoge waarde = aandachtspunt",
                format="%.2f"
            )
        }
    )

with tab2:
    response_detail = filtered_responses[["submission_id", "submitted_on", "province", "device_type"]].copy()
    response_detail.columns = ["Submission ID", "Ingevuld op", "Provincie", "Device"]
    response_detail = response_detail.sort_values("Ingevuld op", ascending=False)
    
    st.dataframe(
        response_detail,
        use_container_width=True,
        hide_index=True
    )

# ============================================
# FOOTER
# ============================================
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #94a3b8; font-size: 0.85rem;">
    Baanbrekers Survey Dashboard v1.0 | Prototype met dummy data<br>
    Gebouwd met Streamlit & Plotly
</div>
""", unsafe_allow_html=True)
