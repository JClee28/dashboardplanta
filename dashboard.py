import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit_authenticator as stauth
import os, datetime, io, re, requests # <-- CORRECCIÓN: Librería requests reincorporada con éxito aquí
import numpy as np

# Configuración de página obligatoria en la primera línea de ejecución
st.set_page_config(page_title="Dashboard Planta", layout="wide")

# --- 1. ESTILOS CORPORATIVOS PREMIUM DE BRUSELAS (TEXTO VISIBLE BLANCO/DORADO) ---
# --- 1. ESTILOS CORPORATIVOS PREMIUM DE BRUSELAS (CORRECCIÓN DE MENÚ DEFINITIVA) ---
st.markdown("""
    <style>
    /* Configuración base de la app y la barra lateral */
    .stApp { background-color: #FAF8F5 !important; font-family: sans-serif !important; }
    section[data-testid="stSidebar"] { background-color: #111B24 !important; min-width: 270px !important; }
    section[data-testid="stSidebar"] h2 { color: #E6C280 !important; font-family: serif !important; letter-spacing: 2px !important; text-align: center !important; }
    section[data-testid="stSidebar"] p, section[data-testid="stSidebar"] span, section[data-testid="stSidebar"] label { color: #FFFFFF !important; }
    
    /* 🔴 REPARACIÓN INMEDIATA DEL TEXTO DEL MENÚ LATERAL 🔴 */
    /* Este selector fuerza el color blanco en los textos del radio button dentro del sidebar */
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label [data-testid="stWidgetMarkdownInsideLabel"] p {
        color: #FFFFFF !important;
        font-size: 0.95rem !important;
        font-weight: 600 !important;
    }

    /* Cambia a Dorado Premium el texto de la opción que se encuentre seleccionada actualmente */
    section[data-testid="stSidebar"] div[data-testid="stRadio"] [data-checked="true"] label [data-testid="stWidgetMarkdownInsideLabel"] p {
        color: #E6C280 !important;
    }

    /* Formato de las filas del menú */
    section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label { 
        background-color: transparent !important; 
        padding: 12px 15px !important; 
        display: flex; 
        border-left: 4px solid transparent !important; 
    }
    
    /* Efecto Hover al pasar el mouse y borde dorado al estar activo */
    section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label:hover, 
    section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] [data-checked="true"] label { 
        background-color: #1B2A36 !important; 
        border-left: 4px solid #E6C280 !important; 
    }
    
    /* Ocultar círculos nativos de selección para mantener interfaz limpia */
    section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] [data-testid="stWidgetMarkdownInsideLabel"]::before { 
        display: none !important; 
    }
    section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] input[type="radio"] { 
        display: none !important; 
    }
    
    /* Estilos de Tarjetas Métricas (KPIs) */
    div[data-testid="stMetric"] { background-color: #FFFFFF !important; border: 1px solid #EAE6DF !important; border-top: 4px solid #C29B68 !important; border-radius: 12px !important; padding: 20px 15px !important; }
    div[data-testid="stMetricLabel"] p { font-size: 0.75rem !important; text-transform: uppercase !important; color: #8C857B !important; font-weight: 600 !important; }
    div[data-testid="stMetricValue"] div { font-size: 1.9rem !important; font-weight: 700 !important; color: #1A365D !important; }
    
    /* Estilos del Contenedor e Inferior de Botón Cerrar Sesión */
    .sidebar-bottom-container { position: fixed; bottom: 20px; width: 230px; background-color: #111B24; padding-top: 10px; border-top: 1px solid #1B2A36; z-index: 999; }
    .sidebar-bottom-container button, section[data-testid="stSidebar"] button { background-color: #1B2A36 !important; color: #E6C280 !important; border: 1px solid #E6C280 !important; width: 100% !important; font-weight: 700 !important; }
    .sidebar-bottom-container button:hover, section[data-testid="stSidebar"] button:hover { background-color: #E6C280 !important; color: #111B24 !important; }
    
    /* SEPARADOR PARA EL CUERPO PRINCIPAL: Mantiene los botones de la página independientes y legibles */
    div[data-testid="stAppViewContainer"] div[data-testid="stRadio"] div[role="radiogroup"] label [data-testid="stWidgetMarkdownInsideLabel"] p { 
        color: #1A365D !important; 
        font-weight: 500 !important; 
    }
    </style>
""", unsafe_allow_html=True)

# --- 2. SISTEMA DE AUTENTICACIÓN NATIVO ---
if "sesion_activa" not in st.session_state:
    st.session_state["sesion_activa"] = False

if not st.session_state["sesion_activa"]:
    st.markdown("<br><br><h2 style='text-align: center; color: #1A365D;'>🔒 ERP Gerencial Planta - Inicio de Sesión</h2>", unsafe_allow_html=True)
    c_izq, c_cen, c_der = st.columns(3) # CORREGIDO: columns(3) evita errores de ejecución
    with c_cen:
        st.write("Introduce las credenciales para desbloquear los paneles del sistema v2.10:")
        usuario_inp = st.text_input("Usuario (admin o gerente):")
        clave_inp = st.text_input("Contraseña:", type="password")
        btn_entrar = st.button("Ingresar al Sistema ERP", use_container_width=True)
        if btn_entrar:
            if (usuario_inp == "admin" and clave_inp == "Password123") or (usuario_inp == "gerente" and clave_inp == "Planta2026"):
                st.session_state["sesion_activa"] = True
                st.session_state["usuario_actual"] = "Administrador" if usuario_inp == "admin" else "Gerente General"
                st.rerun()
            else:
                st.error("❌ Credenciales incorrectas. Intenta de nuevo.")
    st.stop()

# --- 3. CUERPO GENERAL Y MOTOR DE CARGA ---
st.sidebar.markdown("<h2 style='margin-top:-10px;'>PLANTA</h2><p style='text-align:center; color:#E6C280; font-size:0.75rem; letter-spacing:3px; margin-top:-10px; margin-bottom:25px;'>MANAGEMENT ERP</p>", unsafe_allow_html=True)
st.sidebar.markdown(f"👤 **Usuario:** {st.session_state['usuario_actual']}")
st.sidebar.markdown("<br>", unsafe_allow_html=True)

# --- 3. MOTOR DE CARGA ULTRA-ESTRICTO (SIEMPRE LEE EL PARQUET) ---
@st.cache_data(ttl=60)  # ttl=60 hace que la caché expire sola cada 60 segundos por seguridad
def cargar_datos_sistema():
    archivo_parquet = "planta_historico.parquet"
    
    # FORZADO: Si el archivo Parquet existe, se lee directamente sin mirar nada más
    if os.path.exists(archivo_parquet):
        try: 
            df_parquet = pd.read_parquet(archivo_parquet)
            if not df_parquet.empty:
                return df_parquet
        except Exception as e:
            # Si el parquet se daña por alguna razón, dejamos un aviso para soporte
            st.sidebar.error(f"Error crítico leyendo Parquet: {e}")
            pass

    # PLAN B: Solo si el Parquet NO existe (primera vez que instalas la app), procesa el TXT
    if os.path.exists("DespBoard.txt"):
        try:
            df = pd.read_csv("DespBoard.txt", sep="\t", encoding="latin1", low_memory=False)
            
            # Homologación estricta obligatoria
            df['FECHA'] = pd.to_datetime(df['FECHA'], errors='coerce')
            df['AÑO'] = pd.to_numeric(df['AÑO'], errors='coerce').fillna(0).astype(int)
            df['DIA'] = pd.to_numeric(df['DIA'], errors='coerce').fillna(0).astype(int)
            df['NODIA'] = pd.to_numeric(df['NODIA'], errors='coerce').fillna(0).astype(int)
            
            if 'DOCUMENTO' in df.columns: 
                df['DOCUMENTO'] = df['DOCUMENTO'].astype(str).str.strip()
            for col in ['NOMBRE TIENDA', 'MES', 'FAMILIA', 'GRUPO', 'DESCRIPCION']:
                if col in df.columns: 
                    df[col] = df[col].astype(str).fillna("No Especificado").str.strip()
            for col in ['VALOR-ENVIADO', 'COSTO', 'VALOR', 'CANTIDAD-ENV', 'CANTIDAD-REQ']:
                if col in df.columns: 
                    df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
            
            df['RETORNO-NETO'] = df['VALOR-ENVIADO'] - df['COSTO']
            
            # Auto-creamos el Parquet inmediatamente para que la próxima vez use la vía rápida
            df.to_parquet(archivo_parquet, index=False)
            return df
        except:
            pass
            
    return pd.DataFrame()

