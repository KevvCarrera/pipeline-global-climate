import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from datetime import datetime

st.set_page_config(
    page_title="Inteligencia Climática Global y Energética",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

CUSTOM_CSS = """
<style>
    .metric-card {
        background: linear-gradient(135deg, #1e3a5f 0%, #2d5a87 100%);
        border-radius: 16px;
        padding: 24px;
        margin: 12px 0;
        box-shadow: 0 8px 32px rgba(0,0,0,0.3);
        border: 1px solid rgba(255,255,255,0.1);
    }
    .metric-label {
        color: #a0b4c8;
        font-size: 13px;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        margin-bottom: 8px;
    }
    .metric-value {
        color: #ffffff;
        font-size: 32px;
        font-weight: 700;
        line-height: 1.2;
    }
    .metric-delta {
        font-size: 12px;
        margin-top: 8px;
        padding: 4px 10px;
        border-radius: 15px;
        display: inline-block;
    }
    .positive { background: rgba(0,204,150,0.15); color: #00cc96; }
    .negative { background: rgba(255,107,107,0.15); color: #ff6b6b; }
    .section-header {
        font-size: 20px;
        font-weight: 600;
        color: #ffffff;
        margin: 30px 0 20px 0;
        padding-bottom: 12px;
        border-bottom: 2px solid #2d5a87;
    }
    .filter-card {
        background: rgba(30,58,95,0.3);
        border-radius: 12px;
        padding: 15px;
        margin: 10px 0;
        border: 1px solid rgba(255,255,255,0.1);
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def get_db_engine():
    load_dotenv()
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "3306")
    database = os.getenv("DB_NAME", "climate_dwh")
    return create_engine(f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}")


@st.cache_data(ttl=300)
def get_data(query):
    try:
        engine = get_db_engine()
        df = pd.read_sql(query, engine)
        return df
    except Exception as e:
        st.error(f"Error de base de datos: {str(e)}")
        return pd.DataFrame()


st.sidebar.markdown("## 🌍 Panel Climático")
st.sidebar.markdown("---")

available_years = get_data("""
    SELECT DISTINCT record_year as Year 
    FROM dim_date 
    WHERE record_year <= 2025 
    ORDER BY record_year
""")['Year'].tolist()

if not available_years:
    st.error("⚠️ No hay datos disponibles. Ejecuta primero el pipeline ETL.")
    st.stop()

min_year = int(min(available_years))
max_year = int(max(available_years))

st.sidebar.markdown("### 📅 Filtros de Tiempo")

year_range = st.sidebar.slider(
    "Rango de Años",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year),
    step=1
)

selected_mode = st.sidebar.radio(
    "Modo de Visualización",
    ["📊 Vista General (Todos los países)", "🔍 Analizar países específicos"],
    index=0
)

countries_list = get_data("""
    SELECT DISTINCT c.country_name
    FROM dim_country c
    ORDER BY c.country_name
""")['country_name'].tolist()

selected_countries = []
if selected_mode == "🔍 Analizar países específicos":
    selected_countries = st.sidebar.multiselect(
        "Seleccionar Países",
        options=countries_list,
        default=["China", "United States", "Germany"]
    )

st.sidebar.markdown("---")
st.sidebar.markdown(f"*Actualizado: {datetime.now().strftime('%Y-%m-%d %H:%M')}*")

st.title("🌍 Panel de Inteligencia Climática y Energética Global")
st.markdown(f"#### Análisis de tendencias: {year_range[0]} - {year_range[1]}")

df_global = get_data(f"""
    SELECT d.record_year as Year,
           SUM(e.co2_emissions_mt) as Total_CO2,
           AVG(e.co2_per_capita_t) as Avg_CO2_Per_Capita,
           COUNT(DISTINCT e.country_sk) as Countries
    FROM fact_co2_emissions e
    JOIN dim_date d ON e.date_sk = d.date_sk
    WHERE d.record_year BETWEEN {year_range[0]} AND {year_range[1]}
    GROUP BY d.record_year
    ORDER BY d.record_year
""")

df_top_emitters = get_data(f"""
    SELECT c.country_name as Country, 
           d.record_year as Year,
           SUM(e.co2_emissions_mt) as CO2_Emissions
    FROM fact_co2_emissions e
    JOIN dim_country c ON e.country_sk = c.country_sk
    JOIN dim_date d ON e.date_sk = d.date_sk
    WHERE d.record_year BETWEEN {year_range[0]} AND {year_range[1]}
    GROUP BY c.country_name, d.record_year
    ORDER BY c.country_name, d.record_year
""")

if selected_countries and not df_top_emitters.empty:
    df_top_emitters = df_top_emitters[df_top_emitters['Country'].isin(selected_countries)]

df_energy = get_data(f"""
    SELECT c.country_name as Country, 
           d.record_year as Year,
           AVG(em.renewables_total_pct) as Renewables_Pct,
           AVG(em.fossil_total_pct) as Fossil_Pct,
           AVG(em.nuclear_pct) as Nuclear_Pct,
           AVG(em.solar_pct) as Solar_Pct,
           AVG(em.wind_pct) as Wind_Pct
    FROM fact_energy_mix em
    JOIN dim_country c ON em.country_sk = c.country_sk
    JOIN dim_date d ON em.date_sk = d.date_sk
    WHERE d.record_year BETWEEN {year_range[0]} AND {year_range[1]}
    GROUP BY c.country_name, d.record_year
    ORDER BY c.country_name, d.record_year
""")

if selected_countries and not df_energy.empty:
    df_energy = df_energy[df_energy['Country'].isin(selected_countries)]

df_temperature = get_data(f"""
    SELECT r.region_name as Region, 
           d.record_year as Year,
           t.temp_anomaly_c as Temp_Anomaly,
           t.co2_ppm as CO2_PPM
    FROM fact_temperature_anomaly t
    JOIN dim_region r ON t.region_sk = r.region_sk
    JOIN dim_date d ON t.date_sk = d.date_sk
    WHERE d.record_year BETWEEN {year_range[0]} AND {year_range[1]}
    ORDER BY d.record_year DESC
""")

df_carbon = get_data(f"""
    SELECT m.market_name as Market,
           d.record_year as Year,
           cp.price as Price,
           m.currency as Currency
    FROM fact_carbon_prices cp
    JOIN dim_carbon_market m ON cp.market_sk = m.market_sk
    JOIN dim_date d ON cp.date_sk = d.date_sk
    WHERE d.record_year BETWEEN {year_range[0]} AND {year_range[1]}
    ORDER BY d.record_year DESC
""")

df_events = get_data(f"""
    SELECT e.description as Description,
           e.region as Region,
           d.record_year as Year,
           e.severity_score as Severity,
           e.economic_impact_billions as Impact
    FROM fact_climate_events e
    JOIN dim_date d ON e.date_sk = d.date_sk
    WHERE d.record_year BETWEEN {year_range[0]} AND {year_range[1]}
    GROUP BY e.description, e.region, d.record_year, e.severity_score, e.economic_impact_billions
    ORDER BY e.severity_score DESC
    LIMIT 30
""")

if df_global.empty:
    st.error("⚠️ No hay datos disponibles. Ejecuta primero el pipeline ETL.")
    st.stop()

latest_year = int(df_global['Year'].max())
latest_co2 = df_global[df_global['Year'] == latest_year]['Total_CO2'].values[0]
first_year = int(df_global['Year'].min())
first_co2 = df_global[df_global['Year'] == first_year]['Total_CO2'].values[0]
period_change = ((latest_co2 - first_co2) / first_co2 * 100) if first_co2 > 0 else 0

st.markdown("## 📊 Indicadores Clave de Desempeño")

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">CO2 Global ({latest_year})</div>
        <div class="metric-value">{latest_co2:,.2f} Mt</div>
        <div class="metric-delta {'positive' if period_change < 0 else 'negative'}">
            {'↓' if period_change < 0 else '↑'} {abs(period_change):.1f}% en el período
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    years_count = len(df_global)
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Años Analizados</div>
        <div class="metric-value">{years_count}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    avg_co2_pc = df_global[df_global['Year'] == latest_year]['Avg_CO2_Per_Capita'].values[0]
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Promedio CO2 per Cápita</div>
        <div class="metric-value">{avg_co2_pc:.2f} t</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    if not df_carbon.empty:
        eu_price = df_carbon[df_carbon['Market'] == 'EU_ETS']['Price'].mean()
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Precio EU ETS (Prom)</div>
            <div class="metric-value">€{eu_price:.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Precio EU ETS</div>
            <div class="metric-value">N/D</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("---")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Emisiones Globales",
    "🏭 Principales Emisores",
    "⚡ Transición Energética",
    "🌡️ Temperatura",
    "📋 Eventos y Carbono"
])

with tab1:
    st.markdown('<p class="section-header">Evolución de Emisiones de CO2 Global</p>', unsafe_allow_html=True)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df_global['Year'],
        y=df_global['Total_CO2'],
        mode='lines+markers',
        name='CO2 Total',
        line=dict(color='#ef553b', width=3),
        fill='tozeroy',
        fillcolor='rgba(239, 85, 59, 0.2)'
    ))
    fig.update_layout(
        template='plotly_dark',
        height=450,
        xaxis_title='Año',
        yaxis_title='Emisiones de CO2 (Mt)',
        hovermode='x unified'
    )
    st.plotly_chart(fig, use_container_width=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### 📊 Estadísticas del Período")
        stats = df_global.copy()
        stats['Cambio_CO2_%'] = stats['Total_CO2'].pct_change() * 100
        stats['CO2_Acumulado'] = stats['Total_CO2'].cumsum()
        display_cols = ['Year', 'Total_CO2', 'Avg_CO2_Per_Capita', 'Cambio_CO2_%'] if 'Cambio_CO2_%' in stats.columns else ['Year', 'Total_CO2', 'Avg_CO2_Per_Capita']
        st.dataframe(stats[display_cols].round(2), hide_index=True, use_container_width=True)
    with col2:
        st.markdown("### 📈 Tendencia de CO2 per Cápita")
        fig_pc = px.line(
            df_global,
            x='Year',
            y='Avg_CO2_Per_Capita',
            title='Evolución del CO2 per Cápita',
            color_discrete_sequence=['#00cc96']
        )
        fig_pc.update_layout(template="plotly_dark", height=300)
        st.plotly_chart(fig_pc, use_container_width=True)
    
    if not df_global.empty and len(df_global) > 1:
        st.markdown("### 📉 Variación Porcentual Anual")
        df_global_change = df_global.copy()
        df_global_change['Cambio'] = df_global_change['Total_CO2'].pct_change() * 100
        fig_change = px.bar(
            df_global_change[df_global_change['Cambio'].notna()],
            x='Year',
            y='Cambio',
            color='Cambio',
            color_continuous_scale=['#00cc96' if x < 0 else '#ff6b6b' for x in df_global_change['Cambio'].fillna(0)],
            title='Cambio Porcentual Anual'
        )
        fig_change.update_layout(template="plotly_dark", height=300)
        fig_change.add_hline(y=0, line_dash="dash", line_color="white")
        st.plotly_chart(fig_change, use_container_width=True)

with tab2:
    if selected_countries and not df_top_emitters.empty:
        st.markdown(f'<p class="section-header">Evolución de Emisiones por País ({year_range[0]} - {year_range[1]})</p>', unsafe_allow_html=True)
        
        fig_evolution = px.line(
            df_top_emitters,
            x='Year',
            y='CO2_Emissions',
            color='Country',
            title='Evolución de Emisiones de CO2 por País',
            markers=True
        )
        fig_evolution.update_layout(template="plotly_dark", height=400)
        st.plotly_chart(fig_evolution, use_container_width=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### 📊 Comparativa de Emisiones")
            pivot_emissions = df_top_emitters.pivot(index='Year', columns='Country', values='CO2_Emissions').fillna(0)
            st.dataframe(pivot_emissions.round(2), use_container_width=True)
        with col2:
            total_by_country = df_top_emitters.groupby('Country')['CO2_Emissions'].sum().sort_values(ascending=False).reset_index()
            total_by_country.columns = ['Country', 'CO2_Emissions']
            fig_bar = px.bar(
                total_by_country,
                x='CO2_Emissions',
                y='Country',
                orientation='h',
                title='Total Emisiones por País (Período completo)',
                color='CO2_Emissions',
                color_continuous_scale='Reds'
            )
            fig_bar.update_layout(template="plotly_dark", height=300)
            st.plotly_chart(fig_bar, use_container_width=True)
    elif not selected_countries:
        st.markdown(f'<p class="section-header">Los 15 Principales Emisores de CO2 - {year_range[0]} a {year_range[1]}</p>', unsafe_allow_html=True)
        
        top_emitters_year = df_top_emitters.groupby('Country')['CO2_Emissions'].sum().reset_index()
        top_emitters_year = top_emitters_year.sort_values('CO2_Emissions', ascending=False).head(15)
        
        if not top_emitters_year.empty:
            fig = px.bar(
                top_emitters_year,
                x='CO2_Emissions',
                y='Country',
                orientation='h',
                title=f'Top 15 Países por Emisiones de CO2 (Total del período)',
                color='CO2_Emissions',
                color_continuous_scale='Reds'
            )
            fig.update_layout(template="plotly_dark", height=500)
            st.plotly_chart(fig, use_container_width=True)
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("### 🏆 Resumen Top 10")
                top10 = top_emitters_year.head(10).copy()
                top10['Participación_%'] = (top10['CO2_Emissions'] / top10['CO2_Emissions'].sum() * 100).round(1)
                top10['Acumulado_%'] = top10['Participación_%'].cumsum().round(1)
                top10.index = range(1, len(top10) + 1)
                top10.index.name = 'Posición'
                st.dataframe(top10[['Country', 'CO2_Emissions', 'Participación_%', 'Acumulado_%']].round(2), use_container_width=True)
            with col2:
                total_top10 = top10['CO2_Emissions'].sum()
                total_global = top_emitters_year['CO2_Emissions'].sum()
                st.metric("Participación del Top 10 en CO2 Global", f"{(total_top10/total_global*100):.1f}%")
                
                st.markdown("### 📊 Distribución de Emisiones")
                fig_pie = px.pie(
                    top10,
                    values='CO2_Emissions',
                    names='Country',
                    title='Participación de los 10 Principales Emisores'
                )
                fig_pie.update_layout(template="plotly_dark", height=300)
                st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.warning("No hay datos deemisores disponibles.")

with tab3:
    if selected_countries and not df_energy.empty and 'Country' in df_energy.columns:
        st.markdown(f'<p class="section-header">Evolución del Mix Energético ({year_range[0]} - {year_range[1]})</p>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### 🔋 Tendencia de Energías Renovables")
            renewables_trend = df_energy.groupby(['Year', 'Country'])['Renewables_Pct'].mean().reset_index()
            fig_ren = px.line(
                renewables_trend,
                x='Year',
                y='Renewables_Pct',
                color='Country',
                title='Evolución de Renovables por País',
                markers=True
            )
            fig_ren.update_layout(template="plotly_dark", height=350)
            st.plotly_chart(fig_ren, use_container_width=True)
        
        with col2:
            st.markdown("### ⛽ Tendencia de Combustibles Fósiles")
            fossiles_trend = df_energy.groupby(['Year', 'Country'])['Fossil_Pct'].mean().reset_index()
            fig_fos = px.line(
                fossiles_trend,
                x='Year',
                y='Fossil_Pct',
                color='Country',
                title='Evolución de Fósiles por País',
                markers=True
            )
            fig_fos.update_layout(template="plotly_dark", height=350)
            st.plotly_chart(fig_fos, use_container_width=True)
        
        st.markdown("### ⚡ Progreso Solar y Eólico")
        col1, col2 = st.columns(2)
        with col1:
            fig_solar = px.line(
                df_energy,
                x='Year',
                y='Solar_Pct',
                color='Country',
                title='Evolución Solar por País',
                markers=True
            )
            fig_solar.update_layout(template="plotly_dark", height=350)
            st.plotly_chart(fig_solar, use_container_width=True)
        with col2:
            fig_wind = px.line(
                df_energy,
                x='Year',
                y='Wind_Pct',
                color='Country',
                title='Evolución Eólica por País',
                markers=True
            )
            fig_wind.update_layout(template="plotly_dark", height=350)
            st.plotly_chart(fig_wind, use_container_width=True)
    else:
        st.markdown('<p class="section-header">Análisis de la Mix Energético</p>', unsafe_allow_html=True)
        
        if not df_energy.empty:
            energy_by_year = df_energy.groupby('Year').agg({
                'Renewables_Pct': 'mean',
                'Fossil_Pct': 'mean',
                'Nuclear_Pct': 'mean',
                'Solar_Pct': 'mean',
                'Wind_Pct': 'mean'
            }).reset_index()
            
            st.markdown("### 📊 Evolución del Mix Energético Global")
            fig_mix = go.Figure()
            fig_mix.add_trace(go.Scatter(x=energy_by_year['Year'], y=energy_by_year['Renewables_Pct'], name='Renovables', line=dict(color='#00cc96')))
            fig_mix.add_trace(go.Scatter(x=energy_by_year['Year'], y=energy_by_year['Fossil_Pct'], name='Fósiles', line=dict(color='#ef553b')))
            fig_mix.add_trace(go.Scatter(x=energy_by_year['Year'], y=energy_by_year['Nuclear_Pct'], name='Nuclear', line=dict(color='#ffca3a')))
            fig_mix.update_layout(template='plotly_dark', height=400, title='Mix Energético Global en el Tiempo')
            st.plotly_chart(fig_mix, use_container_width=True)
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("### 🔋 Líderes en Energía Renovable")
                renewables = df_energy.groupby('Country')['Renewables_Pct'].mean().sort_values(ascending=False).head(10).reset_index()
                renewables.columns = ['Country', 'Renewables_Pct']
                fig_ren = px.bar(
                    renewables,
                    x='Renewables_Pct',
                    y='Country',
                    orientation='h',
                    title='Top 10 por Participación de Renovables (Promedio)',
                    color='Renewables_Pct',
                    color_continuous_scale='Greens'
                )
                fig_ren.update_layout(template="plotly_dark", height=400)
                st.plotly_chart(fig_ren, use_container_width=True)
            with col2:
                st.markdown("### ⛽ Dependencia de Combustibles Fósiles")
                fossiles = df_energy.groupby('Country')['Fossil_Pct'].mean().sort_values(ascending=False).head(10).reset_index()
                fossiles.columns = ['Country', 'Fossil_Pct']
                fig_fos = px.bar(
                    fossiles,
                    x='Fossil_Pct',
                    y='Country',
                    orientation='h',
                    title='Top 10 por Participación de Fósiles (Promedio)',
                    color='Fossil_Pct',
                    color_continuous_scale='Reds'
                )
                fig_fos.update_layout(template="plotly_dark", height=400)
                st.plotly_chart(fig_fos, use_container_width=True)
        else:
            st.warning("No hay datos del mix energético disponibles.")

with tab4:
    st.markdown('<p class="section-header">Evolución de Anomalías de Temperatura</p>', unsafe_allow_html=True)
    
    if not df_temperature.empty:
        fig = go.Figure()
        for region in df_temperature['Region'].unique():
            region_data = df_temperature[df_temperature['Region'] == region].sort_values('Year')
            fig.add_trace(go.Scatter(
                x=region_data['Year'],
                y=region_data['Temp_Anomaly'],
                mode='lines+markers',
                name=region
            ))
        
        fig.update_layout(
            template='plotly_dark',
            height=450,
            title='Anomalía de Temperatura por Región (Evolución)',
            xaxis_title='Año',
            yaxis_title='Anomalía de Temperatura (°C)'
        )
        st.plotly_chart(fig, use_container_width=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### 🌡️ Resumen de Temperatura por Período")
            temp_summary = df_temperature.groupby('Region').agg({
                'Temp_Anomaly': ['mean', 'max', 'min'],
                'CO2_PPM': 'mean'
            }).round(2)
            temp_summary.columns = ['Promedio', 'Máximo', 'Mínimo', 'Prom_CO2_PPM']
            temp_summary = temp_summary.sort_values('Máximo', ascending=False)
            st.dataframe(temp_summary, use_container_width=True)
        with col2:
            st.markdown("### 📊 Concentración de CO2")
            if 'CO2_PPM' in df_temperature.columns:
                latest_ppm = df_temperature[df_temperature['Region'] == 'Global']['CO2_PPM'].iloc[0] if 'Global' in df_temperature['Region'].values else df_temperature['CO2_PPM'].iloc[0]
                first_ppm = df_temperature[df_temperature['Region'] == 'Global']['CO2_PPM'].iloc[-1] if 'Global' in df_temperature['Region'].values else df_temperature['CO2_PPM'].iloc[-1]
                ppm_change = ((latest_ppm - first_ppm) / first_ppm * 100) if first_ppm > 0 else 0
                st.metric("CO2 Global (ppm)", f"{latest_ppm:.1f}", delta=f"{ppm_change:.1f}%")
                st.caption("Observatorio Mauna Loa")
        
        st.markdown("### 📈 Evolución de CO2 PPM")
        if 'Region' in df_temperature.columns and 'Global' in df_temperature['Region'].values:
            global_ppm = df_temperature[df_temperature['Region'] == 'Global'].sort_values('Year')
            fig_ppm = px.line(
                global_ppm,
                x='Year',
                y='CO2_PPM',
                title='Concentración de CO2 en la Atmósfera',
                markers=True
            )
            fig_ppm.update_layout(template="plotly_dark", height=350)
            st.plotly_chart(fig_ppm, use_container_width=True)
    else:
        st.warning("No hay datos de temperatura disponibles.")

with tab5:
    st.markdown('<p class="section-header">Eventos Climáticos y Mercados de Carbono</p>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🌍 Principales Eventos Climáticos")
        if not df_events.empty:
            severity_colors = {9: '#ff6b6b', 8: '#ff9800', 7: '#ffcc00', 6: '#00cc96'}
            for _, event in df_events.head(10).iterrows():
                severity = int(event['Severity']) if pd.notna(event['Severity']) else 5
                color = severity_colors.get(severity, '#a0b4c8')
                year = event.get('Year', 'N/D')
                st.markdown(f"""
                <div style='background: rgba(30,58,95,0.5); padding: 15px; border-radius: 8px; margin: 10px 0; border-left: 4px solid {color};'>
                    <strong style='color: {color};'>Severidad: {severity}/10</strong>
                    <span style='color: #a0b4c8; font-size: 12px;'> ({year})</span>
                    <p style='color: #ffffff; margin: 5px 0;'>{event['Description']}</p>
                    <small style='color: #a0b4c8;'>{event['Region']}</small>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No hay datos de eventos climáticos disponibles.")
    
    with col2:
        st.markdown("### 💰 Evolución del Mercado de Carbono")
        if not df_carbon.empty:
            fig_carbon = px.line(
                df_carbon,
                x='Year',
                y='Price',
                color='Market',
                title='Precios del Carbono por Mercado',
                markers=True
            )
            fig_carbon.update_layout(template="plotly_dark", height=400)
            st.plotly_chart(fig_carbon, use_container_width=True)
            
            st.markdown("#### 📊 Resumen de Precios")
            price_summary = df_carbon.groupby('Market').agg({
                'Price': ['mean', 'min', 'max']
            }).round(2)
            price_summary.columns = ['Promedio', 'Mínimo', 'Máximo']
            st.dataframe(price_summary, use_container_width=True)
        else:
            st.info("No hay datos de precios de carbono disponibles.")

st.markdown("---")
st.markdown(f"""
<div style='text-align: center; color: #a0b4c8; padding: 20px;'>
    <p>🌍 Inteligencia Climática y Energética Global</p>
    <p style='font-size: 12px;'>
        Desarrollado por 
        <a href="https://www.linkedin.com/in/kevin-andre-carrera-yzquierdo/" 
           target="_blank" 
           style="color:#4da6ff; text-decoration:none;">
            Kevin Carrera
        </a>
        | © 2026
    </p>
</div>
""", unsafe_allow_html=True)