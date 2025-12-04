"""
Módulo de análise e comparação de preços de carros usados.
Compara os carros do utilizador com carros similares do mercado.
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class CarroUtilizador:
    """Representa um carro do utilizador."""
    marca: str
    modelo: str
    ano: int
    kms: int
    combustivel: Optional[str] = None
    caixa: Optional[str] = None
    preco_pretendido: Optional[float] = None


def normalizar_texto(texto: str) -> str:
    """Normaliza texto para comparação."""
    if not texto:
        return ""
    return str(texto).lower().strip().replace("-", " ").replace("_", " ")


def calcular_similaridade(carro_user: CarroUtilizador, carro_mercado: Dict) -> float:
    """
    Calcula score de similaridade entre carro do utilizador e carro do mercado.
    Retorna valor entre 0 e 1.
    """
    score = 0.0
    peso_total = 0.0
    
    # Marca (peso 3)
    if carro_mercado.get("marca"):
        peso_total += 3
        marca_user = normalizar_texto(carro_user.marca)
        marca_mercado = normalizar_texto(carro_mercado["marca"])
        if marca_user == marca_mercado:
            score += 3
        elif marca_user in marca_mercado or marca_mercado in marca_user:
            score += 1.5
    
    # Modelo (peso 3)
    if carro_mercado.get("modelo"):
        peso_total += 3
        modelo_user = normalizar_texto(carro_user.modelo)
        modelo_mercado = normalizar_texto(carro_mercado["modelo"])
        # Verificar se o modelo contém palavras em comum
        palavras_user = set(modelo_user.split())
        palavras_mercado = set(modelo_mercado.split())
        intersecao = palavras_user & palavras_mercado
        if palavras_user and palavras_mercado:
            ratio = len(intersecao) / min(len(palavras_user), len(palavras_mercado))
            score += 3 * ratio
    
    # Ano (peso 2)
    if carro_mercado.get("ano"):
        peso_total += 2
        try:
            ano_mercado = int(carro_mercado["ano"])
            diff_anos = abs(carro_user.ano - ano_mercado)
            if diff_anos == 0:
                score += 2
            elif diff_anos == 1:
                score += 1.5
            elif diff_anos == 2:
                score += 1
            elif diff_anos <= 3:
                score += 0.5
        except (ValueError, TypeError):
            pass
    
    # Quilómetros (peso 1.5)
    if carro_mercado.get("kms"):
        peso_total += 1.5
        try:
            kms_mercado = float(str(carro_mercado["kms"]).replace(".", "").replace(",", ""))
            diff_kms = abs(carro_user.kms - kms_mercado)
            if diff_kms <= 5000:
                score += 1.5
            elif diff_kms <= 15000:
                score += 1.2
            elif diff_kms <= 30000:
                score += 0.8
            elif diff_kms <= 50000:
                score += 0.4
        except (ValueError, TypeError):
            pass
    
    # Combustível (peso 1)
    if carro_user.combustivel and carro_mercado.get("combustivel"):
        peso_total += 1
        fuel_user = normalizar_texto(carro_user.combustivel)
        fuel_mercado = normalizar_texto(carro_mercado["combustivel"])
        if fuel_user == fuel_mercado:
            score += 1
        elif fuel_user in fuel_mercado or fuel_mercado in fuel_user:
            score += 0.5
    
    # Caixa (peso 0.5)
    if carro_user.caixa and carro_mercado.get("caixa"):
        peso_total += 0.5
        caixa_user = normalizar_texto(carro_user.caixa)
        caixa_mercado = normalizar_texto(carro_mercado["caixa"])
        if caixa_user == caixa_mercado:
            score += 0.5
        elif ("auto" in caixa_user and "auto" in caixa_mercado) or \
             ("manual" in caixa_user and "manual" in caixa_mercado):
            score += 0.5
    
    return score / peso_total if peso_total > 0 else 0


def encontrar_carros_similares(
    carro_user: CarroUtilizador,
    dados_mercado: List[Dict],
    min_similaridade: float = 0.5,
    max_resultados: int = 20
) -> List[Dict]:
    """
    Encontra carros similares no mercado.
    
    Args:
        carro_user: Carro do utilizador
        dados_mercado: Lista de carros do mercado
        min_similaridade: Similaridade mínima (0-1)
        max_resultados: Número máximo de resultados
    
    Returns:
        Lista de carros similares com score de similaridade
    """
    resultados = []
    
    for carro in dados_mercado:
        # Ignorar carros sem preço
        if not carro.get("preco"):
            continue
            
        similaridade = calcular_similaridade(carro_user, carro)
        
        if similaridade >= min_similaridade:
            carro_resultado = carro.copy()
            carro_resultado["similaridade"] = round(similaridade * 100, 1)
            resultados.append(carro_resultado)
    
    # Ordenar por similaridade (maior primeiro)
    resultados.sort(key=lambda x: x["similaridade"], reverse=True)
    
    return resultados[:max_resultados]


def estimar_preco(
    carro_user: CarroUtilizador,
    dados_mercado: List[Dict],
    min_carros: int = 3
) -> Dict:
    """
    Estima o preço justo para um carro com base em carros similares.
    
    Returns:
        Dicionário com estimativas de preço e estatísticas
    """
    similares = encontrar_carros_similares(
        carro_user, 
        dados_mercado, 
        min_similaridade=0.4,
        max_resultados=50
    )
    
    if len(similares) < min_carros:
        return {
            "sucesso": False,
            "mensagem": f"Poucos carros similares encontrados ({len(similares)}). Mínimo: {min_carros}",
            "carros_encontrados": len(similares),
            "similares": similares
        }
    
    # Extrair preços
    precos = [c["preco"] for c in similares if c.get("preco")]
    
    if not precos:
        return {
            "sucesso": False,
            "mensagem": "Carros similares sem preço disponível",
            "carros_encontrados": len(similares),
            "similares": similares
        }
    
    # Calcular estatísticas
    precos_array = np.array(precos)
    
    # Média ponderada pela similaridade
    pesos = [c["similaridade"] / 100 for c in similares if c.get("preco")]
    preco_ponderado = np.average(precos_array, weights=pesos)
    
    # Ajuste por quilómetros
    kms_media = np.mean([
        float(str(c.get("kms", "0")).replace(".", "").replace(",", "")) 
        for c in similares if c.get("kms")
    ])
    
    ajuste_kms = 0
    if kms_media > 0:
        diff_kms = carro_user.kms - kms_media
        # Aproximadamente 5 cêntimos por km de diferença
        ajuste_kms = -diff_kms * 0.05
    
    preco_estimado = preco_ponderado + ajuste_kms
    
    # Calcular range de preços
    preco_min = np.percentile(precos_array, 10)
    preco_max = np.percentile(precos_array, 90)
    
    return {
        "sucesso": True,
        "preco_estimado": round(preco_estimado, 0),
        "preco_medio": round(np.mean(precos_array), 0),
        "preco_mediano": round(np.median(precos_array), 0),
        "preco_minimo": round(preco_min, 0),
        "preco_maximo": round(preco_max, 0),
        "ajuste_kms": round(ajuste_kms, 0),
        "kms_media_mercado": round(kms_media, 0),
        "carros_analisados": len(precos),
        "similares": similares[:10]  # Top 10 mais similares
    }


def avaliar_preco_utilizador(
    carro_user: CarroUtilizador,
    dados_mercado: List[Dict]
) -> Dict:
    """
    Avalia se o preço pretendido pelo utilizador está adequado.
    """
    estimativa = estimar_preco(carro_user, dados_mercado)
    
    if not estimativa["sucesso"]:
        return estimativa
    
    if carro_user.preco_pretendido is None:
        estimativa["avaliacao"] = "Sem preço pretendido definido"
        return estimativa
    
    preco_pretendido = carro_user.preco_pretendido
    preco_estimado = estimativa["preco_estimado"]
    
    diff_percentual = ((preco_pretendido - preco_estimado) / preco_estimado) * 100
    
    if diff_percentual < -15:
        avaliacao = "🟢 Excelente preço! Muito abaixo do mercado."
        recomendacao = "Preço muito competitivo, deve vender rápido."
    elif diff_percentual < -5:
        avaliacao = "🟢 Bom preço! Abaixo da média do mercado."
        recomendacao = "Preço atrativo para compradores."
    elif diff_percentual < 5:
        avaliacao = "🟡 Preço justo. Dentro da média do mercado."
        recomendacao = "Preço adequado ao valor de mercado."
    elif diff_percentual < 15:
        avaliacao = "🟠 Preço elevado. Acima da média do mercado."
        recomendacao = "Pode demorar mais a vender ou considerar baixar."
    else:
        avaliacao = "🔴 Preço muito elevado. Muito acima do mercado."
        recomendacao = "Recomenda-se ajustar o preço para valores mais competitivos."
    
    estimativa["preco_pretendido"] = preco_pretendido
    estimativa["diferenca_mercado"] = round(preco_pretendido - preco_estimado, 0)
    estimativa["diferenca_percentual"] = round(diff_percentual, 1)
    estimativa["avaliacao"] = avaliacao
    estimativa["recomendacao"] = recomendacao
    
    return estimativa


def criar_dataframe(dados: List[Dict]) -> pd.DataFrame:
    """Converte lista de dicionários em DataFrame pandas."""
    df = pd.DataFrame(dados)
    
    # Converter tipos
    if "preco" in df.columns:
        df["preco"] = pd.to_numeric(df["preco"], errors="coerce")
    if "ano" in df.columns:
        df["ano"] = pd.to_numeric(df["ano"], errors="coerce")
    if "kms" in df.columns:
        df["kms"] = df["kms"].astype(str).str.replace(".", "", regex=False)
        df["kms"] = pd.to_numeric(df["kms"], errors="coerce")
    
    return df