# Ejecución de la carga global
df = cargar_datos_sistema()

if df.empty:
    opcion_menu = "📥 Actualizar e Internet (GitHub)"
    st.sidebar.warning("⚠️ Base de datos vacía")
else:
    opcion_menu = st.sidebar.radio("MENÚ PRINCIPAL:", [
        "📊 Resumen Ceo Diario", "📈 Resumen Ceo & Proyecciones", 
        "💰 Top Margen Real", "🏪 Por Tienda & Dias", "💳 Cobros", "📥 Actualizar e Internet (GitHub)"
    ])

st.sidebar.markdown('<div class="sidebar-bottom-container">', unsafe_allow_html=True)
if st.sidebar.button("Cerrar Sesión", use_container_width=True):
    st.session_state["sesion_activa"] = False
    st.rerun()
st.sidebar.markdown('</div>', unsafe_allow_html=True)

orden_meses = {
    'ENERO': 1, 'FEBRERO': 2, 'MARZO': 3, 'ABRIL': 4, 'MAYO': 5, 'JUNIO': 6,
    'JULIO': 7, 'AGOSTO': 8, 'SEPTIEMBRE': 9, 'OCTUBRE': 10, 'NOVIEMBRE': 11, 'DICIEMBRE': 12
}

# fin caja 1

# ==========================================
# LÓGICA DE FILTRADO Y REPORTE DIARIO
# ==========================================
def obtener_filtros(key_pref):
    lista_tiendas = ["Todas las tiendas"] + sorted([str(x) for x in df['NOMBRE TIENDA'].unique() if pd.notna(x)])
    lista_anos = ["Todos los años"] + sorted([str(x) for x in df['AÑO'].unique() if x != 0])
    lista_meses = ["Todos los meses"] + sorted([str(x) for x in df['MES'].unique() if pd.notna(x)], key=lambda m: orden_meses.get(m.upper(), 99))
    lista_familias = ["Todas las familias"] + sorted([str(x) for x in df['FAMILIA'].unique() if pd.notna(x)])
    
    c1, c2, c3, c4 = st.columns(4)
    with c1: t = st.selectbox("Tienda", options=lista_tiendas, key=f"t_{key_pref}")
    with c2: a = st.selectbox("Año", options=lista_anos, index=lista_anos.index(str(pd.Timestamp.now().year)) if str(pd.Timestamp.now().year) in lista_anos else 0, key=f"a_{key_pref}")
    with c3: m = st.selectbox("Mes", options=lista_meses, index=lista_meses.index({1:'ENERO', 2:'FEBRERO', 3:'MARZO', 4:'ABRIL', 5:'MAYO', 6:'JUNIO', 7:'JULIO', 8:'AGOSTO', 9:'SEPTIEMBRE', 10:'OCTUBRE', 11:'NOVIEMBRE', 12:'DICIEMBRE'}.get(pd.Timestamp.now().month, 'ENERO')) if {1:'ENERO', 2:'FEBRERO', 3:'MARZO', 4:'ABRIL', 5:'MAYO', 6:'JUNIO', 7:'JULIO', 8:'AGOSTO', 9:'SEPTIEMBRE', 10:'OCTUBRE', 11:'NOVIEMBRE', 12:'DICIEMBRE'}.get(pd.Timestamp.now().month, 'ENERO') in lista_meses else 0, key=f"m_{key_pref}")
    with c4: f = st.selectbox("Familia", options=lista_familias, key=f"f_{key_pref}")
    
    sub_df = df.copy()
    if t != "Todas las tiendas": sub_df = sub_df[sub_df['NOMBRE TIENDA'] == t]
    if a != "Todos los años": sub_df = sub_df[sub_df['AÑO'] == int(a)]
    if m != "Todos los meses": sub_df = sub_df[sub_df['MES'] == m]
    if f != "Todas las familias": sub_df = sub_df[sub_df['FAMILIA'] == f]
    return sub_df

# caja de grafica de resumen ceo diario    

if opcion_menu == "📊 Resumen Ceo Diario" and not df.empty:
    st.title("📊 Resumen Ceo Diario")
    df_f = obtener_filtros("diario")
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Requerido", f"Q{df_f['VALOR'].sum():,.2f}")
    col2.metric("Total Enviado", f"Q{df_f['VALOR-ENVIADO'].sum():,.2f}")
    col3.metric("Fill Rate %", f"{(df_f['VALOR-ENVIADO'].sum() / df_f['VALOR'].sum() * 100 if df_f['VALOR'].sum() > 0 else 0):.2f}%")
    
    # --- 1. LÓGICA DINÁMICA: POR MES (si hay varios meses) O POR DÍA (si es 1 solo mes) ---
    meses_unicos = df_f['MES'].dropna().unique()
    anos_unicos = df_f['AÑO'].dropna().unique()
    
    if len(meses_unicos) > 1:
        # Vista MENSUAL (cuando está en "Todos los meses" o "Todos los años")
        df_d = df_f.groupby(['AÑO', 'MES']).agg({'VALOR-ENVIADO': 'sum', 'VALOR': 'sum'}).reset_index()
        df_d['ORDEN_MES'] = df_d['MES'].str.upper().map(orden_meses)
        df_d = df_d.sort_values(by=['AÑO', 'ORDEN_MES']).reset_index(drop=True)
        
        varios_anos = len(anos_unicos) > 1
        df_d['EJE_X'] = df_d.apply(
            lambda r: f"{r['MES'][:3].upper()} {int(r['AÑO'])}" if varios_anos else r['MES'].upper(),
            axis=1
        )
        df_d['INFO_EXTRA'] = ""
        titulo_eje_x = "Periodo Mensual"
        etiqueta_hover_x = "Mes"
    else:
        # Vista DIARIA (cuando se filtra un solo mes específico)
        df_temp_dia = df_f.copy()
        if 'FECHA' in df_temp_dia.columns:
            dias_map = {0: 'Lunes', 1: 'Martes', 2: 'Miércoles', 3: 'Jueves', 4: 'Viernes', 5: 'Sábado', 6: 'Domingo'}
            df_temp_dia['NOMBRE_DIA'] = pd.to_datetime(df_temp_dia['FECHA'], errors='coerce').dt.dayofweek.map(dias_map).fillna('')
        else:
            df_temp_dia['NOMBRE_DIA'] = ""

        df_d = df_temp_dia.groupby('NODIA').agg({
            'VALOR-ENVIADO': 'sum', 
            'VALOR': 'sum',
            'NOMBRE_DIA': 'first'
        }).reset_index()
        df_d = df_d.sort_values(by='NODIA').reset_index(drop=True)
        df_d['EJE_X'] = df_d['NODIA']
        df_d['INFO_EXTRA'] = df_d['NOMBRE_DIA'].apply(lambda d: f" ({d})" if d != "" else "")
        titulo_eje_x = "Día del Mes"
        etiqueta_hover_x = "Día"

    # Valores en miles (K) exactos para las gráficas
    df_d['ENVIADO_K'] = df_d['VALOR-ENVIADO'] / 1000
    df_d['REQUERIDO_K'] = df_d['VALOR'] / 1000
    
    # Cálculo exacto de la tasa de cumplimiento
    df_d['FR_PORCENTAJE'] = (df_d['VALOR-ENVIADO'] / df_d['VALOR'] * 100).fillna(0)
    
    # Alerta visual dinámica (< 80% en rojo, >= 80% en naranja)
    colores_fr = ['#FF4B4B' if x < 80.0 else '#FFA500' for x in df_d['FR_PORCENTAJE']]
    
    fig = go.Figure()
    
    # 1) Barras de Enviado con monto visible adentro en blanco y nombre de día en el tooltip
    fig.add_trace(go.Bar(
        x=df_d['EJE_X'], 
        y=df_d['ENVIADO_K'], 
        name="Enviado (Q)", 
        marker_color='#1f77b4',
        text=df_d['ENVIADO_K'].apply(lambda v: f"Q{v:,.0f}k" if v >= 15 else ""),
        textposition="inside",
        insidetextanchor="middle",
        textfont=dict(color="white", size=10, family="Arial"),
        customdata=list(zip(df_d['REQUERIDO_K'], df_d['INFO_EXTRA'])),
        hovertemplate=f"<b>{etiqueta_hover_x}:</b> %{{x}}%{{customdata[1]}}<br><b>Requerido:</b> Q%{{customdata[0]:,.1f}}k<br><b>Enviado:</b> Q%{{y:,.1f}}k<extra></extra>"
    ))
    
    # 2) Línea de Fill Rate % con el porcentaje visible encima de cada punto
    fig.add_trace(go.Scatter(
        x=df_d['EJE_X'], 
        y=df_d['FR_PORCENTAJE'], 
        name="FR %", 
        yaxis="y2", 
        mode="lines+markers+text", 
        line=dict(color="#FFA500", width=3),
        marker=dict(color=colores_fr, size=9, symbol="circle", line=dict(width=1, color="white")),
        text=df_d['FR_PORCENTAJE'].apply(lambda p: f"{p:.0f}%" if p > 0 else ""),
        textposition="top center",
        textfont=dict(color="#140104", size=7, family="Arial Black"),
        hovertemplate="<b>FR %:</b> %{y:.1f}%<extra></extra>"
    ))
    
    # Determina si el eje X debe ir de 1 en 1 (solo en vista diaria)
    paso_eje_x = 1 if len(meses_unicos) <= 1 else None

    fig.update_layout(
        xaxis=dict(
            title=titulo_eje_x, 
            fixedrange=True,
            dtick=paso_eje_x,
            tickfont=dict(size=10)
        ),
        yaxis=dict(title="Q (en miles)", tickformat=",.0f", ticksuffix="k", fixedrange=True), 
        yaxis2=dict(title="%", overlaying="y", side="right", tickformat=".0f", range=[0, 118], fixedrange=True), 
        legend=dict(x=0, y=1.1, orientation="h", itemclick=False, itemdoubleclick=False), 
        hovermode="x unified",
        margin=dict(l=20, r=20, t=45, b=20)
    )
    
    # Línea de referencia horizontal roja en el 80%
    fig.add_shape(
        type="line",
        xref="paper", yref="y2",
        x0=0, x1=1, y0=80, y1=80,
        line=dict(color="#FF4B4B", width=2, dash="dash")
    )
    
    # Etiqueta de texto (80%)
    fig.add_annotation(
        xref="paper", yref="y2",
        x=0.98, y=83,
        text="(80%)",
        showarrow=False,
        font=dict(color="#FF4B4B", size=10, family="Arial Black")
    )
    
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

    
    # --- 2. GRÁFICA DE PASTEL POR FAMILIA (CON BLOQUEO DE LEYENDA Y BARRA) ---
    fig_pie = px.pie(
        df_f.groupby('FAMILIA')['VALOR-ENVIADO'].sum().reset_index(), 
        values='VALOR-ENVIADO', 
        names='FAMILIA', 
        hole=0.4, 
        title="🍕 Por Familia"
    )
    fig_pie.update_layout(legend=dict(itemclick=False, itemdoubleclick=False))
    st.plotly_chart(fig_pie, use_container_width=True, config={'displayModeBar': False})
    
    # --- 3. GRÁFICA HORIZONTAL POR TIENDA (CON BLOQUEO TÁCTIL) ---
    df_t = df_f.groupby('NOMBRE TIENDA')['VALOR-ENVIADO'].sum().reset_index().sort_values(by='VALOR-ENVIADO')
    top = st.radio("Mostrar:", ["Top 10 Tiendas", "Top 20 Tiendas", "Todas"], index=1, horizontal=True)
    df_g = df_t.tail(10) if top == "Top 10 Tiendas" else (df_t.tail(20) if top == "Top 20 Tiendas" else df_t)
    
    df_g['ENVIADO_TIENDA_K'] = df_g['VALOR-ENVIADO'] / 1000

