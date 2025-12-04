"""
Scraper para Só Barroso (sobarroso.pt)
Extrai informação completa incluindo versão detalhada
"""
import csv
import time
import re
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://www.sobarroso.pt"
LIST_URL = f"{BASE_URL}/stand-carros-usados/"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "pt-PT,pt;q=0.9,en-US;q=0.8,en;q=0.7",
}


def get_soup(url):
    """Faz GET e devolve BeautifulSoup."""
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    return BeautifulSoup(resp.text, "html.parser")


def parse_price(price_str):
    """Converte string de preço para float."""
    if not price_str:
        return None
    clean = re.sub(r"[^\d]", "", price_str)
    return float(clean) if clean else None


def parse_kms(kms_str):
    """Converte string de kms para número."""
    if not kms_str:
        return None
    clean = re.sub(r"[^\d]", "", kms_str)
    return clean if clean else None


def extract_version_from_url(url):
    """Extrai versão detalhada do URL."""
    # URL: /carros/nissan/qashqai/1553431
    # Queremos também a versão que está na página
    path = urlparse(url).path
    parts = [p for p in path.split("/") if p]
    
    if len(parts) >= 3:
        modelo_slug = parts[2] if len(parts) > 2 else ""
        return modelo_slug.replace("-", " ").title()
    return None


def scrape_listing_page(soup):
    """Extrai carros da página de listagem."""
    cars = []
    
    # O site usa schema.org - procurar elementos Offer
    # Também procurar por padrões no HTML
    
    # Procurar cards de carros
    car_elements = soup.select("[class*='car'], [class*='vehicle'], article, .item")
    
    for elem in car_elements:
        car_data = {
            "fonte": "Só Barroso",
            "url": None,
            "marca": None,
            "modelo": None,
            "titulo": None,
            "versao": None,
            "versao_completa": None,
            "combustivel": None,
            "caixa": None,
            "ano": None,
            "kms": None,
            "preco": None,
            "preco_original": None,
            "preco_desconto": None,
            "mensalidade": None,
        }
        
        # URL
        link = elem.select_one("a[href*='/carros/']")
        if link:
            car_data["url"] = urljoin(BASE_URL, link.get("href", ""))
        
        # Título (marca + modelo)
        title_el = elem.select_one("h2, h3, .title, [class*='title']")
        if title_el:
            car_data["titulo"] = title_el.get_text(strip=True)
        
        # Versão completa
        version_el = elem.select_one(".version, .versao, [class*='version'], h4, .subtitle")
        if version_el:
            car_data["versao_completa"] = version_el.get_text(strip=True)
        
        # Preço (simplificado para listagem)
        price_el = elem.select_one("[class*='price'], [class*='preco']")
        if price_el:
            preco = parse_price(price_el.get_text())
            if preco and preco > 1000:
                car_data["preco"] = preco
                car_data["preco_original"] = preco
        
        # Dados técnicos do texto do card
        text = elem.get_text(" ", strip=True)
        
        # Ano
        ano_match = re.search(r"(?:Jan|Fev|Mar|Abr|Mai|Jun|Jul|Ago|Set|Out|Nov|Dez)\s*/\s*(\d{4})|(\b20[0-2]\d\b)", text)
        if ano_match:
            car_data["ano"] = ano_match.group(1) or ano_match.group(2)
        
        # Kms
        kms_match = re.search(r"([\d\.]+)\s*(?:Km|km)", text)
        if kms_match:
            car_data["kms"] = kms_match.group(1).replace(".", "")
        
        # Combustível
        for fuel in ["Gasóleo", "Gasolina", "Elétrico", "Híbrido Plug-In", "Híbrido", "GPL"]:
            if fuel.lower() in text.lower():
                car_data["combustivel"] = fuel
                break
        
        if car_data["url"] and car_data["preco"]:
            cars.append(car_data)
    
    return cars


