"""
Scraper para Matrizauto (matrizauto.pt)
Extrai informação completa incluindo versão detalhada
"""
import csv
import time
import re
import json
from urllib.parse import urljoin, urlparse, parse_qsl

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://www.matrizauto.pt"
LIST_URL = f"{BASE_URL}/pt/carro-usado/"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}


def get_soup(url):
    """Faz GET e devolve BeautifulSoup."""
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    return BeautifulSoup(resp.text, "html.parser")


def detect_last_page(first_soup):
    """Descobre o último número de página."""
    pages = set()
    for a in first_soup.select('a[href*="?p="]'):
        href = a.get("href", "")
        parsed = urlparse(href)
        params = dict(parse_qsl(parsed.query))
        if "p" in params and params["p"].isdigit():
            pages.add(int(params["p"]))
    return max(pages) if pages else 1


def get_car_links_from_page(page_num):
    """Obtém links de carros de uma página."""
    url = LIST_URL if page_num == 1 else f"{LIST_URL}?p={page_num}"
    print(f"[MATRIZAUTO] Página {page_num} -> {url}")
    soup = get_soup(url)

    links = set()
    for a in soup.select("a[href]"):
        href = urljoin(BASE_URL, a["href"])
        if "/pt/carro-usado/" in href:
            path_parts = urlparse(href).path.rstrip("/").split("/")
            if path_parts[-1].isdigit():
                links.add(href)

    return sorted(links), soup


def find_car_jsonld(soup):
    """Procura dados estruturados JSON-LD."""
    def walk(obj):
        if isinstance(obj, dict):
            if obj.get("@type") == "Car" or "fuelType" in obj or "mileageFromOdometer" in obj:
                yield obj
            for v in obj.values():
                yield from walk(v)
        elif isinstance(obj, list):
            for item in obj:
                yield from walk(item)

    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string or script.get_text(strip=True))
            for cand in walk(data):
                return cand
        except Exception:
            continue
    return None


def extract_version_from_url(url):
    """Extrai versão do URL (ex: /a3-sb-30-tfsi-advanced-s-tronic/)."""
    path = urlparse(url).path
    parts = [p for p in path.split("/") if p]
    
    # O URL normalmente é: /pt/carro-usado/marca/modelo/versao/id
    if len(parts) >= 5:
        versao_slug = parts[-2]  # Penúltimo elemento é a versão
        # Converter slug para texto legível
        versao = versao_slug.replace("-", " ").title()
        return versao
    return None


def extract_prices_from_soup(soup):
    """Extrai preços da página - deteta preço original, desconto e mensalidade."""
    txt = soup.get_text(" ", strip=True)
    txt = re.sub(r"\s+", " ", txt)

    m = re.search(r"Comprar a Pronto(.*?Financiamento:)", txt)
    segment = m.group(1) if m else ""
    if not segment:
        m2 = re.search(r"Comprar a Pronto(.*)", txt)
        segment = m2.group(1) if m2 else ""

    # Encontrar todos os preços
    prices = re.findall(r"(\d[\d\.]*)\s*€", segment)
    
    preco_original = None
    preco_desconto = None
    mensalidade = None
    
    # Processar preços encontrados
    precos_numericos = []
    for p in prices:
        # Limpar e converter
        p_clean = p.replace(".", "").replace(",", "")
        try:
            valor = float(p_clean)
            # Se tem menos de 4 dígitos, provavelmente é mensalidade
            if valor < 1000:
                mensalidade = valor
            else:
                precos_numericos.append(valor)
        except:
            continue
    
    # Ordenar preços (maior primeiro)
    precos_numericos.sort(reverse=True)
    
    if len(precos_numericos) >= 2:
        # Dois preços = original e com desconto
        preco_original = precos_numericos[0]
        preco_desconto = precos_numericos[1]
    elif len(precos_numericos) == 1:
        # Um preço = pode ser original ou já com desconto
        preco_original = precos_numericos[0]
    
    # Procurar também por padrões específicos
    # "De X€ para Y€"
    match_de_para = re.search(r"[Dd]e\s+(\d[\d\.]*)\s*€\s+[Pp]ara\s+(\d[\d\.]*)", segment)
    if match_de_para:
        preco_original = float(match_de_para.group(1).replace(".", "").replace(",", ""))
        preco_desconto = float(match_de_para.group(2).replace(".", "").replace(",", ""))
    
    # Mensalidade: "X€/mês" ou "X€ mensais"
    match_mensal = re.search(r"(\d{1,3})\s*€\s*(?:/mês|mensais|por mês)", segment, re.IGNORECASE)
    if match_mensal:
        mensalidade = float(match_mensal.group(1))
    
    return preco_original, preco_desconto, mensalidade


def parse_price(price_str):
    """Converte string de preço para float."""
    if not price_str:
        return None
    clean = re.sub(r"[^\d]", "", price_str)
    return float(clean) if clean else None


