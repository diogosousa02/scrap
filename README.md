# 🚗 CarAnalytics

Aplicação profissional para análise do mercado de carros usados em Portugal.

## 📋 Funcionalidades

- **📊 Estratégia de Mercado** - Análise completa por modelo com versões, preços e distribuições
- **💰 Avaliar Carros** - Estimativa de preços individuais ou em lote (Excel)
- **🔍 Explorar Dados** - Filtros avançados e exportação
- **📈 Tendências** - Tracking de variações de preço ao longo do tempo
- **🏷️ Carros Vendidos** - Deteção automática de carros vendidos
- **⬇️ Scraping Automático** - Matrizauto e Só Barroso

## 🚀 Deploy no Streamlit Cloud

### Passo 1: Criar Repositório GitHub

1. Cria conta em https://github.com (se não tens)
2. Cria novo repositório (ex: `caranalytics`)
3. Faz upload dos ficheiros:
   ```
   app.py
   price_analyzer.py
   requirements.txt
   scrapers/
     __init__.py
     matrizauto.py
     sobarroso.py
   README.md
   .streamlit/
     config.toml
   ```

### Passo 2: Deploy no Streamlit Cloud

1. Vai a https://share.streamlit.io
2. Clica "Sign in" e conecta com GitHub
3. Clica "New app"
4. Seleciona o repositório
5. Main file path: `app.py`
6. Clica "Deploy!"

**Pronto!** Tens um link público tipo: `https://teuapp.streamlit.app`

## ⚙️ Limitações do Plano Gratuito

- ✅ **1GB RAM** - Suficiente para a aplicação
- ✅ **1 CPU** - Adequado para scraping e análise
- ⚠️ **App adormece** após 7 dias sem uso (acorda ao abrir)
- ⚠️ **Sem armazenamento persistente** - Dados são perdidos quando o app reinicia

## 💾 Solução para Dados Persistentes

Para guardar dados entre reinícios, usa:

### Opção 1: Google Sheets (Gratuito)
- Guarda dados em Google Sheets
- Acesso via API

### Opção 2: Base de Dados Externa
- **Supabase** (gratuito até 500MB)
- **MongoDB Atlas** (gratuito 512MB)
- **PostgreSQL** (Railway, Render - tier gratuito)

### Opção 3: GitHub como Storage
- Guarda JSONs no próprio repositório
- Commit automático via GitHub API

## 🔧 Otimizações para Deploy

A aplicação já está otimizada:
- ✅ Cache de dados (`@st.cache_data`)
- ✅ Scraping com delays respeitosos
- ✅ Processamento eficiente de dados

## 📦 Estrutura do Projeto

```
matrizauto/
├── app.py                 # Aplicação principal
├── price_analyzer.py     # Algoritmo de preços
├── requirements.txt       # Dependências
├── scrapers/
│   ├── __init__.py
│   ├── matrizauto.py     # Scraper Matrizauto
│   └── sobarroso.py      # Scraper Só Barroso
├── .streamlit/
│   └── config.toml       # Configuração Streamlit
└── README.md
```

## 🛠️ Instalação Local

```bash
pip install -r requirements.txt
streamlit run app.py
```

## 📝 Notas

- O scraping deve ser usado responsavelmente
- Respeite os termos de uso dos sites
- Os preços são estimativas baseadas nos dados disponíveis

---

Desenvolvido com ❤️ em Python + Streamlit