def scrape_car_detail(url):
    """Extrai dados completos de uma página de carro."""
    print(f"  [SÓ BARROSO] {url}")
    
    try:
        soup = get_soup(url)
    except Exception as e:
        print(f"    [ERRO] {e}")
        return None
    
    data = {
        "fonte": "Só Barroso",
        "url": url,
        "marca": None,
        "modelo": None,
        "titulo": None,
        "versao": None,
        "versao_completa": None,
        "combustivel": None,
        "caixa": None,
        "ano": None,
        "kms": None,
        "potencia": None,
        "preco": None,
        "preco_original": None,
        "preco_desconto": None,
        "mensalidade": None,
    }
    
    # Extrair marca/modelo do URL
    path = urlparse(url).path
    parts = [p for p in path.split("/") if p]
    if len(parts) >= 3:
        data["marca"] = parts[1].replace("-", " ").title()
        data["modelo"] = parts[2].replace("-", " ").title()
    
    # Título principal
    title_el = soup.select_one("h1, .car-title, [class*='title']")
    if title_el:
        data["titulo"] = title_el.get_text(strip=True)
    
    # Versão completa - procurar em vários locais
    versao_completa = None
    
    # 1. Elemento de versão específico
    version_els = soup.select(".version, .versao, [class*='version'], h2, .car-version")
    for vel in version_els:
        text = vel.get_text(strip=True)
        if text and len(text) > 5 and text != data["titulo"]:
            versao_completa = text
            break
    
    # 2. Breadcrumbs
    if not versao_completa:
        breadcrumbs = soup.select(".breadcrumb a, .breadcrumbs a, nav a")
        for bc in breadcrumbs:
            text = bc.get_text(strip=True)
            if any(x in text.lower() for x in ["tsi", "tdi", "tfsi", "bluehdi", "puretech", "dci", "ecoboost"]):
                versao_completa = text
                break
    
    # 3. Meta tags ou dados estruturados
    if not versao_completa:
        for meta in soup.select("meta[name*='description'], meta[property*='description']"):
            content = meta.get("content", "")
            if data["marca"] and data["marca"].lower() in content.lower():
                # Extrair versão do conteúdo
                match = re.search(r"(\d+\.\d+[^\-]+)", content)
                if match:
                    versao_completa = match.group(1).strip()
                    break
    
    # 4. Texto da página
    if not versao_completa:
        page_text = soup.get_text(" ", strip=True)
        patterns = [
            r"(\d+\.\d+\s*(?:T[SC]I|TDI|TFSI|BlueHDi|PureTech|EcoBoost|dCi|HDi|DIG-T)[^\n,]*?)(?:\s*(?:€|\d{4}|km))",
            r"((?:N-Connecta|N-Design|Acenta|Tekna|Style|Comfort|GT|RS|Line|Sport|Evolution|Intens)[^\n,]*)"
        ]
        for pattern in patterns:
            match = re.search(pattern, page_text, re.IGNORECASE)
            if match:
                versao_completa = match.group(1).strip()[:80]
                break
    
    data["versao_completa"] = versao_completa or data["titulo"]
    data["versao"] = versao_completa
    
    # Preços - procurar múltiplos preços
    price_els = soup.select("[class*='price'], [class*='preco']")
    precos_encontrados = []
    
    for price_el in price_els:
        price_text = price_el.get_text()
        # Procurar todos os números no texto
        prices_in_text = re.findall(r"(\d[\d\.]*)", price_text)
        for p_str in prices_in_text:
            try:
                p_val = float(p_str.replace(".", "").replace(",", ""))
                if p_val > 100:  # Filtrar valores muito baixos
                    precos_encontrados.append(p_val)
            except:
                continue
    
    # Processar preços
    preco_original = None
    preco_desconto = None
    mensalidade = None
    
    # Filtrar mensalidades (< 1000)
    precos_validos = [p for p in precos_encontrados if p >= 1000]
    mensalidades = [p for p in precos_encontrados if p < 1000]
    
    if len(mensalidades) > 0:
        mensalidade = max(mensalidades)  # Maior mensalidade encontrada
    
    if len(precos_validos) >= 2:
        # Ordenar e pegar os dois maiores
        precos_validos.sort(reverse=True)
        preco_original = precos_validos[0]
        preco_desconto = precos_validos[1]
    elif len(precos_validos) == 1:
        preco_original = precos_validos[0]
    
    # Procurar padrões específicos no texto da página
    page_text = soup.get_text(" ", strip=True)
    
    # "De X€ para Y€"
    match_de_para = re.search(r"[Dd]e\s+(\d[\d\.]*)\s*€\s+[Pp]ara\s+(\d[\d\.]*)", page_text)
    if match_de_para:
        preco_original = float(match_de_para.group(1).replace(".", "").replace(",", ""))
        preco_desconto = float(match_de_para.group(2).replace(".", "").replace(",", ""))
    
    # Mensalidade: "X€/mês"
    match_mensal = re.search(r"(\d{1,3})\s*€\s*(?:/mês|mensais|por mês)", page_text, re.IGNORECASE)
    if match_mensal:
        mensalidade = float(match_mensal.group(1))
    
    # Atribuir preços
    data["preco"] = preco_desconto if preco_desconto else preco_original
    data["preco_original"] = preco_original
    data["preco_desconto"] = preco_desconto
    data["mensalidade"] = mensalidade
    
    # Especificações
    specs_text = soup.get_text(" ", strip=True)
    
    # Ano
    ano_match = re.search(r"(?:Ano|Data|Matrícula|Registo)[:\s]*(?:[\w]+\s*/\s*)?(\d{4})", specs_text, re.IGNORECASE)
    if ano_match:
        data["ano"] = ano_match.group(1)
    else:
        ano_match = re.search(r"(?:Jan|Fev|Mar|Abr|Mai|Jun|Jul|Ago|Set|Out|Nov|Dez)\s*/\s*(\d{4})", specs_text)
        if ano_match:
            data["ano"] = ano_match.group(1)
    
    # Kms
    kms_match = re.search(r"([\d\.]+)\s*(?:Km|km|quilómetros)", specs_text)
    if kms_match:
        data["kms"] = kms_match.group(1).replace(".", "")
    
    # Combustível
    for fuel in ["Gasóleo", "Gasolina", "Elétrico", "Híbrido Plug-In Gasolina", "Híbrido Plug-In", "Híbrido Gasolina", "Híbrido", "GPL"]:
        if fuel.lower() in specs_text.lower():
            data["combustivel"] = fuel
            break
    
    # Caixa
    if "automática" in specs_text.lower() or "automatic" in specs_text.lower() or "dsg" in specs_text.lower() or "dct" in specs_text.lower():
        data["caixa"] = "Automática"
    elif "manual" in specs_text.lower():
        data["caixa"] = "Manual"
    
    # Potência
    pot_match = re.search(r"(\d+)\s*(?:cv|CV|hp|HP)", specs_text)
    if pot_match:
        data["potencia"] = pot_match.group(1)
    
    return data


