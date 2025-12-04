"""
🚗 CarAnalytics - Análise de Carros Usados
Interface com Sidebar, Tendências e Tracking de Vendas
"""
import streamlit as st
import pandas as pd
import numpy as np
import os
import json
from datetime import datetime, timedelta
from collections import defaultdict

# ============================================
# CONFIGURAÇÃO
# ============================================
st.set_page_config(
    page_title="CarAnalytics",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Botão para mostrar sidebar
st.markdown("""
<style>
    /* Forçar sidebar visível */
    section[data-testid="stSidebar"] {
        display: block !important;
    }
    
</style>
""", unsafe_allow_html=True)

# CSS Tema Profissional com Alto Contraste
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
    
    /* Reset e Base */
    * { 
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important; 
    }
    
    /* Fundo */
    .main { background: #fafbfc; }
    .stApp { background: #fafbfc; }
    
    /* Esconder elementos */
    #MainMenu, footer, header { visibility: hidden; }
    
    /* Sidebar - Fixa e Elegante */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1f36 0%, #0f1419 100%) !important;
        display: block !important;
        visibility: visible !important;
        min-width: 280px !important;
        box-shadow: 2px 0 12px rgba(0,0,0,0.1);
    }
    
    section[data-testid="stSidebar"] .block-container {
        padding-top: 2rem;
        padding-left: 1.5rem;
        padding-right: 1.5rem;
    }
    
    /* Logo/Título na sidebar */
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2 {
        color: #ffffff !important;
        font-weight: 700 !important;
        margin-bottom: 0.5rem;
        font-size: 1.5rem !important;
    }
    
    section[data-testid="stSidebar"] .stCaption {
        color: #94a3b8 !important;
        font-size: 0.85rem;
        margin-bottom: 2rem;
    }
    
    /* Radio buttons - Menu items elegantes */
    section[data-testid="stSidebar"] .stRadio {
        margin-top: 1rem;
    }
    
    section[data-testid="stSidebar"] .stRadio > div {
        background: transparent !important;
        padding: 0 !important;
        gap: 0.5rem;
    }
    
    section[data-testid="stSidebar"] .stRadio label {
        color: #cbd5e1 !important;
        font-weight: 500 !important;
        font-size: 0.95rem !important;
        padding: 12px 16px !important;
        border-radius: 10px !important;
        transition: all 0.2s ease !important;
        cursor: pointer !important;
        display: flex !important;
        align-items: center !important;
        margin: 4px 0 !important;
    }
    
    section[data-testid="stSidebar"] .stRadio label:hover {
        background: rgba(255,255,255,0.08) !important;
        color: #ffffff !important;
    }
    
    section[data-testid="stSidebar"] .stRadio input[type="radio"]:checked + label {
        background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%) !important;
        color: #ffffff !important;
        font-weight: 600 !important;
        box-shadow: 0 2px 8px rgba(37, 99, 235, 0.3);
    }
    
    /* Métricas na sidebar */
    section[data-testid="stSidebar"] [data-testid="stMetricValue"] {
        color: #ffffff !important;
        font-weight: 700 !important;
        font-size: 1.5rem !important;
    }
    
    section[data-testid="stSidebar"] [data-testid="stMetricLabel"] {
        color: #94a3b8 !important;
        font-weight: 500 !important;
    }
    
    /* Divisor elegante */
    section[data-testid="stSidebar"] hr {
        border: none;
        height: 1px;
        background: rgba(255,255,255,0.1);
        margin: 1.5rem 0;
    }
    
    /* Separador de secção */
    section[data-testid="stSidebar"] h3 {
        color: #94a3b8 !important;
        font-size: 0.75rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-top: 2rem;
        margin-bottom: 0.75rem;
    }
    
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] .stMarkdown {
        color: #ffffff !important;
    }
    
    section[data-testid="stSidebar"] .stCaption,
    section[data-testid="stSidebar"] small {
        color: #a0aec0 !important;
    }
    
    section[data-testid="stSidebar"] [data-testid="stMetricValue"] {
        color: #ffffff !important;
    }
    
    section[data-testid="stSidebar"] [data-testid="stMetricLabel"] {
        color: #a0aec0 !important;
    }
    
    /* Títulos principais - Alto contraste */
    h1 { 
        color: #1a1f36 !important; 
        font-weight: 700 !important; 
        font-size: 2rem !important;
    }
    
    h2 { 
        color: #1a1f36 !important; 
        font-weight: 600 !important;
        font-size: 1.5rem !important;
    }
    
    h3 { 
        color: #2d3748 !important; 
        font-weight: 600 !important;
        font-size: 1.25rem !important;
    }
    
    /* Texto normal */
    p, span, div, label {
        color: #2d3748 !important;
    }
    
    /* Labels dos inputs */
    .stSelectbox label,
    .stNumberInput label,
    .stTextInput label,
    .stSlider label,
    .stCheckbox label,
    .stRadio label,
    .stMultiSelect label {
        color: #1a1f36 !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
    }
    
    /* Cards */
    .metric-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #1a1f36;
    }
    
    .metric-label {
        font-size: 0.85rem;
        color: #64748b;
        font-weight: 500;
        margin-top: 0.5rem;
    }
    
    /* Cores de destaque - mais vibrantes */
    .text-blue { color: #2563eb !important; }
    .text-green { color: #059669 !important; }
    .text-orange { color: #d97706 !important; }
    .text-red { color: #dc2626 !important; }
    
    .bg-blue { background: #2563eb; color: white; }
    .bg-green { background: #059669; color: white; }
    .bg-light { background: #f8fafc; }
    
    /* Selectbox styling */
    .stSelectbox > div > div {
        background: #ffffff !important;
        border: 2px solid #e2e8f0 !important;
        border-radius: 8px !important;
        color: #1a1f36 !important;
    }
    
    .stSelectbox > div > div:hover {
        border-color: #2563eb !important;
    }
    
    /* Botões */
    .stButton > button {
        background: #2563eb !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.6rem 1.5rem !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
    }
    
    .stButton > button:hover {
        background: #1d4ed8 !important;
    }
    
    /* Inputs */
    .stNumberInput > div > div > input,
    .stTextInput > div > div > input {
        border: 2px solid #e2e8f0 !important;
        border-radius: 8px !important;
        color: #1a1f36 !important;
        background: #ffffff !important;
    }
    
    /* DataFrames */
    .stDataFrame { 
        border-radius: 8px; 
        border: 1px solid #e2e8f0;
    }
    
    /* Dividers */
    hr { 
        border: none; 
        height: 1px; 
        background: #e2e8f0; 
        margin: 2rem 0; 
    }
    
    /* Info boxes */
    .info-box {
        background: #eff6ff;
        border-left: 4px solid #2563eb;
        padding: 1rem 1.25rem;
        border-radius: 0 8px 8px 0;
        margin: 1rem 0;
        color: #1e40af !important;
    }
    
    .info-box strong {
        color: #1e40af !important;
    }
    
    .warning-box {
        background: #fef3c7;
        border-left: 4px solid #d97706;
        padding: 1rem 1.25rem;
        border-radius: 0 8px 8px 0;
        color: #92400e !important;
    }
    
    .warning-box strong {
        color: #92400e !important;
    }
    
    .success-box {
        background: #d1fae5;
        border-left: 4px solid #059669;
        padding: 1rem 1.25rem;
        border-radius: 0 8px 8px 0;
        color: #065f46 !important;
    }
    
    .success-box strong {
        color: #065f46 !important;
    }
    
    /* Price card */
    .price-card {
        background: linear-gradient(135deg, #059669 0%, #047857 100%);
        color: white;
        padding: 2rem;
        border-radius: 16px;
        text-align: center;
        box-shadow: 0 4px 12px rgba(5, 150, 105, 0.3);
    }
    
    .price-card .value {
        font-size: 3rem;
        font-weight: 700;
    }
    
    /* Version item */
    .version-item {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        padding: 14px 18px;
        border-radius: 10px;
        margin: 8px 0;
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: 0 1px 2px rgba(0,0,0,0.04);
    }
    
    .version-item strong {
        color: #1a1f36 !important;
    }
    
    .version-item small {
        color: #64748b !important;
    }
    
    /* Sold badge */
    .sold-badge {
        background: #dc2626;
        color: white;
        padding: 4px 10px;
        border-radius: 4px;
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .price-down {
        color: #059669 !important;
        font-weight: 700;
    }
    
    .price-up {
        color: #dc2626 !important;
        font-weight: 700;
    }
    
    /* Streamlit info/warning/success */
    .stAlert {
        border-radius: 8px;
    }
    
    /* Radio buttons na sidebar */
    section[data-testid="stSidebar"] .stRadio > div {
        background: rgba(255,255,255,0.05);
        border-radius: 8px;
        padding: 8px;
    }
    
    section[data-testid="stSidebar"] .stRadio label {
        color: #ffffff !important;
    }
    
    /* Metrics */
    [data-testid="stMetricValue"] {
        color: #1a1f36 !important;
        font-weight: 700 !important;
    }
    
    [data-testid="stMetricLabel"] {
        color: #64748b !important;
        font-weight: 500 !important;
    }
    
    /* Caption */
    .stCaption {
        color: #64748b !important;
    }
</style>
""", unsafe_allow_html=True)


# ============================================
# FICHEIROS DE DADOS
# ============================================
DATA_FILE = "dados_carros.json"
HISTORY_FILE = "historico_carros.json"
SCRAPE_LOG_FILE = "scrape_log.json"


def load_market_data():
    """Carrega dados do mercado."""
    all_data = []
    
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            all_data = json.load(f)
    
    # Carregar CSVs
    for csv_file, fonte in [("matrizauto_usados.csv", "Matrizauto"), ("sobarroso_usados.csv", "Só Barroso")]:
        if os.path.exists(csv_file):
            try:
                df = pd.read_csv(csv_file, encoding="utf-8-sig")
                df["fonte"] = fonte
                existing_urls = {d.get("url") for d in all_data}
                for r in df.to_dict("records"):
                    if r.get("url") not in existing_urls:
                        all_data.append(r)
            except Exception:
                pass
    
    return all_data


def save_market_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_history():
    """Carrega histórico de preços."""
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_history(history):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)


def load_scrape_log():
    """Carrega log de scrapings."""
    if os.path.exists(SCRAPE_LOG_FILE):
        with open(SCRAPE_LOG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_scrape_log(log):
    with open(SCRAPE_LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)


def extract_car_id(url):
    """Extrai ID único do carro do URL."""
    if not url:
        return None
    # Matrizauto: .../109285/
    # Só Barroso: .../1553431
    import re
    match = re.search(r'/(\d{5,})/?$', str(url))
    return match.group(1) if match else None


def extract_version_from_url(url):
    """Extrai versão do URL (Matrizauto)."""
    if not url:
        return None
    from urllib.parse import urlparse
    path = urlparse(url).path
    parts = [p for p in path.split("/") if p]
    # URL: /pt/carro-usado/marca/modelo/versao/id
    if len(parts) >= 5:
        versao = parts[-2]  # Penúltimo é a versão
        return versao.replace("-", " ").title()
    return None


def update_history(current_data):
    """Atualiza histórico com dados atuais e deteta vendidos."""
    history = load_history()
    today = datetime.now().strftime("%Y-%m-%d")
    
    current_ids = set()
    vendidos = []
    price_changes = []
    
    for car in current_data:
        car_id = extract_car_id(car.get("url"))
        if not car_id:
            continue
        
        current_ids.add(car_id)
        preco = car.get("preco")
        
        if car_id not in history:
            # Novo carro
            history[car_id] = {
                "url": car.get("url"),
                "titulo": car.get("titulo") or car.get("versao_completa"),
                "marca": car.get("marca"),
                "modelo": car.get("modelo"),
                "precos": [{
                    "data": today,
                    "preco": preco
                }],
                "primeiro_visto": today,
                "ultimo_visto": today,
                "vendido": False
            }
        else:
            # Atualizar carro existente
            history[car_id]["ultimo_visto"] = today
            history[car_id]["vendido"] = False
            
            # Verificar mudança de preço
            ultimo_preco = history[car_id]["precos"][-1]["preco"] if history[car_id]["precos"] else None
            
            if preco and ultimo_preco and preco != ultimo_preco:
                history[car_id]["precos"].append({
                    "data": today,
                    "preco": preco
                })
                price_changes.append({
                    "car_id": car_id,
                    "titulo": history[car_id].get("titulo"),
                    "preco_anterior": ultimo_preco,
                    "preco_atual": preco,
                    "diferenca": preco - ultimo_preco
                })
    
    # Detetar vendidos (não apareceram neste scraping)
    for car_id, car_data in history.items():
        if car_id not in current_ids and not car_data.get("vendido"):
            # Verificar se já não aparece há mais de 1 dia
            ultimo_visto = car_data.get("ultimo_visto", "")
            if ultimo_visto and ultimo_visto < today:
                car_data["vendido"] = True
                car_data["data_vendido"] = today
                vendidos.append({
                    "car_id": car_id,
                    "titulo": car_data.get("titulo"),
                    "marca": car_data.get("marca"),
                    "modelo": car_data.get("modelo"),
                    "url": car_data.get("url"),
                    "ultimo_preco": car_data["precos"][-1]["preco"] if car_data["precos"] else None
                })
    
    save_history(history)
    
    return vendidos, price_changes


def create_df(data):
    """Converte para DataFrame."""
    if not data:
        return pd.DataFrame()
    
    df = pd.DataFrame(data)
    
    # Tipos
    for col in ["preco", "preco_original", "preco_desconto", "preco_campanha", "mensalidade", "ano"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    
    if "kms" in df.columns:
        df["kms"] = df["kms"].astype(str).str.replace(".", "").str.replace(",", "")
        df["kms"] = pd.to_numeric(df["kms"], errors="coerce")
    
    # Versão completa
    if "versao_completa" not in df.columns:
        df["versao_completa"] = df.apply(
            lambda r: r.get("versao") or r.get("titulo") or f"{r.get('marca', '')} {r.get('modelo', '')}",
            axis=1
        )
    
    # Versão do URL
    if "versao_url" not in df.columns and "url" in df.columns:
        df["versao_url"] = df["url"].apply(extract_version_from_url)
    
    # ID do carro
    if "car_id" not in df.columns and "url" in df.columns:
        df["car_id"] = df["url"].apply(extract_car_id)
    
    return df


# ============================================
# CARREGAR DADOS
# ============================================
market_data = load_market_data()
df = create_df(market_data)
history = load_history()


# ============================================
# SIDEBAR FIXA E ELEGANTE
# ============================================
with st.sidebar:
    # Logo/Header
    st.markdown("""
    <div style="margin-bottom: 2rem;">
        <h1 style="color: #ffffff; font-size: 1.75rem; font-weight: 700; margin-bottom: 0.25rem;">
            🚗 CarAnalytics
        </h1>
        <p style="color: #94a3b8; font-size: 0.85rem; margin: 0;">
            Análise Inteligente de Carros Usados
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Menu Principal com Ícones Elegantes
    st.markdown("### Navegação")
    pagina = st.radio(
        "Menu",
        [
            "📊 Estratégia de Mercado",
            "💰 Avaliar Carros",
            "🔍 Explorar Dados",
            "📈 Tendências",
            "🏷️ Carros Vendidos",
            "⬇️ Atualizar Dados"
        ],
        label_visibility="collapsed"
    )
    
    # Adicionar estilo aos ícones do menu
    st.markdown("""
    <style>
        /* Melhorar apresentação dos ícones no menu */
        section[data-testid="stSidebar"] .stRadio label {
            font-size: 1rem !important;
            letter-spacing: 0.3px;
        }
        
        /* Espaçamento melhor entre itens */
        section[data-testid="stSidebar"] .stRadio > div > label {
            margin-bottom: 2px !important;
        }
    </style>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Estatísticas Rápidas
    st.markdown("### Estatísticas")
    
    col_s1, col_s2 = st.columns(2)
    with col_s1:
        st.metric("Total", f"{len(df):,}")
    with col_s2:
        n_marcas = df["marca"].nunique() if "marca" in df.columns else 0
        st.metric("Marcas", n_marcas)
    
    # Por fonte
    if "fonte" in df.columns and len(df) > 0:
        st.markdown("**Por Fonte:**")
        for fonte in sorted(df["fonte"].unique()):
            count = len(df[df["fonte"] == fonte])
            pct = (count / len(df)) * 100
            st.markdown(f"""
            <div style="display: flex; justify-content: space-between; align-items: center; 
                        padding: 6px 0; color: #cbd5e1; font-size: 0.85rem;">
                <span>{fonte}</span>
                <span style="font-weight: 600;">{count:,} ({pct:.0f}%)</span>
            </div>
            """, unsafe_allow_html=True)
    
    # Tracking
    vendidos_count = sum(1 for h in history.values() if h.get("vendido"))
    if vendidos_count > 0:
        st.markdown("---")
        st.metric("🏷️ Vendidos", vendidos_count, help="Carros detetados como vendidos")
    
    # Footer
    st.markdown("---")
    st.markdown(f"""
    <div style="text-align: center; color: #64748b; font-size: 0.75rem; padding-top: 1rem;">
        <div>Última atualização</div>
        <div style="font-weight: 600; margin-top: 4px;">
            {datetime.now().strftime('%d/%m/%Y %H:%M')}
        </div>
    </div>
    """, unsafe_allow_html=True)


# ============================================
# PÁGINA: ESTRATÉGIA DE MERCADO
# ============================================
if pagina == "📊 Estratégia de Mercado":
    st.markdown("# 📊 Estratégia de Mercado")
    
    if df.empty:
        st.warning("Sem dados. Vá a 'Atualizar Dados' para fazer scraping.")
    else:
        # Filtros
        st.markdown("### 🎯 Selecionar Veículo")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            marcas = [""] + sorted(df["marca"].dropna().unique().tolist())
            marca_sel = st.selectbox("Marca", marcas, format_func=lambda x: "Selecionar..." if x == "" else x)
        
        df_marca = df[df["marca"] == marca_sel] if marca_sel else df
        
        with col2:
            modelos = [""] + sorted(df_marca["modelo"].dropna().unique().tolist())
            modelo_sel = st.selectbox("Modelo", modelos, format_func=lambda x: "Selecionar..." if x == "" else x)
        
        df_modelo = df_marca[df_marca["modelo"] == modelo_sel] if modelo_sel else df_marca
        
        with col3:
            # Versões extraídas do URL
            versoes = ["Todas"]
            if "versao_url" in df_modelo.columns:
                versoes += sorted(df_modelo["versao_url"].dropna().unique().tolist())
            versao_sel = st.selectbox("Versão", versoes)
        
        with col4:
            caixa_sel = st.selectbox("Caixa", ["Todas", "Manual", "Automática"])
        
        # Aplicar filtros
        if marca_sel and modelo_sel:
            df_filtrado = df_modelo.copy()
            
            if versao_sel != "Todas" and "versao_url" in df_filtrado.columns:
                df_filtrado = df_filtrado[df_filtrado["versao_url"] == versao_sel]
            
            if caixa_sel != "Todas" and "caixa" in df_filtrado.columns:
                df_filtrado = df_filtrado[df_filtrado["caixa"].str.contains(caixa_sel, case=False, na=False)]
            
            if len(df_filtrado) > 0:
                st.markdown("---")
                
                # MÉTRICAS
                m1, m2, m3, m4 = st.columns(4)
                
                with m1:
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-value text-blue">{len(df_filtrado)}</div>
                        <div class="metric-label">No Mercado</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                with m2:
                    preco_medio = df_filtrado["preco"].dropna().mean()
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-value text-green">€{preco_medio:,.0f}</div>
                        <div class="metric-label">Preço Médio</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                with m3:
                    p_min = df_filtrado["preco"].dropna().min()
                    p_max = df_filtrado["preco"].dropna().max()
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-value" style="font-size:1.2rem">€{p_min:,.0f} - €{p_max:,.0f}</div>
                        <div class="metric-label">Faixa Preços</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                with m4:
                    kms_medio = df_filtrado["kms"].dropna().mean()
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-value text-orange">{kms_medio:,.0f}</div>
                        <div class="metric-label">Kms Médio</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                st.markdown("---")
                
                # VERSÕES E DISTRIBUIÇÕES
                col_v, col_d = st.columns(2)
                
                with col_v:
                    st.markdown("### 🏷️ Versões Disponíveis")
                    
                    if "versao_url" in df_filtrado.columns:
                        versoes_count = df_filtrado["versao_url"].value_counts().head(10)
                        
                        for versao, count in versoes_count.items():
                            if pd.notna(versao):
                                preco_v = df_filtrado[df_filtrado["versao_url"] == versao]["preco"].mean()
                                st.markdown(f"""
                                <div class="version-item">
                                    <div>
                                        <strong>{versao}</strong><br>
                                        <small style="color:#6c757d">{count} anúncios</small>
                                    </div>
                                    <div style="text-align:right">
                                        <strong class="text-green">€{preco_v:,.0f}</strong>
                                    </div>
                                </div>
                                """, unsafe_allow_html=True)
                
                with col_d:
                    st.markdown("### 📅 Por Ano")
                    if "ano" in df_filtrado.columns:
                        anos = df_filtrado["ano"].dropna().value_counts().sort_index()
                        st.bar_chart(anos, color="#0d6efd")
                    
                    st.markdown("### 🛣️ Faixas de Kms")
                    if "kms" in df_filtrado.columns:
                        bins = [0, 20000, 40000, 60000, 80000, 100000, 150000, 500000]
                        labels = ["0-20k", "20-40k", "40-60k", "60-80k", "80-100k", "100-150k", "150k+"]
                        df_filtrado["faixa_kms"] = pd.cut(df_filtrado["kms"], bins=bins, labels=labels)
                        st.bar_chart(df_filtrado["faixa_kms"].value_counts().sort_index(), color="#198754")
                
                st.markdown("---")
                
                # CALCULADORA
                st.markdown("### 💰 Calcular Preço do Meu Carro")
                
                c1, c2, c3, c4 = st.columns(4)
                
                with c1:
                    meu_ano = st.number_input("Ano", 2010, 2025, 
                                              int(df_filtrado["ano"].median()) if df_filtrado["ano"].notna().any() else 2020)
                with c2:
                    meus_kms = st.number_input("Quilómetros", 0, 300000, 50000, step=5000)
                with c3:
                    minha_caixa = st.selectbox("Caixa", ["Manual", "Automática"], key="calc_caixa")
                with c4:
                    minha_versao = st.selectbox("Versão (opcional)", ["Qualquer"] + versoes[1:], key="calc_versao")
                
                if st.button("🔍 Calcular Preço", type="primary"):
                    similares = df_filtrado.copy()
                    
                    # Filtrar
                    similares = similares[(similares["ano"] >= meu_ano - 2) & (similares["ano"] <= meu_ano + 2)]
                    similares = similares[(similares["kms"] >= meus_kms * 0.7) & (similares["kms"] <= meus_kms * 1.3)]
                    
                    if "caixa" in similares.columns:
                        similares = similares[similares["caixa"].str.contains(minha_caixa, case=False, na=True)]
                    
                    if minha_versao != "Qualquer" and "versao_url" in similares.columns:
                        similares = similares[similares["versao_url"] == minha_versao]
                    
                    if len(similares) >= 3:
                        precos = similares["preco"].dropna()
                        preco_mediano = precos.median()
                        
                        # Ajuste por kms
                        kms_media = similares["kms"].mean()
                        ajuste = -(meus_kms - kms_media) * 0.04
                        preco_sugerido = preco_mediano + ajuste
                        
                        st.markdown("---")
                        
                        col_p1, col_p2, col_p3 = st.columns([1, 2, 1])
                        with col_p2:
                            st.markdown(f"""
                            <div class="price-card">
                                <div style="font-size:0.9rem;opacity:0.9">Preço Sugerido</div>
                                <div class="value">€{preco_sugerido:,.0f}</div>
                                <div style="font-size:0.85rem;margin-top:10px">
                                    Faixa: €{precos.quantile(0.25):,.0f} - €{precos.quantile(0.75):,.0f}
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                        
                        st.markdown("")
                        
                        d1, d2, d3 = st.columns(3)
                        d1.metric("Carros analisados", len(similares))
                        d2.metric("Ajuste por kms", f"€{ajuste:+,.0f}")
                        d3.metric("Preço mediano", f"€{preco_mediano:,.0f}")
                        
                        # Lista
                        st.markdown("#### 🚗 Carros Similares")
                        cols = ["fonte", "versao_url", "ano", "kms", "caixa", 
                               "preco_original", "preco_desconto", "preco", "mensalidade", "url"]
                        cols = [c for c in cols if c in similares.columns]
                        st.dataframe(similares[cols].head(15), use_container_width=True, hide_index=True,
                                     column_config={
                                         "preco": st.column_config.NumberColumn("Preço Final", format="€%.0f"),
                                         "preco_original": st.column_config.NumberColumn("Preço Original", format="€%.0f"),
                                         "preco_desconto": st.column_config.NumberColumn("Com Desconto", format="€%.0f"),
                                         "mensalidade": st.column_config.NumberColumn("Mensalidade", format="€%.0f"),
                                         "url": st.column_config.LinkColumn("Ver")
                                     })
                    else:
                        st.warning(f"Apenas {len(similares)} carros similares. Mínimo: 3")
            else:
                st.info("Nenhum carro com esses filtros.")
        else:
            # Estado inicial
            st.markdown("---")
            st.info("👆 Selecione uma marca e modelo para começar a análise.")
            
            c1, c2, c3 = st.columns(3)
            c1.metric("Total de Carros", f"{len(df):,}")
            c2.metric("Marcas", df["marca"].nunique() if "marca" in df.columns else 0)
            c3.metric("Fontes", df["fonte"].nunique() if "fonte" in df.columns else 0)


# ============================================
# PÁGINA: AVALIAR CARROS
# ============================================
elif pagina == "💰 Avaliar Carros":
    st.markdown("# 💰 Avaliar Carros")
    st.caption("Obtenha estimativas de preço para os seus carros")
    
    if df.empty:
        st.warning("Sem dados de mercado. Vá a 'Atualizar Dados' primeiro.")
    else:
        tab_single, tab_batch = st.tabs(["🚗 Avaliar Um Carro", "📋 Avaliar em Lote (Excel)"])
        
        # ====== TAB: AVALIAR UM CARRO ======
        with tab_single:
            st.markdown("### Dados do Veículo")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Marca
                marcas_disp = sorted(df["marca"].dropna().unique().tolist())
                av_marca = st.selectbox("Marca *", [""] + marcas_disp, key="av_marca",
                                        format_func=lambda x: "Selecionar marca..." if x == "" else x)
                
                # Modelo (filtrado por marca)
                if av_marca:
                    modelos_disp = sorted(df[df["marca"] == av_marca]["modelo"].dropna().unique().tolist())
                else:
                    modelos_disp = sorted(df["modelo"].dropna().unique().tolist())
                av_modelo = st.selectbox("Modelo *", [""] + modelos_disp, key="av_modelo",
                                         format_func=lambda x: "Selecionar modelo..." if x == "" else x)
                
                # Versão (opcional)
                if av_marca and av_modelo:
                    df_temp = df[(df["marca"] == av_marca) & (df["modelo"] == av_modelo)]
                    versoes_disp = ["Qualquer"] + sorted(df_temp["versao_url"].dropna().unique().tolist())
                else:
                    versoes_disp = ["Qualquer"]
                av_versao = st.selectbox("Versão (opcional)", versoes_disp, key="av_versao")
            
            with col2:
                av_ano = st.number_input("Ano *", min_value=2005, max_value=2025, value=2020, key="av_ano")
                av_kms = st.number_input("Quilómetros *", min_value=0, max_value=400000, value=50000, step=5000, key="av_kms")
                av_caixa = st.selectbox("Caixa", ["Qualquer", "Manual", "Automática"], key="av_caixa")
            
            av_combustivel = st.selectbox("Combustível (opcional)", 
                                          ["Qualquer", "Gasolina", "Gasóleo", "Híbrido", "Elétrico"], 
                                          key="av_comb")
            
            if st.button("🔍 Obter Estimativa de Preço", type="primary", key="btn_avaliar"):
                if not av_marca or not av_modelo:
                    st.error("Por favor selecione marca e modelo.")
                else:
                    # Filtrar carros similares
                    similares = df.copy()
                    similares = similares[(similares["marca"].str.lower() == av_marca.lower()) & 
                                          (similares["modelo"].str.lower() == av_modelo.lower())]
                    
                    # Filtrar por ano (±2 anos)
                    similares = similares[(similares["ano"] >= av_ano - 2) & (similares["ano"] <= av_ano + 2)]
                    
                    # Filtrar por kms (±40%)
                    similares = similares[(similares["kms"] >= av_kms * 0.6) & (similares["kms"] <= av_kms * 1.4)]
                    
                    # Versão
                    if av_versao != "Qualquer" and "versao_url" in similares.columns:
                        similares_v = similares[similares["versao_url"] == av_versao]
                        if len(similares_v) >= 2:
                            similares = similares_v
                    
                    # Caixa
                    if av_caixa != "Qualquer" and "caixa" in similares.columns:
                        similares_c = similares[similares["caixa"].str.contains(av_caixa, case=False, na=False)]
                        if len(similares_c) >= 2:
                            similares = similares_c
                    
                    # Combustível
                    if av_combustivel != "Qualquer" and "combustivel" in similares.columns:
                        similares_f = similares[similares["combustivel"].str.contains(av_combustivel, case=False, na=False)]
                        if len(similares_f) >= 2:
                            similares = similares_f
                    
                    if len(similares) >= 3:
                        precos = similares["preco"].dropna()
                        preco_mediano = precos.median()
                        preco_medio = precos.mean()
                        
                        # Ajuste por kms
                        kms_media = similares["kms"].mean()
                        ajuste_kms = -(av_kms - kms_media) * 0.04
                        
                        # Ajuste por ano
                        ano_medio = similares["ano"].mean()
                        ajuste_ano = (av_ano - ano_medio) * 500  # €500 por ano
                        
                        preco_sugerido = preco_mediano + ajuste_kms + ajuste_ano
                        preco_min = precos.quantile(0.20)
                        preco_max = precos.quantile(0.80)
                        
                        st.markdown("---")
                        
                        # Resultado
                        col_r1, col_r2, col_r3 = st.columns([1, 2, 1])
                        with col_r2:
                            st.markdown(f"""
                            <div class="price-card">
                                <div style="font-size:1rem;opacity:0.9">💰 Preço Sugerido</div>
                                <div class="value">€{preco_sugerido:,.0f}</div>
                                <div style="font-size:0.9rem;margin-top:12px;opacity:0.9">
                                    Faixa recomendada: €{preco_min:,.0f} - €{preco_max:,.0f}
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                        
                        st.markdown("")
                        
                        # Detalhes
                        st.markdown("#### 📊 Análise Detalhada")
                        d1, d2, d3, d4 = st.columns(4)
                        d1.metric("Carros analisados", len(similares))
                        d2.metric("Ajuste Kms", f"€{ajuste_kms:+,.0f}")
                        d3.metric("Ajuste Ano", f"€{ajuste_ano:+,.0f}")
                        d4.metric("Preço Mediano Base", f"€{preco_mediano:,.0f}")
                        
                        # Carros similares
                        st.markdown("#### 🚗 Carros Usados na Análise")
                        cols_show = ["fonte", "versao_url", "ano", "kms", "combustivel", "caixa", 
                                   "preco_original", "preco_desconto", "preco", "mensalidade", "url"]
                        cols_show = [c for c in cols_show if c in similares.columns]
                        st.dataframe(similares[cols_show].sort_values("preco").head(20), 
                                     use_container_width=True, hide_index=True,
                                     column_config={
                                         "preco": st.column_config.NumberColumn("Preço Final", format="€%.0f"),
                                         "preco_original": st.column_config.NumberColumn("Preço Original", format="€%.0f"),
                                         "preco_desconto": st.column_config.NumberColumn("Com Desconto", format="€%.0f"),
                                         "mensalidade": st.column_config.NumberColumn("Mensalidade", format="€%.0f"),
                                         "url": st.column_config.LinkColumn("Ver"),
                                         "versao_url": "Versão"
                                     })
                    else:
                        st.warning(f"⚠️ Apenas {len(similares)} carros similares encontrados. Mínimo: 3")
                        st.info("💡 Tente alargar os critérios (ex: remover filtro de versão ou caixa)")
        
        # ====== TAB: AVALIAR EM LOTE ======
        with tab_batch:
            st.markdown("### 📋 Avaliar Múltiplos Carros via Excel/CSV")
            
            st.markdown("""
            <div class="info-box">
                <strong>Como funciona:</strong><br>
                1. Descarregue o template abaixo<br>
                2. Preencha com os seus carros<br>
                3. Faça upload do ficheiro<br>
                4. Receba um Excel com preços sugeridos
            </div>
            """, unsafe_allow_html=True)
            
            # Template
            template_data = {
                "marca": ["Renault", "Volkswagen", "Peugeot"],
                "modelo": ["Clio", "Golf", "208"],
                "ano": [2020, 2019, 2021],
                "kms": [45000, 80000, 30000],
                "combustivel": ["Gasolina", "Gasóleo", "Gasolina"],
                "caixa": ["Manual", "Automática", "Manual"]
            }
            df_template = pd.DataFrame(template_data)
            
            st.download_button(
                "📥 Descarregar Template",
                df_template.to_csv(index=False, encoding="utf-8-sig"),
                "template_carros.csv",
                "text/csv"
            )
            
            st.markdown("---")
            
            # Upload
            uploaded_file = st.file_uploader("📤 Carregar ficheiro (CSV ou Excel)", type=["csv", "xlsx"])
            
            if uploaded_file:
                try:
                    if uploaded_file.name.endswith(".xlsx"):
                        df_upload = pd.read_excel(uploaded_file)
                    else:
                        df_upload = pd.read_csv(uploaded_file, encoding="utf-8-sig")
                    
                    st.success(f"✅ Ficheiro carregado: {len(df_upload)} carros")
                    st.dataframe(df_upload.head(10), use_container_width=True, hide_index=True)
                    
                    if st.button("🔍 Calcular Preços", type="primary"):
                        resultados = []
                        progress = st.progress(0)
                        
                        for idx, row in df_upload.iterrows():
                            progress.progress((idx + 1) / len(df_upload))
                            
                            marca = str(row.get("marca", "")).strip()
                            modelo = str(row.get("modelo", "")).strip()
                            ano = int(row.get("ano", 2020))
                            kms = int(row.get("kms", 50000))
                            
                            resultado = {
                                "marca": marca,
                                "modelo": modelo,
                                "ano": ano,
                                "kms": kms,
                                "combustivel": row.get("combustivel", ""),
                                "caixa": row.get("caixa", ""),
                                "preco_sugerido": None,
                                "preco_min": None,
                                "preco_max": None,
                                "carros_analisados": 0,
                                "confianca": "Baixa"
                            }
                            
                            # Procurar similares
                            similares = df[
                                (df["marca"].str.lower() == marca.lower()) &
                                (df["modelo"].str.lower() == modelo.lower()) &
                                (df["ano"] >= ano - 2) & (df["ano"] <= ano + 2) &
                                (df["kms"] >= kms * 0.6) & (df["kms"] <= kms * 1.4)
                            ]
                            
                            if len(similares) >= 3:
                                precos = similares["preco"].dropna()
                                preco_mediano = precos.median()
                                
                                kms_media = similares["kms"].mean()
                                ajuste_kms = -(kms - kms_media) * 0.04
                                
                                ano_medio = similares["ano"].mean()
                                ajuste_ano = (ano - ano_medio) * 500
                                
                                preco_sugerido = preco_mediano + ajuste_kms + ajuste_ano
                                
                                resultado["preco_sugerido"] = round(preco_sugerido, 0)
                                resultado["preco_min"] = round(precos.quantile(0.20), 0)
                                resultado["preco_max"] = round(precos.quantile(0.80), 0)
                                resultado["carros_analisados"] = len(similares)
                                
                                if len(similares) >= 10:
                                    resultado["confianca"] = "Alta"
                                elif len(similares) >= 5:
                                    resultado["confianca"] = "Média"
                                else:
                                    resultado["confianca"] = "Baixa"
                            
                            resultados.append(resultado)
                        
                        progress.empty()
                        
                        # Mostrar resultados
                        df_resultado = pd.DataFrame(resultados)
                        
                        st.markdown("### 📊 Resultados")
                        
                        # Métricas
                        avaliados = df_resultado[df_resultado["preco_sugerido"].notna()]
                        c1, c2, c3 = st.columns(3)
                        c1.metric("Carros avaliados", f"{len(avaliados)}/{len(df_resultado)}")
                        if len(avaliados) > 0:
                            c2.metric("Valor Total Estimado", f"€{avaliados['preco_sugerido'].sum():,.0f}")
                            c3.metric("Preço Médio", f"€{avaliados['preco_sugerido'].mean():,.0f}")
                        
                        st.dataframe(df_resultado, use_container_width=True, hide_index=True,
                                     column_config={
                                         "preco_sugerido": st.column_config.NumberColumn("Preço Sugerido", format="€%.0f"),
                                         "preco_min": st.column_config.NumberColumn("Mín", format="€%.0f"),
                                         "preco_max": st.column_config.NumberColumn("Máx", format="€%.0f")
                                     })
                        
                        # Download Excel
                        st.download_button(
                            "📥 Descarregar Resultados (CSV)",
                            df_resultado.to_csv(index=False, encoding="utf-8-sig"),
                            f"avaliacoes_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                            "text/csv"
                        )
                        
                except Exception as e:
                    st.error(f"Erro ao processar ficheiro: {e}")


# ============================================
# PÁGINA: EXPLORAR DADOS
# ============================================
elif pagina == "🔍 Explorar Dados":
    st.markdown("# 🔍 Explorar Dados")
    
    if df.empty:
        st.warning("Sem dados.")
    else:
        # Filtros
        c1, c2, c3, c4, c5 = st.columns(5)
        
        with c1:
            fonte_f = st.selectbox("Fonte", ["Todas"] + sorted(df["fonte"].dropna().unique().tolist()))
        with c2:
            marca_f = st.selectbox("Marca", ["Todas"] + sorted(df["marca"].dropna().unique().tolist()), key="exp_marca")
        with c3:
            if "preco" in df.columns:
                preco_f = st.slider("Preço €", int(df["preco"].min()), int(df["preco"].max()), 
                                    (int(df["preco"].min()), int(df["preco"].max())))
        with c4:
            if "ano" in df.columns and df["ano"].notna().any():
                ano_f = st.slider("Ano", int(df["ano"].min()), int(df["ano"].max()),
                                  (int(df["ano"].min()), int(df["ano"].max())))
        with c5:
            versao_f = st.text_input("Versão (texto)", placeholder="Ex: TSI, GT...")
        
        # Aplicar
        df_exp = df.copy()
        if fonte_f != "Todas":
            df_exp = df_exp[df_exp["fonte"] == fonte_f]
        if marca_f != "Todas":
            df_exp = df_exp[df_exp["marca"] == marca_f]
        if "preco" in df.columns:
            df_exp = df_exp[(df_exp["preco"] >= preco_f[0]) & (df_exp["preco"] <= preco_f[1])]
        if "ano" in df.columns:
            df_exp = df_exp[(df_exp["ano"] >= ano_f[0]) & (df_exp["ano"] <= ano_f[1])]
        if versao_f:
            df_exp = df_exp[df_exp["versao_url"].str.contains(versao_f, case=False, na=False) |
                           df_exp["versao_completa"].str.contains(versao_f, case=False, na=False)]
        
        # Ordenar
        ordem = st.selectbox("Ordenar", ["Preço ↑", "Preço ↓", "Ano ↓", "Kms ↑"])
        ordem_map = {"Preço ↑": ("preco", True), "Preço ↓": ("preco", False),
                     "Ano ↓": ("ano", False), "Kms ↑": ("kms", True)}
        col_ord, asc = ordem_map[ordem]
        if col_ord in df_exp.columns:
            df_exp = df_exp.sort_values(col_ord, ascending=asc, na_position="last")
        
        st.markdown(f"**{len(df_exp):,}** carros")
        
        # Tabela
        cols = ["fonte", "marca", "modelo", "versao_url", "ano", "kms", "combustivel", "caixa", 
               "preco_original", "preco_desconto", "preco", "mensalidade", "url"]
        cols = [c for c in cols if c in df_exp.columns]
        
        st.dataframe(df_exp[cols].head(200), use_container_width=True, hide_index=True,
                     column_config={
                         "preco": st.column_config.NumberColumn("Preço Final", format="€%.0f"),
                         "preco_original": st.column_config.NumberColumn("Preço Original", format="€%.0f"),
                         "preco_desconto": st.column_config.NumberColumn("Com Desconto", format="€%.0f"),
                         "mensalidade": st.column_config.NumberColumn("Mensalidade", format="€%.0f"),
                         "kms": st.column_config.NumberColumn("Kms", format="%d"),
                         "url": st.column_config.LinkColumn("Ver"),
                         "versao_url": "Versão"
                     })
        
        # Export
        st.download_button("📥 CSV", df_exp.to_csv(index=False, encoding="utf-8-sig"), "carros.csv")


# ============================================
# PÁGINA: TENDÊNCIAS
# ============================================
elif pagina == "📈 Tendências":
    st.markdown("# 📈 Tendências de Preços")
    st.caption("Acompanhe variações de preço ao longo dos scrapings")
    
    if not history:
        st.warning("Sem histórico. Execute vários scrapings ao longo do tempo para ver tendências.")
    else:
        # Carros com mudanças de preço
        price_changes = []
        for car_id, data in history.items():
            if len(data.get("precos", [])) > 1:
                precos = data["precos"]
                primeiro = precos[0]["preco"]
                ultimo = precos[-1]["preco"]
                if primeiro and ultimo:
                    diff = ultimo - primeiro
                    price_changes.append({
                        "car_id": car_id,
                        "titulo": data.get("titulo", ""),
                        "marca": data.get("marca", ""),
                        "modelo": data.get("modelo", ""),
                        "preco_inicial": primeiro,
                        "preco_atual": ultimo,
                        "diferenca": diff,
                        "pct": (diff / primeiro) * 100 if primeiro else 0,
                        "n_mudancas": len(precos),
                        "url": data.get("url", "")
                    })
        
        if price_changes:
            df_changes = pd.DataFrame(price_changes)
            
            # Métricas
            c1, c2, c3 = st.columns(3)
            
            baixaram = df_changes[df_changes["diferenca"] < 0]
            subiram = df_changes[df_changes["diferenca"] > 0]
            
            c1.metric("Carros com mudança", len(df_changes))
            c2.metric("Baixaram preço", len(baixaram), delta=f"-€{baixaram['diferenca'].sum():,.0f}" if len(baixaram) else None)
            c3.metric("Subiram preço", len(subiram), delta=f"+€{subiram['diferenca'].sum():,.0f}" if len(subiram) else None)
            
            st.markdown("---")
            
            # Filtro
            filtro_tend = st.radio("Mostrar", ["Todos", "Baixaram", "Subiram"], horizontal=True)
            
            if filtro_tend == "Baixaram":
                df_show = df_changes[df_changes["diferenca"] < 0].sort_values("diferenca")
            elif filtro_tend == "Subiram":
                df_show = df_changes[df_changes["diferenca"] > 0].sort_values("diferenca", ascending=False)
            else:
                df_show = df_changes.sort_values("diferenca")
            
            # Lista
            for _, row in df_show.head(30).iterrows():
                diff_class = "price-down" if row["diferenca"] < 0 else "price-up"
                diff_icon = "↓" if row["diferenca"] < 0 else "↑"
                
                st.markdown(f"""
                <div class="version-item">
                    <div>
                        <strong>{row['titulo'][:50]}</strong><br>
                        <small style="color:#6c757d">{row['marca']} {row['modelo']} | {row['n_mudancas']} alterações</small>
                    </div>
                    <div style="text-align:right">
                        <span style="color:#6c757d;text-decoration:line-through">€{row['preco_inicial']:,.0f}</span>
                        → <strong>€{row['preco_atual']:,.0f}</strong><br>
                        <span class="{diff_class}">{diff_icon} €{abs(row['diferenca']):,.0f} ({row['pct']:+.1f}%)</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("Ainda sem variações de preço registadas. Execute mais scrapings.")
        
        # Histórico de um carro específico
        st.markdown("---")
        st.markdown("### 🔍 Histórico de Carro Específico")
        
        car_id_input = st.text_input("ID do Carro (do URL)", placeholder="Ex: 109285")
        
        if car_id_input and car_id_input in history:
            car_hist = history[car_id_input]
            st.markdown(f"**{car_hist.get('titulo', '')}**")
            st.caption(f"{car_hist.get('marca', '')} {car_hist.get('modelo', '')}")
            
            if car_hist.get("precos"):
                df_precos = pd.DataFrame(car_hist["precos"])
                df_precos["data"] = pd.to_datetime(df_precos["data"])
                st.line_chart(df_precos.set_index("data")["preco"])


# ============================================
# PÁGINA: CARROS VENDIDOS
# ============================================
elif pagina == "🏷️ Carros Vendidos":
    st.markdown("# 🏷️ Carros Vendidos")
    st.caption("Carros que desapareceram dos anúncios (provavelmente vendidos)")
    
    vendidos = [h for h in history.values() if h.get("vendido")]
    
    if vendidos:
        # Métricas
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Vendidos", len(vendidos))
        
        precos_vendidos = [v["precos"][-1]["preco"] for v in vendidos if v.get("precos") and v["precos"][-1].get("preco")]
        if precos_vendidos:
            c2.metric("Preço Médio Venda", f"€{np.mean(precos_vendidos):,.0f}")
            c3.metric("Volume Total", f"€{sum(precos_vendidos):,.0f}")
        
        st.markdown("---")
        
        # Filtro por marca
        marcas_vendidas = list(set(v.get("marca") for v in vendidos if v.get("marca")))
        marca_v = st.selectbox("Filtrar marca", ["Todas"] + sorted(marcas_vendidas))
        
        vendidos_show = vendidos
        if marca_v != "Todas":
            vendidos_show = [v for v in vendidos if v.get("marca") == marca_v]
        
        # Lista
        for v in vendidos_show[:50]:
            ultimo_preco = v["precos"][-1]["preco"] if v.get("precos") else None
            
            st.markdown(f"""
            <div class="version-item">
                <div>
                    <span class="sold-badge">VENDIDO</span>
                    <strong style="margin-left:8px">{v.get('titulo', '')[:50]}</strong><br>
                    <small style="color:#6c757d">
                        {v.get('marca', '')} {v.get('modelo', '')} | 
                        Vendido em: {v.get('data_vendido', 'N/A')}
                    </small>
                </div>
                <div style="text-align:right">
                    <strong>€{ultimo_preco:,.0f}</strong> (último preço)
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Export
        st.markdown("---")
        df_vendidos = pd.DataFrame([{
            "marca": v.get("marca"),
            "modelo": v.get("modelo"),
            "titulo": v.get("titulo"),
            "ultimo_preco": v["precos"][-1]["preco"] if v.get("precos") else None,
            "data_vendido": v.get("data_vendido"),
            "url": v.get("url")
        } for v in vendidos])
        
        st.download_button("📥 Exportar Vendidos", df_vendidos.to_csv(index=False), "vendidos.csv")
    else:
        st.info("Sem carros vendidos registados. Execute vários scrapings ao longo do tempo.")
        st.markdown("""
        <div class="info-box">
            <strong>Como funciona:</strong><br>
            1. Execute scrapings regularmente (ex: cada 3 dias)<br>
            2. O sistema compara os carros entre scrapings<br>
            3. Carros que desaparecem são marcados como "vendidos"
        </div>
        """, unsafe_allow_html=True)


# ============================================
# PÁGINA: ATUALIZAR DADOS
# ============================================
elif pagina == "⬇️ Atualizar Dados":
    st.markdown("# ⬇️ Atualizar Dados")
    
    st.markdown("""
    <div class="info-box">
        <strong>Fontes:</strong> Matrizauto, Só Barroso<br>
        <strong>Dica:</strong> Use "Máximo" para obter todos os carros disponíveis
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        usar_maximo = st.checkbox("📄 Usar máximo de páginas", value=False)
        
        if not usar_maximo:
            max_pag = st.number_input("Páginas por fonte", 1, 100, 5)
        else:
            max_pag = None
            st.info("Vai buscar todas as páginas disponíveis")
    
    with col2:
        delay = st.number_input("Delay (segundos)", 0.5, 5.0, 1.0)
    
    fontes_sel = st.multiselect("Fontes", ["Matrizauto", "Só Barroso"], default=["Matrizauto", "Só Barroso"])
    
    if st.button("🔄 Iniciar Scraping", type="primary"):
        novos = []
        
        if "Matrizauto" in fontes_sel:
            with st.spinner("🔄 Matrizauto..."):
                try:
                    from scrapers.matrizauto import scrape_all as sm
                    dados = sm(max_pages=max_pag, delay=delay)
                    novos.extend(dados)
                    st.success(f"✅ Matrizauto: {len(dados)} carros")
                except Exception as e:
                    st.error(f"❌ Erro: {e}")
        
        if "Só Barroso" in fontes_sel:
            with st.spinner("🔄 Só Barroso..."):
                try:
                    from scrapers.sobarroso import scrape_all as ss
                    dados = ss(max_pages=max_pag, delay=delay)
                    novos.extend(dados)
                    st.success(f"✅ Só Barroso: {len(dados)} carros")
                except Exception as e:
                    st.error(f"❌ Erro: {e}")
        
        if novos:
            # Atualizar dados
            urls_exist = {d.get("url") for d in market_data}
            for d in novos:
                if d.get("url") not in urls_exist:
                    market_data.append(d)
                    urls_exist.add(d.get("url"))
            
            save_market_data(market_data)
            
            # Atualizar histórico e detetar vendidos
            vendidos, mudancas = update_history(novos)
            
            # Log
            log = load_scrape_log()
            log.append({
                "data": datetime.now().isoformat(),
                "carros_novos": len(novos),
                "total": len(market_data),
                "vendidos_detetados": len(vendidos),
                "mudancas_preco": len(mudancas)
            })
            save_scrape_log(log)
            
            st.success(f"✅ Total: {len(market_data)} carros")
            
            if vendidos:
                st.markdown(f"""
                <div class="success-box">
                    <strong>🏷️ {len(vendidos)} carros vendidos detetados!</strong><br>
                    Veja em "Carros Vendidos"
                </div>
                """, unsafe_allow_html=True)
            
            if mudancas:
                st.markdown(f"""
                <div class="warning-box">
                    <strong>📈 {len(mudancas)} alterações de preço!</strong><br>
                    Veja em "Tendências"
                </div>
                """, unsafe_allow_html=True)
            
            st.rerun()
    
    # Histórico de scrapings
    st.markdown("---")
    st.markdown("### 📋 Histórico de Scrapings")
    
    log = load_scrape_log()
    if log:
        df_log = pd.DataFrame(log[-10:])  # Últimos 10
        df_log["data"] = pd.to_datetime(df_log["data"]).dt.strftime("%d/%m %H:%M")
        st.dataframe(df_log[["data", "carros_novos", "total", "vendidos_detetados", "mudancas_preco"]], 
                     use_container_width=True, hide_index=True)
    
    # Limpar
    if st.button("🗑️ Limpar Base de Dados"):
        for f in [DATA_FILE, HISTORY_FILE, SCRAPE_LOG_FILE]:
            if os.path.exists(f):
                os.remove(f)
        st.success("✅ Dados limpos!")
        st.rerun()