def scrape_car(url):
    """Extrai dados completos de um carro."""
    print(f"  [MATRIZAUTO] {url}")
    soup = get_soup(url)

    # Título principal
    title_el = soup.find(["h1", "h2"])
    titulo_html = title_el.get_text(strip=True) if title_el else None

    # Versão - procurar em vários sítios
    versao_completa = None
    
    # 1. Tentar extrair do URL
    versao_url = extract_version_from_url(url)
    
    # 2. Procurar elemento após o título
    versao_html = None
    if title_el:
        # Procurar próximo elemento de texto
        next_el = title_el.find_next_sibling()
        if next_el:
            versao_html = next_el.get_text(strip=True)
        else:
            # Tentar texto seguinte
            sib = title_el.find_next(string=True)
            while sib and not sib.strip():
                sib = sib.next_element
            if sib:
                versao_html = sib.strip()
    
    # 3. Procurar elemento com classe version ou similar
    versao_el = soup.select_one(".version, .versao, .car-version, [class*='version']")
    if versao_el:
        versao_html = versao_el.get_text(strip=True)
    
    # 4. Procurar no breadcrumb
    breadcrumb = soup.select(".breadcrumb a, .breadcrumbs a")
    if breadcrumb and len(breadcrumb) >= 4:
        versao_breadcrumb = breadcrumb[-2].get_text(strip=True) if len(breadcrumb) > 1 else None
    else:
        versao_breadcrumb = None

    # JSON-LD
    car = find_car_jsonld(soup)

    combustivel = caixa = ano = kms = None
    titulo = versao = None
    potencia = cilindrada = None

    if car:
        titulo = car.get("name") or titulo_html
        versao = car.get("model") or versao_html
        combustivel = car.get("fuelType")
        caixa = car.get("vehicleTransmission")
        
        # Potência
        if car.get("vehicleEngine"):
            engine = car["vehicleEngine"]
            if isinstance(engine, dict):
                potencia = engine.get("enginePower")

        production_date = car.get("productionDate")
        if isinstance(production_date, str):
            ano_match = re.search(r"\d{4}", production_date)
            ano = ano_match.group(0) if ano_match else None
        elif isinstance(production_date, int):
            ano = str(production_date)

        mileage = car.get("mileageFromOdometer")
        if isinstance(mileage, dict):
            kms = str(mileage.get("value", ""))

    if not titulo:
        titulo = titulo_html
    if not versao:
        versao = versao_html

    # Construir versão completa
    versao_completa = versao_url or versao or versao_html or versao_breadcrumb
    
    # Se a versão completa é igual ao título, tentar melhorar
    if versao_completa and titulo and versao_completa.lower() == titulo.lower():
        # Procurar versão mais detalhada no texto da página
        page_text = soup.get_text(" ", strip=True)
        # Padrões comuns de versão
        version_patterns = [
            r"(\d+\.\d+\s*(?:T[SC]I|TDI|TFSI|BlueHDi|PureTech|EcoBoost|dCi|HDi)[^\n,]*)",
            r"((?:Style|Comfort|GT|RS|Line|Sport|Evolution|Intens|Zen|Business)[^\n,]*)"
        ]
        for pattern in version_patterns:
            match = re.search(pattern, page_text, re.IGNORECASE)
            if match:
                versao_completa = match.group(1).strip()[:100]
                break

    # Preços
    preco_original, preco_desconto, mensalidade = extract_prices_from_soup(soup)

    # Extrair marca e modelo do título
    marca = modelo = None
    if titulo:
        parts = titulo.split()
        if parts:
            marca = parts[0]
            modelo = " ".join(parts[1:]) if len(parts) > 1 else ""

    # Preço principal (usar desconto se existir, senão original)
    preco_principal = preco_desconto if preco_desconto else preco_original
    
    return {
        "fonte": "Matrizauto",
        "url": url,
        "marca": marca,
        "modelo": modelo,
        "titulo": titulo,
        "versao": versao,
        "versao_completa": versao_completa or versao or titulo,
        "combustivel": combustivel,
        "caixa": caixa,
        "ano": ano,
        "kms": kms,
        "potencia": potencia,
        "preco": preco_principal,  # Preço principal (desconto ou original)
        "preco_original": preco_original,  # Preço antes do desconto
        "preco_desconto": preco_desconto,  # Preço com desconto/campanha
        "mensalidade": mensalidade,  # Mensalidade se disponível
    }


def scrape_all(max_pages=None, delay=1.0):
    """Faz scraping de todas as viaturas."""
    results = []
    
    first_links, first_soup = get_car_links_from_page(1)
    last_page = detect_last_page(first_soup)
    
    if max_pages:
        last_page = min(last_page, max_pages)
    
    print(f"[MATRIZAUTO] Páginas: {last_page}")

    todos_links = set(first_links)

    for page in range(2, last_page + 1):
        links, _ = get_car_links_from_page(page)
        todos_links.update(links)
        time.sleep(delay)

    print(f"[MATRIZAUTO] Links: {len(todos_links)}")

    for i, link in enumerate(sorted(todos_links), 1):
        print(f"[MATRIZAUTO] ({i}/{len(todos_links)})")
        try:
            data = scrape_car(link)
            results.append(data)
        except Exception as e:
            print(f"  [ERRO] {link}: {e}")
        time.sleep(delay)

    return results


def save_to_csv(data, filename="matrizauto_usados.csv"):
    """Guarda em CSV."""
    if not data:
        return
    
    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(data[0].keys()))
        writer.writeheader()
        writer.writerows(data)
    
    print(f"[MATRIZAUTO] Guardado: {filename}")