def get_all_car_links(soup):
    """Obtém todos os links de carros."""
    links = set()
    
    for a in soup.select("a[href*='/carros/']"):
        href = a.get("href", "")
        if href:
            full_url = urljoin(BASE_URL, href)
            path = urlparse(full_url).path.rstrip("/")
            parts = path.split("/")
            if len(parts) >= 4 and parts[-1].isdigit():
                links.add(full_url)
    
    return sorted(links)


def scrape_all(max_pages=None, delay=1.0):
    """Faz scraping de todos os carros."""
    results = []
    all_urls = set()
    
    print(f"[SÓ BARROSO] A processar listagem...")
    
    try:
        soup = get_soup(LIST_URL)
    except Exception as e:
        print(f"[SÓ BARROSO] Erro: {e}")
        return results
    
    # Obter links de carros
    car_links = get_all_car_links(soup)
    print(f"[SÓ BARROSO] Links encontrados: {len(car_links)}")
    
    # Limitar se especificado
    if max_pages:
        # Aproximadamente 20 carros por página
        max_cars = max_pages * 20
        car_links = car_links[:max_cars]
    
    # Processar cada carro
    for i, url in enumerate(car_links, 1):
        print(f"[SÓ BARROSO] ({i}/{len(car_links)})")
        
        try:
            car_data = scrape_car_detail(url)
            if car_data and car_data.get("preco"):
                results.append(car_data)
        except Exception as e:
            print(f"  [ERRO] {url}: {e}")
        
        time.sleep(delay)
    
    print(f"[SÓ BARROSO] Total extraído: {len(results)}")
    return results


def save_to_csv(data, filename="sobarroso_usados.csv"):
    """Guarda em CSV."""
    if not data:
        return
    
    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(data[0].keys()))
        writer.writeheader()
        writer.writerows(data)
    
    print(f"[SÓ BARROSO] Guardado: {filename}")


if __name__ == "__main__":
    data = scrape_all(max_pages=1)
    if data:
        save_to_csv(data)
        for car in data[:3]:
            print(car)
