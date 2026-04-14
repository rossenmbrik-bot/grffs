import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from io import BytesIO
import tabula

st.title("Dashboard Ranking Ejecución Presupuestal - GR Ucayali Sede Central")

uploaded_file = st.file_uploader("Sube Excel o PDF con datos", type=['xlsx', 'xls', 'pdf'])

if uploaded_file is not None:
    if uploaded_file.name.endswith('.pdf'):
        # Extraer tablas de PDF
        tables = tabula.read_pdf(uploaded_file, pages='all', multiple_tables=True)
        df = pd.concat(tables, ignore_index=True)
    else:
        df = pd.read_excel(uploaded_file)
    
    # Limpieza básica (ajusta columnas según tu archivo)
    df.columns = df.columns.str.strip()
    if 'Porcentaje_Ejecucion' not in df.columns:
        df['Porcentaje_Ejecucion'] = (df['Ejecutado'] / df['Presupuestado'] * 100).round(2)
    
    df = df.dropna(subset=['Porcentaje_Ejecucion'])
    
    # Filtros
    gerencias = st.multiselect("Filtrar gerencias:", df['Gerencia_Direccion'].unique(), default=df['Gerencia_Direccion'].unique())
    df_filtrado = df[df['Gerencia_Direccion'].isin(gerencias)]
    
    # Métricas clave
    col1, col2, col3 = st.columns(3)
    with col1: st.metric("Ejecución Total %", f"{df_filtrado['Porcentaje_Ejecucion'].mean():.1f}%")
    with col2: st.metric("Presupuestado Total", f"S/ {df_filtrado['Presupuestado'].sum():,.0f}")
    with col3: st.metric("Ejecutado Total", f"S/ {df_filtrado['Ejecutado'].sum():,.0f}")
    
    # Tabla Ranking
    st.subheader("Ranking por % Ejecución")
    ranking = df_filtrado.sort_values('Porcentaje_Ejecucion', ascending=False)[['Gerencia_Direccion', 'Presupuestado', 'Ejecutado', 'Porcentaje_Ejecucion']]
    st.dataframe(ranking)
    
    # Gráficos
    col_a, col_b = st.columns(2)
    with col_a:
        fig_bar = px.bar(ranking.head(10), x='Porcentaje_Ejecucion', y='Gerencia_Direccion', 
                         orientation='h', title="Top 10 Ranking Bar",
                         labels={'Porcentaje_Ejecucion': '% Ejecución'})
        st.plotly_chart(fig_bar, use_container_width=True)
    
    with col_b:
        fig_pie = px.pie(ranking, values='Ejecutado', names='Gerencia_Direccion', title="Distribución Ejecutado")
        st.plotly_chart(fig_pie, use_container_width=True)
    
    # Descarga datos procesados
    csv = df_filtrado.to_csv(index=False).encode('utf-8')
    st.download_button("Descargar CSV actualizado", csv, "datos_procesados.csv", "text/csv")
    
    st.dataframe(df_filtrado)  # Muestra datos crudos