# Grafica por tienda
    
    fig_t = px.bar(
        df_g, 
        x='ENVIADO_TIENDA_K', 
        y='NOMBRE TIENDA', 
        orientation='h', 
        color='VALOR-ENVIADO', 
        color_continuous_scale='Blues', 
        text_auto=',.1f',
        custom_data=['VALOR-ENVIADO'],  # <--- Pasa el monto exacto al tooltip
        title="🏪 Por Tienda (Valores en Miles K)"
    )
    
    # Formatea el cuadro flotante con nombre de tienda, valor en K y valor exacto con comas
    fig_t.update_traces(
        hovertemplate="<b>Tienda:</b> %{y}<br><b>Enviado (K):</b> Q%{x:,.1f}k<br><b>Valor Enviado:</b> Q%{customdata[0]:,.2f}<extra></extra>"
    )
    
    fig_t.update_layout(
        xaxis=dict(tickformat=",.0f", ticksuffix="k", fixedrange=True), 
        yaxis=dict(fixedrange=True),
        height=300+(len(df_g)*20), 
        coloraxis_showscale=False
    )
    st.plotly_chart(fig_t, use_container_width=True, config={'displayModeBar': False})

# fin de grafica  resumen ceo diario 


# INICIO RESUMEN CEO Y PROYECCIONES

