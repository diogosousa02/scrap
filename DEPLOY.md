# 🚀 Guia de Deploy no Streamlit Cloud

## ✅ Sim, o plano gratuito aguenta!

O Streamlit Cloud gratuito tem:
- ✅ **1GB RAM** - Suficiente para a aplicação
- ✅ **1 CPU** - Adequado para scraping
- ⚠️ **App adormece** após 7 dias sem uso (acorda automaticamente)
- ⚠️ **Sem armazenamento persistente** - Dados são perdidos quando o app reinicia

## 📋 Passo a Passo

### 1. Criar Repositório GitHub

1. Vai a https://github.com e cria conta (se não tens)
2. Clica "New repository"
3. Nome: `caranalytics` (ou outro)
4. Público ou Privado (público é mais fácil)
5. **NÃO** marques "Add README" (já tens um)
6. Clica "Create repository"

### 2. Fazer Upload dos Ficheiros

**Ficheiros necessários:**
```
✅ app.py
✅ price_analyzer.py
✅ requirements.txt
✅ README.md
✅ scrapers/
   ✅ __init__.py
   ✅ matrizauto.py
   ✅ sobarroso.py
✅ .streamlit/
   ✅ config.toml
```

**Como fazer upload:**
- Opção A: GitHub Web Interface
  1. No repositório, clica "uploading an existing file"
  2. Arrasta os ficheiros
  3. Commit

- Opção B: Git (recomendado)
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/TEU_USERNAME/caranalytics.git
git push -u origin main
```

### 3. Deploy no Streamlit Cloud

1. Vai a https://share.streamlit.io
2. Clica "Sign in" → "Continue with GitHub"
3. Autoriza o acesso
4. Clica "New app"
5. Preenche:
   - **Repository**: Seleciona o teu repositório
   - **Branch**: `main` (ou `master`)
   - **Main file path**: `app.py`
6. Clica "Deploy!"

**Aguarda 2-3 minutos** e tens o link público! 🎉

## ⚠️ Limitações Importantes

### Dados Não Persistem
Os ficheiros JSON/CSV são perdidos quando o app reinicia.

**Soluções:**
1. **Usar sempre "Atualizar Dados"** - Faz scraping quando precisares
2. **Exportar CSV** - Descarrega os dados antes de fechar
3. **Base de dados externa** (opcional):
   - Supabase (gratuito)
   - MongoDB Atlas (gratuito)
   - Google Sheets API

### App Adormece
Após 7 dias sem uso, o app adormece.

**Solução:** Basta abrir o link e aguardar 30 segundos para acordar.

## 🔧 Otimizações Já Implementadas

- ✅ Cache de dados (`@st.cache_data`)
- ✅ Processamento eficiente
- ✅ Delays respeitosos no scraping
- ✅ Sem dependências pesadas

## 📊 Performance Esperada

- **Scraping**: 2-5 páginas = 2-5 minutos
- **Análise**: Instantânea
- **Interface**: Rápida e responsiva

## 🆘 Problemas Comuns

### Erro: "Module not found"
- Verifica se `requirements.txt` tem todas as dependências
- O Streamlit instala automaticamente

### Erro: "App failed to load"
- Verifica se `app.py` está na raiz
- Verifica se não há erros de sintaxe

### Dados desaparecem
- Normal! O plano gratuito não guarda dados
- Faz scraping quando precisares

## 💡 Dicas

1. **Testa localmente primeiro** - Garante que funciona
2. **Faz commits pequenos** - Mais fácil de debugar
3. **Usa logs** - Streamlit mostra erros no dashboard
4. **Monitoriza uso** - Streamlit mostra estatísticas

---

**Pronto para deploy!** 🚀