if opcion_menu == "📈 Resumen Ceo & Proyecciones":
    st.markdown("<h2 style='color: #1A365D; font-family: serif;'>📈 Resumen Ceo & Modelos de Proyección</h2>", unsafe_allow_html=True)

    # --- 1. FUNCIÓN DE FORMATEO CORPORATIVO (Q, M, K) ---
    def formatear_quetzales(valor):
        if abs(valor) >= 1_000_000:
            return f"Q {valor / 1_000_000:.2f} M"
        elif abs(valor) >= 1_000:
            return f"Q {valor / 1_000:.2f} K"
        else:
            return f"Q {valor:,.2f}"

    # --- 2. CONFIGURACIÓN DE FILTROS Y SLIDER DE PROYECCIÓN ---
    fecha_actual = pd.Timestamp.now()
    ano_actual_str = str(fecha_actual.year)
    
    lista_tiendas = ["Todas las tiendas"] + sorted([str(x) for x in df['NOMBRE TIENDA'].unique() if pd.notna(x)])
    lista_anos = ["Todos los años"] + sorted([str(x) for x in df['AÑO'].unique() if x != 0])
    lista_meses = ["Todos los meses"] + sorted([str(x) for x in df['MES'].unique() if pd.notna(x)], key=lambda m: orden_meses.get(m.upper(), 99))

    c1, c2, c3, c4 = st.columns([1.2, 1, 1, 1.3])
    with c1:
        t_sel = st.selectbox("Tienda Destino", options=lista_tiendas, key="p_tienda")
    with c2:
        idx_ano = lista_anos.index(ano_actual_str) if ano_actual_str in lista_anos else 0
        a_sel = st.selectbox("Año Fiscal", options=lista_anos, index=idx_ano, key="p_ano")
    with c3:
        idx_mes = lista_meses.index("Todos los meses") if "Todos los meses" in lista_meses else 0
        m_sel = st.selectbox("Mes Operativo", options=lista_meses, index=idx_mes, key="p_mes")
    with c4:
        pct_crecimiento = st.slider(
            "Meta Crecimiento (%)", 
            min_value=-20, 
            max_value=50, 
            value=5, 
            step=1,
            format="%d%%",
            key="p_slider_pct"
        )

    factor_proyeccion = 1 + (pct_crecimiento / 100.0)

    # Aplicación de filtros sobre el DataFrame
    df_proyecciones = df.copy()
    if t_sel != "Todas las tiendas":
        df_proyecciones = df_proyecciones[df_proyecciones['NOMBRE TIENDA'] == t_sel]
    if a_sel != "Todos los años":
        df_proyecciones = df_proyecciones[df_proyecciones['AÑO'] == int(a_sel)]
    if m_sel != "Todos los meses":
        df_proyecciones = df_proyecciones[df_proyecciones['MES'] == m_sel]

    if df_proyecciones.empty:
        st.warning("⚠️ No se encontraron registros de planta para los filtros seleccionados.")
        st.stop()

     # --- 3. CÁLCULO DE MÉTRICAS Y LÓGICA COMBINADA DE PROYECCIÓN ---
    # Agrupamos por AÑO y MES para que al elegir "Todos los años" NO se sumen meses de años distintos
    df_mensual = df_proyecciones.groupby(['AÑO', 'MES'])['VALOR-ENVIADO'].sum().reset_index()
    df_mensual['ORDEN_MES'] = df_mensual['MES'].str.upper().map(orden_meses)
    df_mensual = df_mensual.sort_values(by=['AÑO', 'ORDEN_MES']).reset_index(drop=True)

    # Etiqueta cronológica: si se ven varios años, muestra "ENERO 2025"; si es un solo año, muestra "ENERO"
    varios_anos = df_mensual['AÑO'].nunique() > 1
    df_mensual['ETIQUETA'] = df_mensual.apply(
        lambda r: f"{r['MES'][:3].upper()} {int(r['AÑO'])}" if varios_anos else r['MES'].upper(),
        axis=1
    )

    monto_total_periodo = df_mensual['VALOR-ENVIADO'].sum()
    promedio_mensual = df_mensual['VALOR-ENVIADO'].mean() if not df_mensual.empty else 0

    # Separar meses cerrados vs mes en curso
    if len(df_mensual) >= 2:
        fila_cerrada = df_mensual.iloc[-2]
        fila_actual = df_mensual.iloc[-1]

        mes_cerrado_nombre = fila_cerrada['MES'].upper()
        ano_cerrado = int(fila_cerrada['AÑO'])
        etiqueta_cerrada = fila_cerrada['ETIQUETA']
        monto_mes_cerrado = fila_cerrada['VALOR-ENVIADO']

        mes_objetivo_nombre = fila_actual['MES'].upper()
        ano_objetivo = int(fila_actual['AÑO'])
        etiqueta_objetivo = fila_actual['ETIQUETA']
        monto_avance_actual = fila_actual['VALOR-ENVIADO']

        meses_grafica = df_mensual['ETIQUETA'].iloc[:-1].tolist()
        valores_reales = df_mensual['VALOR-ENVIADO'].iloc[:-1].tolist()

    elif len(df_mensual) == 1:
        fila_cerrada = df_mensual.iloc[-1]
        mes_cerrado_nombre = fila_cerrada['MES'].upper()
        ano_cerrado = int(fila_cerrada['AÑO'])
        etiqueta_cerrada = fila_cerrada['ETIQUETA']
        monto_mes_cerrado = fila_cerrada['VALOR-ENVIADO']

        ultimo_idx = orden_meses.get(mes_cerrado_nombre, 1)
        idx_siguiente = (ultimo_idx % 12) + 1
        mes_objetivo_nombre = [k for k, v in orden_meses.items() if v == idx_siguiente][0]
        ano_objetivo = ano_cerrado + 1 if ultimo_idx == 12 else ano_cerrado
        etiqueta_objetivo = f"{mes_objetivo_nombre[:3]} {ano_objetivo}" if varios_anos else mes_objetivo_nombre

        monto_avance_actual = 0
        meses_grafica = df_mensual['ETIQUETA'].tolist()
        valores_reales = df_mensual['VALOR-ENVIADO'].tolist()
    else:
        mes_cerrado_nombre = "N/A"
        ano_cerrado = fecha_actual.year
        etiqueta_cerrada = "N/A"
        mes_objetivo_nombre = "SIGUIENTE"
        ano_objetivo = fecha_actual.year
        etiqueta_objetivo = "SIGUIENTE"
        monto_mes_cerrado = 0
        monto_avance_actual = 0
        meses_grafica = []
        valores_reales = []

    # Lógica combinada: Busca siempre el mismo mes del año anterior al mes objetivo (funciona incluso en "Todos los años")
    base_calculo = monto_mes_cerrado
    origen_base = f"vs {mes_cerrado_nombre} {ano_cerrado}"

    anio_anterior_objetivo = ano_objetivo - 1
    df_base_ant = df[df['AÑO'] == anio_anterior_objetivo]
    if t_sel != "Todas las tiendas":
        df_base_ant = df_base_ant[df_base_ant['NOMBRE TIENDA'] == t_sel]

    venta_anio_ant = df_base_ant[df_base_ant['MES'].str.upper() == mes_objetivo_nombre]['VALOR-ENVIADO'].sum()

    if venta_anio_ant > 0:
        base_calculo = venta_anio_ant
        origen_base = f"vs {mes_objetivo_nombre} {anio_anterior_objetivo}"

    monto_proyectado = base_calculo * factor_proyeccion
    pct_avance_meta = (monto_avance_actual / monto_proyectado * 100) if monto_proyectado > 0 else 0

    # --- 4. FILA DE TARJETAS EJECUTIVAS PREMIUM ---
    k1, k2, k3 = st.columns(3)
    with k1:
        st.metric(
            label="Acumulado Real Seleccionado",
            value=formatear_quetzales(monto_total_periodo),
            delta=f"{len(df_mensual)} meses evaluados"
        )
    with k2:
        st.metric(
            label=f"Cierre Último Mes ({etiqueta_cerrada})",
            value=formatear_quetzales(monto_mes_cerrado),
            delta=f"Promedio: {formatear_quetzales(promedio_mensual)}",
            delta_color="normal"
        )
    with k3:
        signo = "+" if pct_crecimiento >= 0 else ""
        color_badge = "#09AB3B" if pct_crecimiento >= 0 else "#FF2B2B"
        bg_badge = "rgba(9, 171, 59, 0.1)" if pct_crecimiento >= 0 else "rgba(255, 43, 43, 0.1)"
        flecha = "↑" if pct_crecimiento >= 0 else "↓"

        # Tarjeta personalizada en 2 líneas para que el mes y año de comparación nunca se corten
        st.markdown(f"""
        <div style="padding: 12px 16px; border-radius: 10px; border: 1px solid rgba(49, 51, 63, 0.2); background-color: transparent;">
            <div style="font-size: 14px; color: inherit; opacity: 0.85; margin-bottom: 4px;">
                🔮 Proyección {mes_objetivo_nombre} {ano_objetivo} ({signo}{pct_crecimiento}%)
            </div>
            <div style="font-size: 32px; font-weight: 700; line-height: 1.15; margin-bottom: 6px;">
                {formatear_quetzales(monto_proyectado)}
            </div>
            <div style="display: inline-block; padding: 3px 8px; border-radius: 6px; background-color: {bg_badge}; color: {color_badge}; font-size: 12px; font-weight: 600; line-height: 1.35;">
                {flecha} Base: {formatear_quetzales(base_calculo)}<br>
                <span style="font-weight: 500;">({origen_base})</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # --- 5. 📈 GRÁFICA DE TENDENCIA: BARRAS + LÍNEA + PROYECCIÓN Y AVANCE REAL ---
    st.markdown(f"### 📊 Tendencia Histórica, Proyección y Avance {mes_objetivo_nombre} {ano_objetivo}")

    def fmt_etiqueta(val):
        if val <= 0:
            return ""
        if abs(val) >= 1_000_000:
            return f"Q{val / 1_000_000:.1f}M"
        elif abs(val) >= 1_000:
            return f"Q{val / 1_000:.0f}K"
        return f"Q{val:,.0f}"

    fig_proyecciones = go.Figure()

    # 1) Barras suaves en tono arena/dorado para los meses cerrados (con el monto adentro)
    etiquetas_reales = [fmt_etiqueta(v) for v in valores_reales]
    fig_proyecciones.add_trace(go.Bar(
        x=meses_grafica,
        y=valores_reales,
        name='Histórico Cerrado',
        width=0.42,
        marker_color='#DFC8A2',
        marker_line_color='#C29B68',
        marker_line_width=1,
        text=etiquetas_reales,
        textposition='inside',
        insidetextanchor='middle',
        textangle=0,
        textfont=dict(color='#1A365D', size=9, family='Arial Black'),
        hovertemplate='Periodo: %{x}<br>Cierre Real: Q %{y:,.2f}<extra></extra>'
    ))

    # 2) Línea azul limpia sobre las barras para marcar la curva de tendencia
    fig_proyecciones.add_trace(go.Scatter(
        x=meses_grafica,
        y=valores_reales,
        mode='lines+markers',
        name='Tendencia',
        line=dict(color='#1A365D', width=3, shape='spline'),
        marker=dict(size=7, color='#1A365D'),
        hoverinfo='skip'
    ))

    # 3) Línea dorada punteada: Proyección con etiqueta destacada arriba
    if len(meses_grafica) > 0:
        x_proy = [meses_grafica[-1], etiqueta_objetivo]
        y_proy = [valores_reales[-1], monto_proyectado]

        fig_proyecciones.add_trace(go.Scatter(
            x=x_proy,
            y=y_proy,
            mode='lines+markers+text',
            name=f'🔮 Meta {etiqueta_objetivo} ({signo}{pct_crecimiento}%)',
            line=dict(color='#C29B68', width=3, dash='dash'),
            marker=dict(size=10, symbol='diamond', color='#1A365D', line=dict(width=1.5, color='#C29B68')),
            text=["", f"Meta: {fmt_etiqueta(monto_proyectado)}"],
            textposition='top center',
            textfont=dict(color='#9C7A4C', size=10, family='Arial Black'),
            hovertemplate='Periodo: %{x}<br>Meta Proyectada: Q %{y:,.2f}<extra></extra>'
        ))

    # 4) Barra verde: Avance real acumulado con texto horizontal limpio
    if monto_avance_actual > 0:
        texto_barra = f"{fmt_etiqueta(monto_avance_actual)}<br>({pct_avance_meta:.0f}%)"
        fig_proyecciones.add_trace(go.Bar(
            x=[etiqueta_objetivo],
            y=[monto_avance_actual],
            name=f'✅ Avance Real {etiqueta_objetivo} ({pct_avance_meta:.1f}% de meta)',
            width=0.42,
            marker_color='rgba(46, 139, 87, 0.80)',
            marker_line_color='#2E8B57',
            marker_line_width=1,
            text=[texto_barra],
            textposition='auto',
            textangle=0,  # <--- Evita que el texto se gire verticalmente
            textfont=dict(size=9, family='Arial Black'),
            hovertemplate=f'Periodo: %{{x}}<br>Avance Actual: Q %{{y:,.2f}}<br>Cumplimiento: {pct_avance_meta:.1f}%<extra></extra>'
        ))

    todos_valores = valores_reales + [monto_proyectado, monto_avance_actual]
    max_y = max(todos_valores) if todos_valores else 100

    fig_proyecciones.update_layout(
        barmode='overlay',
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            itemclick=False,
            itemdoubleclick=False
        ),
        margin=dict(l=20, r=20, t=45, b=20),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(
            title="Periodo Cronológico",
            type="category",
            gridcolor='#EAE6DF',
            tickfont=dict(size=10),
            fixedrange=True
        ),
        yaxis=dict(
            title="Monto Facturado (Q)",
            gridcolor='#EAE6DF',
            range=[0, max_y * 1.18],
            fixedrange=True
        )
    )

    st.plotly_chart(fig_proyecciones, use_container_width=True, config={'displayModeBar': False})
    



# FIN RESUMEN CEO Y PROYECCIONES

# inicio grafica TOP MARGEN REAL    


# ==========================================
# MÓDULO: 💰 TOP MARGEN REAL (BLINDADO MÓVIL)
# ==========================================
if opcion_menu == "💰 Top Margen Real":
    st.markdown("<h2 style='color: #1A365D; font-family: serif;'>💰 Análisis de Rentabilidad y Top Margen Real</h2>", unsafe_allow_html=True)

    # --- 1. FUNCIÓN DE FORMATEO CORPORATIVO (Q, M, K) ---
    def formatear_quetzales(valor):
        if abs(valor) >= 1_000_000:
            return f"Q {valor / 1_000_000:.2f} M"
        elif abs(valor) >= 1_000:
            return f"Q {valor / 1_000:.2f} K"
        else:
            return f"Q {valor:,.2f}"

    # --- 2. CONFIGURACIÓN DE FILTROS CORPORATIVOS ---
    fecha_actual = pd.Timestamp.now()
    ano_actual_str = str(fecha_actual.year)

    lista_tiendas = ["Todas las tiendas"] + sorted([str(x) for x in df['NOMBRE TIENDA'].unique() if pd.notna(x)])
    lista_anos = ["Todos los años"] + sorted([str(x) for x in df['AÑO'].unique() if x != 0])
    lista_meses = ["Todos los meses"] + sorted([str(x) for x in df['MES'].unique() if pd.notna(x)], key=lambda m: orden_meses.get(m.upper(), 99))

    c1, c2, c3 = st.columns(3)
    with c1: 
        t_sel = st.selectbox("Tienda Destino", options=lista_tiendas, key="m_tienda")
    with c2: 
        idx_ano = lista_anos.index(ano_actual_str) if ano_actual_str in lista_anos else 0
        a_sel = st.selectbox("Año Fiscal", options=lista_anos, index=idx_ano, key="m_ano")
    with c3: 
        idx_mes = lista_meses.index("Todos los meses") if "Todos los meses" in lista_meses else 0
        m_sel = st.selectbox("Mes Operativo", options=lista_meses, index=idx_mes, key="m_mes")

    # Aplicación de filtros
    df_margen = df.copy()
    if t_sel != "Todas las tiendas": 
        df_margen = df_margen[df_margen['NOMBRE TIENDA'] == t_sel]
    if a_sel != "Todos los años": 
        df_margen = df_margen[df_margen['AÑO'] == int(a_sel)]
    if m_sel != "Todos los meses": 
        df_margen = df_margen[df_margen['MES'] == m_sel]

    if df_margen.empty:
        st.warning("⚠️ No se encontraron registros de rentabilidad para los filtros seleccionados.")
        st.stop()

    # --- 3. CÁLCULOS MACRO ---
    enviado_total = df_margen['VALOR-ENVIADO'].sum()
    costo_total = df_margen['COSTO'].sum()
    margen_neto_total = df_margen['RETORNO-NETO'].sum()
    porcentaje_margen_global = (margen_neto_total / enviado_total * 100) if enviado_total > 0 else 0

    # --- 4. TARJETAS EJECUTIVAS BRUSELAS STYLE ---
    k1, k2, k3 = st.columns(3)
    with k1:
        st.metric(label="Monto Total Enviado", value=formatear_quetzales(enviado_total), delta="Ingreso Bruto de Planta")
    with k2:
        st.metric(label="Costo de Producción Total", value=formatear_quetzales(costo_total), delta=f"Ratio de Costo: {(costo_total / enviado_total * 100) if enviado_total > 0 else 0:.1f}%", delta_color="inverse")
    with k3:
        st.metric(label="Margen Real Obtenido", value=formatear_quetzales(margen_neto_total), delta=f"Eficiencia: {porcentaje_margen_global:.1f}% del enviado", delta_color="normal")

    st.markdown("<br>", unsafe_allow_html=True)

    # --- 5. FILA SUPERIOR DE GRÁFICOS: FAMILIAS Y GRUPOS ---
    g1, g2 = st.columns(2)

    with g1:
        st.markdown("### 🏆 Top 10 Familias por Margen Neto (Q)")
        df_fam_margen = df_margen.groupby('FAMILIA').agg({'RETORNO-NETO': 'sum', 'VALOR-ENVIADO': 'sum'}).reset_index()
        df_fam_margen['PCT_MARGEN'] = (df_fam_margen['RETORNO-NETO'] / df_fam_margen['VALOR-ENVIADO'] * 100).fillna(0)
        df_fam_margen = df_fam_margen.sort_values(by='RETORNO-NETO', ascending=True).tail(10)
        
        fig_fam = px.bar(
            df_fam_margen, 
            x='RETORNO-NETO', 
            y='FAMILIA', 
            orientation='h',
            color_discrete_sequence=['#1A365D'],
            custom_data=['PCT_MARGEN'],
            labels={'RETORNO-NETO': 'Margen Neto (Q)', 'FAMILIA': 'Familia'}
        )
        fig_fam.update_traces(
            marker_line_color='#C29B68', 
            marker_line_width=1, 
            hovertemplate='<b>Familia:</b> %{y}<br><b>Margen:</b> Q %{x:,.2f}<br><b>Rentabilidad:</b> %{customdata[0]:.1f}%<extra></extra>'
        )
        fig_fam.update_layout(
            margin=dict(l=20, r=20, t=20, b=20), 
            plot_bgcolor='rgba(0,0,0,0)', 
            paper_bgcolor='rgba(0,0,0,0)', 
            xaxis=dict(gridcolor='#EAE6DF', tickformat=",.0f", fixedrange=True),
            yaxis=dict(fixedrange=True)
        )
        st.plotly_chart(fig_fam, use_container_width=True, config={'displayModeBar': False})

    with g2:
        st.markdown("### 📉 Distribución de Rentabilidad Operativa por Grupo")
        df_grupo_margen = df_margen.groupby('GRUPO').agg({'VALOR-ENVIADO': 'sum', 'RETORNO-NETO': 'sum'}).reset_index()
        df_grupo_margen = df_grupo_margen.sort_values(by='RETORNO-NETO', ascending=False).head(15)

        fig_scat = go.Figure()
        fig_scat.add_trace(go.Bar(
            x=df_grupo_margen['GRUPO'], 
            y=df_grupo_margen['VALOR-ENVIADO'], 
            name='Valor Enviado', 
            marker_color='#1A365D',
            hovertemplate='<b>Enviado:</b> Q %{y:,.2f}<extra></extra>'
        ))
        fig_scat.add_trace(go.Bar(
            x=df_grupo_margen['GRUPO'], 
            y=df_grupo_margen['RETORNO-NETO'], 
            name='Margen Real', 
            marker_color='#C29B68',
            hovertemplate='<b>Margen Real:</b> Q %{y:,.2f}<extra></extra>'
        ))
        fig_scat.update_layout(
            barmode='group', 
            hovermode="x unified",
            legend=dict(
                orientation="h", 
                yanchor="bottom", 
                y=1.02, 
                xanchor="left", 
                x=0,
                itemclick=False,
                itemdoubleclick=False
            ),
            margin=dict(l=20, r=20, t=20, b=20), 
            plot_bgcolor='rgba(0,0,0,0)', 
            paper_bgcolor='rgba(0,0,0,0)',
            yaxis=dict(gridcolor='#EAE6DF', tickformat=",.0f", fixedrange=True), 
            xaxis=dict(tickangle=45, fixedrange=True)
        )
        st.plotly_chart(fig_scat, use_container_width=True, config={'displayModeBar': False})

    # --- 6. FILA INFERIOR NUEVA: GRÁFICO DE TIENDAS CON SELECTOR DE RANGO DENTRO DE LA PÁGINA ---
    st.markdown("<hr style='border: 0.5px solid #EAE6DF;'>", unsafe_allow_html=True)
    
    c_tit, c_opt = st.columns([2, 1])
    with c_tit:
        st.markdown("### 🏪 Rendimiento de Margen Neto por Tienda Destino")
    with c_opt:
        top_tiendas_opcion = st.selectbox(
            "Visualizar rango:",
            options=["Top 10 mejores", "Top 20 mejores", "Todas las tiendas"],
            index=0,
            key="opt_top_tiendas"
        )

    df_tiendas_margen = df_margen.groupby('NOMBRE TIENDA').agg({'RETORNO-NETO': 'sum', 'VALOR-ENVIADO': 'sum'}).reset_index()
    df_tiendas_margen['PCT_MARGEN'] = (df_tiendas_margen['RETORNO-NETO'] / df_tiendas_margen['VALOR-ENVIADO'] * 100).fillna(0)
    
    if top_tiendas_opcion == "Top 10 mejores":
        df_tiendas_margen = df_tiendas_margen.sort_values(by='RETORNO-NETO', ascending=True).tail(10)
    elif top_tiendas_opcion == "Top 20 mejores":
        df_tiendas_margen = df_tiendas_margen.sort_values(by='RETORNO-NETO', ascending=True).tail(20)
    else:
        df_tiendas_margen = df_tiendas_margen.sort_values(by='RETORNO-NETO', ascending=True)

    fig_tiendas = px.bar(
        df_tiendas_margen, 
        x='RETORNO-NETO', 
        y='NOMBRE TIENDA', 
        orientation='h',
        color_discrete_sequence=['#C29B68'],
        custom_data=['PCT_MARGEN'],
        labels={'RETORNO-NETO': 'Margen Neto (Q)', 'NOMBRE TIENDA': 'Tienda'}
    )
    fig_tiendas.update_traces(
        marker_line_color='#1A365D', 
        marker_line_width=1, 
        hovertemplate='<b>Tienda:</b> %{y}<br><b>Margen:</b> Q %{x:,.2f}<br><b>Rentabilidad:</b> %{customdata[0]:.1f}%<extra></extra>'
    )
    fig_tiendas.update_layout(
        margin=dict(l=20, r=20, t=10, b=20), 
        plot_bgcolor='rgba(0,0,0,0)', 
        paper_bgcolor='rgba(0,0,0,0)',
        height=max(320, len(df_tiendas_margen) * 28),
        xaxis=dict(gridcolor='#EAE6DF', tickformat=",.0f", fixedrange=True), 
        yaxis=dict(dtick=1, fixedrange=True)
    )
    st.plotly_chart(fig_tiendas, use_container_width=True, config={'displayModeBar': False})

    # --- 7. TABLA AUDITORÍA SKUS INFERIOR ---
    st.markdown("### 🔍 Auditoría de Margen Real por Descripción de Producto")
    df_sku = df_margen.groupby(['FAMILIA', 'DESCRIPCION']).agg({
        'CANTIDAD-ENV': 'sum', 'VALOR-ENVIADO': 'sum', 'COSTO': 'sum', 'RETORNO-NETO': 'sum'
    }).reset_index()
    df_sku['% Margen'] = (df_sku['RETORNO-NETO'] / df_sku['VALOR-ENVIADO'] * 100).fillna(0)
    df_sku = df_sku.sort_values(by='RETORNO-NETO', ascending=False).reset_index(drop=True)

    st.dataframe(
        df_sku.style.format({
            'CANTIDAD-ENV': '{:,.0f}', 'VALOR-ENVIADO': 'Q {:,.2f}', 'COSTO': 'Q {:,.2f}', 'RETORNO-NETO': 'Q {:,.2f}', '% Margen': '{:.1f}%'
        }),
        use_container_width=True, hide_index=True
    )

# fin grafica top margen real

# inicio POR TIENDAS & DIAS

# ==========================================
# MÓDULO: 🏪 POR TIENDA & DIAS (BLINDADO MÓVIL)
# ==========================================
if opcion_menu == "🏪 Por Tienda & Dias":
    st.markdown("<h2 style='color: #1A365D; font-family: serif;'>🏪 Análisis Operativo por Tiendas y Días de Despacho</h2>", unsafe_allow_html=True)

    # --- 1. FUNCIÓN DE FORMATEO CORPORATIVO (Q, M, K) ---
    def formatear_quetzales(valor):
        if abs(valor) >= 1_000_000:
            return f"Q {valor / 1_000_000:.2f} M"
        elif abs(valor) >= 1_000:
            return f"Q {valor / 1_000:.2f} K"
        else:
            return f"Q {valor:,.2f}"

    # --- 2. CONFIGURACIÓN DE FILTROS CORPORATIVOS ---
    fecha_actual = pd.Timestamp.now()
    ano_actual_str = str(fecha_actual.year)

    lista_tiendas = ["Todas las tiendas"] + sorted([str(x) for x in df['NOMBRE TIENDA'].unique() if pd.notna(x)])
    lista_anos = ["Todos los años"] + sorted([str(x) for x in df['AÑO'].unique() if x != 0])
    lista_meses = ["Todos los meses"] + sorted([str(x) for x in df['MES'].unique() if pd.notna(x)], key=lambda m: orden_meses.get(m.upper(), 99))

    c1, c2, c3 = st.columns(3)
    with c1: 
        t_sel = st.selectbox("Tienda Destino", options=lista_tiendas, key="td_tienda")
    with c2: 
        idx_ano = lista_anos.index(ano_actual_str) if ano_actual_str in lista_anos else 0
        a_sel = st.selectbox("Año Fiscal", options=lista_anos, index=idx_ano, key="td_ano")
    with c3: 
        idx_mes = lista_meses.index("Todos los meses") if "Todos los meses" in lista_meses else 0
        m_sel = st.selectbox("Mes Operativo", options=lista_meses, index=idx_mes, key="td_mes")

    # Aplicación de filtros
    df_td = df.copy()
    if t_sel != "Todas las tiendas": 
        df_td = df_td[df_td['NOMBRE TIENDA'] == t_sel]
    if a_sel != "Todos los años": 
        df_td = df_td[df_td['AÑO'] == int(a_sel)]
    if m_sel != "Todos los meses": 
        df_td = df_td[df_td['MES'] == m_sel]

    if df_td.empty:
        st.warning("⚠️ No se encontraron registros para los filtros seleccionados.")
        st.stop()

    

    # --- 3. PROCESAMIENTO DE DÍAS DE LA SEMANA ---
    if 'FECHA' in df_td.columns:
        df_td['FECHA_DT'] = pd.to_datetime(df_td['FECHA'], errors='coerce')
        dias_semana_map = {0: 'Lunes', 1: 'Martes', 2: 'Miércoles', 3: 'Jueves', 4: 'Viernes', 5: 'Sábado', 6: 'Domingo'}
        df_td['DIA_SEMANA'] = df_td['FECHA_DT'].dt.dayofweek.map(dias_semana_map)
    else:
        df_td['DIA_SEMANA'] = "No Especificado"

    orden_dias_semana = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']



    # --- TARJETAS EJECUTIVAS DE LOGÍSTICA Y DESPACHO ---
    total_enviado_td = df_td['VALOR-ENVIADO'].sum()
    tiendas_activas = df_td['NOMBRE TIENDA'].nunique()
        
    # Cálculo de promedio por día operado
    dias_operados = df_td['FECHA_DT'].dt.date.nunique() if 'FECHA_DT' in df_td.columns else 1
    dias_operados = max(1, dias_operados)
    promedio_diario_td = total_enviado_td / dias_operados
    
    # Cálculo del día de la semana con mayor volumen
    resumen_sem_kpi = df_td.groupby('DIA_SEMANA')['VALOR-ENVIADO'].sum()
    if not resumen_sem_kpi.empty:
            dia_pico_nombre = resumen_sem_kpi.idxmax()
            dia_pico_monto = resumen_sem_kpi.max()
    else:
            dia_pico_nombre = "N/A"
            dia_pico_monto = 0
    
    k1, k2, k3 = st.columns(3)
    with k1:
            st.metric(
                label="Total Enviado Seleccionado",
                value=formatear_quetzales(total_enviado_td),
                delta=f"{tiendas_activas} tiendas con despacho"
            )
    with k2:
            st.metric(
                label="Promedio por Día Operado",
                value=formatear_quetzales(promedio_diario_td),
                delta=f"{dias_operados} días activos evaluados",
                delta_color="normal"
            )
    with k3:
            st.metric(
                label=f"Día Pico ({dia_pico_nombre})",
                value=formatear_quetzales(dia_pico_monto),
                delta="Mayor volumen semanal",
                delta_color="normal"
            )
    
    st.markdown("<br>", unsafe_allow_html=True)



    # --- 4. GRÁFICOS DE ALTA DENSIDAD OPERATIVA ---
    g1, g2 = st.columns(2)

    with g1:
        st.markdown("### 📅 Volumen de Envío por Día de la Semana")
        df_semana = df_td.groupby('DIA_SEMANA')['VALOR-ENVIADO'].sum().reset_index()
        
        # Reordenar de lunes a domingo de forma segura
        df_semana['DIA_SEMANA'] = pd.Categorical(df_semana['DIA_SEMANA'], categories=orden_dias_semana, ordered=True)
        df_semana = df_semana.sort_values('DIA_SEMANA')

        fig_sem = px.bar(
            df_semana, 
            x='DIA_SEMANA', 
            y='VALOR-ENVIADO',
            color_discrete_sequence=['#1A365D'],
            labels={'VALOR-ENVIADO': 'Total Enviado (Q)', 'DIA_SEMANA': 'Día de la Semana'}
        )
        fig_sem.update_traces(
            marker_line_color='#C29B68', 
            marker_line_width=1, 
            hovertemplate='<b>Día:</b> %{x}<br><b>Enviado:</b> Q %{y:,.2f}<extra></extra>'
        )
        fig_sem.update_layout(
            margin=dict(l=20, r=20, t=20, b=20), 
            plot_bgcolor='rgba(0,0,0,0)', 
            paper_bgcolor='rgba(0,0,0,0)', 
            xaxis=dict(fixedrange=True),
            yaxis=dict(gridcolor='#EAE6DF', tickformat=",.0f", fixedrange=True)
        )
        st.plotly_chart(fig_sem, use_container_width=True, config={'displayModeBar': False})

    with g2:
        st.markdown("### 📊 Comportamiento de Envíos a lo largo del Mes")
        
        df_dia_calculado = df_td.copy()
        df_dia_calculado['FECHA_DT'] = pd.to_datetime(df_dia_calculado['FECHA'], errors='coerce')
        df_dia_calculado['DIA_REAL'] = df_dia_calculado['FECHA_DT'].dt.day
        df_dia_calculado = df_dia_calculado[df_dia_calculado['DIA_REAL'].notna() & (df_dia_calculado['DIA_REAL'] > 0)]
        
        if not df_dia_calculado.empty:
            df_dia_mes = df_dia_calculado.groupby('DIA_REAL')['VALOR-ENVIADO'].sum().reset_index()
            df_dia_mes = df_dia_mes.sort_values(by='DIA_REAL')
            
            fig_dia_mes = go.Figure()
            fig_dia_mes.add_trace(go.Scatter(
                x=df_dia_mes['DIA_REAL'], 
                y=df_dia_mes['VALOR-ENVIADO'],
                mode='lines+markers', 
                name='Monto Despachado',
                line=dict(color='#C29B68', width=3),
                marker=dict(size=6, color='#1A365D'),
                hovertemplate='<b>Día %{x}</b><br><b>Enviado:</b> Q %{y:,.2f}<extra></extra>'
            ))
            
            fig_dia_mes.update_layout(
                margin=dict(l=20, r=20, t=20, b=20), 
                plot_bgcolor='rgba(0,0,0,0)', 
                paper_bgcolor='rgba(0,0,0,0)',
                xaxis=dict(
                    title="Día del Mes", 
                    tickmode='linear', 
                    dtick=1,             # Muestra todos los días de 1 en 1 sin saltos
                    range=[0.5, 31.5],   # Margen limpio para que no se corten los puntos 1 y 31
                    tickfont=dict(size=10),
                    gridcolor='#EAE6DF',
                    fixedrange=True      # Bloqueo táctil horizontal
                ),
                yaxis=dict(
                    title="Monto (Q)", 
                    gridcolor='#EAE6DF', 
                    tickformat=",.0f",
                    fixedrange=True      # Bloqueo táctil vertical
                ),
                hovermode="x unified"
            )
            st.plotly_chart(fig_dia_mes, use_container_width=True, config={'displayModeBar': False})
        else:
            st.info("ℹ️ Los registros seleccionados no contienen una columna de FECHA válida para graficar.")

    # --- 5. MATRIZ DE CALOR / ANALÍTICA INTERNA REPARADA (DIAS 1-31) ---
    st.markdown("### 🗺️ Matriz de Distribución Logística: Tiendas vs Días del Mes (Top 15 Tiendas)")
    
    df_pivot_rep = df_td.copy()
    df_pivot_rep['FECHA_DT'] = pd.to_datetime(df_pivot_rep['FECHA'], errors='coerce')
    df_pivot_rep['DIA_REAL'] = df_pivot_rep['FECHA_DT'].dt.day
    df_pivot_rep = df_pivot_rep[df_pivot_rep['DIA_REAL'].notna() & (df_pivot_rep['DIA_REAL'] > 0)]
    
    if not df_pivot_rep.empty:
        top_15_tiendas = df_pivot_rep.groupby('NOMBRE TIENDA')['VALOR-ENVIADO'].sum().nlargest(15).index
        df_pivot_data = df_pivot_rep[df_pivot_rep['NOMBRE TIENDA'].isin(top_15_tiendas)]
        
        df_pivot = df_pivot_data.pivot_table(
            values='VALOR-ENVIADO', 
            index='NOMBRE TIENDA', 
            columns='DIA_REAL', 
            aggfunc='sum'
        ).fillna(0)
        
        # Asegurar orden ascendente de días y orden por volumen total de tiendas
        df_pivot = df_pivot.reindex(top_15_tiendas)
        df_pivot.columns = [int(c) for c in df_pivot.columns]
        df_pivot = df_pivot.reindex(sorted(df_pivot.columns), axis=1)
        
        def formato_matriz(valor):
            if valor == 0:
                return "-"
            elif abs(valor) >= 1_000_000:
                return f"{valor / 1_000_000:.1f}M"
            elif abs(valor) >= 1_000:
                return f"{valor / 1_000:.0f}K"
            else:
                return f"{valor:,.0f}"

        st.dataframe(
            df_pivot.style.format(formato_matriz).background_gradient(cmap="Blues", axis=None),
            use_container_width=True
        )


    


# ==========================================
# CALENDARIOS, COBROS Y PANEL DE CONTROL HÍBRIDO
# ==========================================
elif opcion_menu == "🏪 Por Tienda & Dias" and not df.empty:
    st.title("🏪 Rendimiento Por Tienda & Días")
    df_f = obtener_filtros("td")
    st.subheader("📅 Distribución de Valor Enviado por Tienda y Día del Mes")
    df_pivot = df_f.pivot_table(index='NOMBRE TIENDA', columns='NODIA', values='VALOR-ENVIADO', aggfunc='sum').fillna(0)
    fig_hm = px.imshow(df_pivot, labels=dict(x="Día del Mes", y="Tienda", color="Monto (Q)"), x=df_pivot.columns, y=df_pivot.index, color_continuous_scale='Blues')
    fig_hm.update_layout(height=600)
    st.plotly_chart(fig_hm, use_container_width=True)

elif opcion_menu == "💳 Cobros" and not df.empty:
    st.title("💳 Cobros")
    st.info("Próximamente: Gráfica comparativa de Facturado vs Cobro.")

elif opcion_menu == "📥 Actualizar e Internet (GitHub)":
    st.markdown("## 📥 Panel de Control de Carga Híbrido")
    est_txt = "No hay sincronizaciones previas registradas."
    if os.path.exists("planta_auditoria.txt"):
        try:
            with open("planta_auditoria.txt", "r", encoding="utf-8") as f: est_txt = f.read()
        except: pass
    st.info(f"📋 **Estatus del ERP:** {est_txt}")
    
    col_m, col_n = st.columns(2)
    with col_m:
        st.markdown("### 💻 Carga manual desde PC")
        arch_sub = st.file_uploader("Upload", type=["txt"])
        if arch_sub is not None:
            try:
                df_txt = pd.read_csv(arch_sub, sep="\t", encoding="latin1")
                df_txt['FECHA'] = pd.to_datetime(df_txt['FECHA'], errors='coerce')
                if 'DOCUMENTO' in df_txt.columns: df_txt['DOCUMENTO'] = df_txt['DOCUMENTO'].astype(str).str.strip()
                for c in ['AÑO', 'DIA', 'NODIA']:
                    if c in df_txt.columns: df_txt[c] = pd.to_numeric(df_txt[c], errors='coerce').fillna(0).astype(int)
                for c in ['NOMBRE TIENDA', 'MES', 'FAMILIA', 'GRUPO', 'DESCRIPCION']:
                    if c in df_txt.columns: df_txt[c] = df_txt[c].astype(str).fillna("No Especificado").str.strip()
                for c in ['VALOR-ENVIADO', 'COSTO', 'VALOR', 'CANTIDAD-ENV', 'CANTIDAD-REQ']:
                    if c in df_txt.columns: df_txt[c] = pd.to_numeric(df_txt[c], errors='coerce').fillna(0)
                df_txt['RETORNO-NETO'] = df_txt['VALOR-ENVIADO'] - df_txt['COSTO']
                df_txt.to_parquet("planta_historico.parquet", index=False)
                f_str = pd.Timestamp.now().strftime("%d/%m/%Y %H:%M")
                msg = f"Última sincronización exitosa el {f_str} usando el origen '{arch_sub.name}'."
                with open("planta_auditoria.txt", "w", encoding="utf-8") as f: f.write(msg)
                st.success("✅ Archivo convertido a Parquet y auditoría registrada localmente. ¡Dale F5!")
                st.balloons()
            except Exception as ex: st.error(f"Error en estructura: {ex}")
    
    with col_n: # Usamos col_n que es la columna de tu layout de planta
        st.markdown("### ☁️ Inyección local y Envío a GitHub")
    if st.button("🔄 Procesar DespBoard y Subir a GitHub", type="primary", use_container_width=True):
        with st.spinner("Sincronizando matriz de datos interna de forma automática..."):
            try:
                # 1. Definir los nombres de archivos para el proyecto de Planta
                archivo_maestro_local = "DespBoard.txt"
                archivo_historico_parquet = "planta_historico.parquet"
                archivo_auditoria = "planta_auditoria.txt"
                
                # Si no está en la raíz, lo busca en la carpeta descargas del usuario de Windows
                if not os.path.exists(archivo_maestro_local):
                    ruta_usuario_win = os.path.expanduser("~")
                    archivo_maestro_local = os.path.join(ruta_usuario_win, "Downloads", "DespBoard.txt")
                
                if os.path.exists(archivo_maestro_local):
                    # 2. Cargar el archivo de texto plano tabulado
                    df_nuevo = pd.read_csv(archivo_maestro_local, sep="\t", encoding='latin1', low_memory=False, on_bad_lines='skip')
                    
                    # 3. Homologación y tipado de datos estricto de Planta (idéntico a tu motor de carga)
                    df_nuevo['FECHA'] = pd.to_datetime(df_nuevo['FECHA'], errors='coerce')
                    df_nuevo['AÑO'] = pd.to_numeric(df_nuevo['AÑO'], errors='coerce').fillna(0).astype(int)
                    df_nuevo['DIA'] = pd.to_numeric(df_nuevo['DIA'], errors='coerce').fillna(0).astype(int)
                    df_nuevo['NODIA'] = pd.to_numeric(df_nuevo['NODIA'], errors='coerce').fillna(0).astype(int)
                    
                    if 'DOCUMENTO' in df_nuevo.columns: 
                        df_nuevo['DOCUMENTO'] = df_nuevo['DOCUMENTO'].astype(str).str.strip()
                    
                    for col in ['NOMBRE TIENDA', 'MES', 'FAMILIA', 'GRUPO', 'DESCRIPCION']:
                        if col in df_nuevo.columns: 
                            df_nuevo[col] = df_nuevo[col].astype(str).fillna("No Especificado").str.strip()
                    
                    for col in ['VALOR-ENVIADO', 'COSTO', 'VALOR', 'CANTIDAD-ENV', 'CANTIDAD-REQ']:
                        if col in df_nuevo.columns: 
                            df_nuevo[col] = pd.to_numeric(df_nuevo[col], errors='coerce').fillna(0)
                    
                    df_nuevo['RETORNO-NETO'] = df_nuevo['VALOR-ENVIADO'] - df_nuevo['COSTO']
                    
                    # 4. Guardar localmente en formato Parquet optimizado
                    df_nuevo.to_parquet(archivo_historico_parquet, index=False)
                    
                    # Crear archivo de auditoría local
                    f_str = pd.Timestamp.now().strftime('%d/%m/%Y %H:%M')
                    msg = f"Sincronización en la Nube exitosa el {f_str} desde GitHub Principal."
                    with open(archivo_auditoria, "w", encoding="utf-8") as f: 
                        f.write(msg)
                    
                    st.success(f"¡Matriz '{archivo_maestro_local}' procesada con éxito ({len(df_nuevo):,} filas)!")
                    
                    # 5. --- MOTOR DE AUTOMATIZACIÓN DE GITHUB EN LÍNEA ---
                    import subprocess
                    st.info("🚀 Iniciando despliegue automático a GitHub...")
                    
                    # Comandos de Git adaptados a los archivos de Planta
                    comandos_git = [
                        ["git", "add", archivo_historico_parquet, archivo_auditoria],
                        ["git", "commit", "-m", f"Inyeccion automatica planta_historico.parquet - {f_str}"],
                        ["git", "push", "origin", "main"]
                    ]
                    
                    error_detectado = False
                    for cmd in comandos_git:
                        resultado = subprocess.run(cmd, capture_output=True, text=True, shell=True)
                        if resultado.returncode != 0 and "nothing to commit" not in resultado.stderr.lower():
                            st.error(f"Error en comando {' '.join(cmd)}: {resultado.stderr}")
                            error_detectado = True
                            break
                    
                    if not error_detectado:
                        st.success("¡Repositorio de GitHub actualizado con la nueva base transaccional de Planta!")
                    
                    # Limpiar caché de la app para que lea inmediatamente el nuevo Parquet
                    st.cache_data.clear()
                    st.balloons()
                    st.rerun()
                else:
                    st.error("❌ No se detectó el archivo 'DespBoard.txt' en la carpeta del script ni en Descargas.")
            except Exception as e: 
                st.error(f"Error en la operación: {str(e)}")

















            


