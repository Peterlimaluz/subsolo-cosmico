from __future__ import annotations

import json
import os
import random
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any
from urllib.parse import quote

import requests
from PIL import Image, ImageDraw, ImageFilter

USER_AGENT = "SubsoloCosmicoV3/1.0 (https://youtube.com/@SubsoloCosmico1)"

# Catálogo curado de assets reais de domínio público / CC BY 4.0 usados como
# referência ou complemento quando a busca por query específica precisa de precisão.
CREDITOS_PADRAO = {
    "nasa_library": ("NASA", "Domínio público (NASA)", False),
    "esa_webb": ("ESA/Webb, NASA & CSA", "CC BY 4.0", True),
    "esa_hubble": ("ESA/Hubble & NASA", "CC BY 4.0", True),
    "eso": ("ESO", "CC BY 4.0", True),
}


@dataclass
class MidiaEspacial:
    midia_id: str
    titulo: str
    query: str
    fonte: str
    url_origem: str
    url_download: str
    caminho_local: str
    tipo_midia: str  # "image" | "video"
    credito_texto: str
    licenca: str
    obrigatorio_em_tela: bool

    def para_dict(self) -> dict[str, Any]:
        return asdict(self)


def _limpar_texto(valor: Any, limite: int = 120) -> str:
    if not isinstance(valor, str):
        return ""
    texto = " ".join(valor.strip().split())
    return texto[:limite]


def _carregar_historico(caminho: Path) -> set[str]:
    if not caminho.exists():
        return set()
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
        if isinstance(dados, dict) and isinstance(dados.get("usados"), list):
            return {str(x) for x in dados["usados"]}
    except (OSError, json.JSONDecodeError):
        pass
    return set()


def _salvar_historico(caminho: Path, usados: set[str]) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "usados": sorted(usados)[-500:],
        "atualizado_em": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    caminho.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def _eh_titulo_bloqueado(titulo: str, descricao: str, termos_bloqueados: list[str]) -> bool:
    combinado = f"{titulo} {descricao}".lower()
    return any(termo.lower() in combinado for termo in termos_bloqueados)


def _formatar_credito_nasa(item_data: dict[str, Any]) -> str:
    centro = _limpar_texto(item_data.get("center"), 40)
    credito = _limpar_texto(item_data.get("secondary_creator"), 60)
    if credito and centro:
        return f"Crédito: NASA/{centro} · {credito}"
    if credito:
        return f"Crédito: NASA · {credito}"
    if centro:
        return f"Crédito: NASA/{centro}"
    return "Crédito: NASA"


def _escolher_melhor_imagem_collection(links: list[dict[str, Any]]) -> str | None:
    candidatos_orig: list[str] = []
    candidatos_large: list[str] = []
    candidatos_preview: list[str] = []
    for link in links:
        href = link.get("href")
        if not isinstance(href, str):
            continue
        href_lower = href.lower()
        if not href_lower.endswith((".jpg", ".jpeg", ".png")):
            continue
        if "~orig" in href_lower:
            candidatos_orig.append(href)
        elif "~large" in href_lower or "~medium" in href_lower:
            candidatos_large.append(href)
        elif link.get("rel") == "preview":
            candidatos_preview.append(href)
    if candidatos_large:
        return candidatos_large[0]
    if candidatos_orig:
        return candidatos_orig[0]
    if candidatos_preview:
        return candidatos_preview[0]
    return None


def _baixar_arquivo(url: str, destino: Path, timeout: int = 25, max_tentativas: int = 3) -> bool:
    destino.parent.mkdir(parents=True, exist_ok=True)
    headers = {"User-Agent": USER_AGENT}
    for tentativa in range(1, max_tentativas + 1):
        try:
            with requests.get(url, headers=headers, timeout=timeout, stream=True) as resp:
                resp.raise_for_status()
                with open(destino, "wb") as f:
                    for chunk in resp.iter_content(chunk_size=65536):
                        if chunk:
                            f.write(chunk)
            return destino.exists() and destino.stat().st_size > 10_000
        except requests.RequestException:
            if tentativa < max_tentativas:
                time.sleep(1.5 * tentativa)
    return False


def buscar_midia_nasa(
    query: str,
    pasta_destino: Path,
    config_captura: dict[str, Any],
    evitar_repeticao: bool = True,
    media_type: str = "image",
) -> MidiaEspacial | None:
    """Busca imagens reais (ou vídeos) na NASA Image & Video Library (sem chave de API)."""
    api_base = str(config_captura.get("nasa_api_base", "https://images-api.nasa.gov")).rstrip("/")
    timeout = int(config_captura.get("timeout_http_seg", 25))
    max_tentativas = int(config_captura.get("max_tentativas", 3))
    termos_bloqueados = list(config_captura.get("termos_bloqueados_titulo_midia", []))
    caminho_hist = Path(str(config_captura.get("historico_midia", "data/historico_midia.json")))

    usados = _carregar_historico(caminho_hist) if evitar_repeticao else set()
    url_busca = f"{api_base}/search?q={quote(query)}&media_type={quote(media_type)}&page_size=24"

    try:
        resp = requests.get(url_busca, headers={"User-Agent": USER_AGENT}, timeout=timeout)
        resp.raise_for_status()
        payload = resp.json()
    except (requests.RequestException, ValueError):
        return None

    itens = payload.get("collection", {}).get("items", [])
    if not isinstance(itens, list) or not itens:
        return None

    candidatos: list[tuple[dict[str, Any], str]] = []
    for item in itens:
        if not isinstance(item, dict):
            continue
        data_list = item.get("data", [])
        if not isinstance(data_list, list) or not data_list:
            continue
        meta = data_list[0]
        nasa_id = _limpar_texto(meta.get("nasa_id"), 80)
        titulo = _limpar_texto(meta.get("title"), 120)
        descricao = _limpar_texto(meta.get("description"), 240)
        if not nasa_id or (evitar_repeticao and nasa_id in usados):
            continue
        if _eh_titulo_bloqueado(titulo, descricao, termos_bloqueados):
            continue
        links = item.get("links", [])
        if not isinstance(links, list):
            continue
        url_img = _escolher_melhor_imagem_collection(links)
        if url_img:
            candidatos.append((meta, url_img))

    if not candidatos:
        return None

    meta, url_download = candidatos[0]
    nasa_id = _limpar_texto(meta.get("nasa_id"), 80)
    titulo = _limpar_texto(meta.get("title"), 120) or query
    ext = ".jpg"
    if url_download.lower().endswith(".png"):
        ext = ".png"
    destino = pasta_destino / f"nasa_{nasa_id}{ext}"

    if not _baixar_arquivo(url_download, destino, timeout=timeout, max_tentativas=max_tentativas):
        return None

    # Valida resolução mínima
    largura_min = int(config_captura.get("largura_min_px", 1080))
    try:
        with Image.open(destino) as img:
            largura, altura = img.size
            if max(largura, altura) < largura_min and largura < 720:
                destino.unlink(missing_ok=True)
                return None
    except OSError:
        destino.unlink(missing_ok=True)
        return None

    if evitar_repeticao:
        usados.add(nasa_id)
        _salvar_historico(caminho_hist, usados)

    credito = _formatar_credito_nasa(meta)
    url_origem = f"https://images.nasa.gov/details/{quote(nasa_id)}"
    return MidiaEspacial(
        midia_id=f"nasa:{nasa_id}",
        titulo=titulo,
        query=query,
        fonte="nasa_library",
        url_origem=url_origem,
        url_download=url_download,
        caminho_local=str(destino),
        tipo_midia="image",
        credito_texto=credito,
        licenca="Domínio público (NASA)",
        obrigatorio_em_tela=True,
    )


def criar_imagem_espacial_teste_offline(
    destino: Path,
    largura: int = 1920,
    altura: int = 1080,
    semente: int = 42,
    titulo: str = "Campo Profundo Simulado (Modo Teste Offline)",
) -> MidiaEspacial:
    """Gera uma nebulosa e campo estelar procedural apenas para testes offline."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    rng = random.Random(semente)
    img = Image.new("RGB", (largura, altura), (4, 7, 15))
    draw = ImageDraw.Draw(img, "RGBA")

    # Nebulosas sutis (ciano/azul-profundo/âmbar)
    paleta = [
        (20, 95, 160, 42),
        (71, 215, 255, 28),
        (110, 55, 145, 36),
        (230, 145, 65, 24),
    ]
    for _ in range(14):
        cx = rng.randint(int(largura * 0.15), int(largura * 0.92))
        cy = rng.randint(int(altura * 0.15), int(altura * 0.85))
        rx = rng.randint(int(largura * 0.12), int(largura * 0.34))
        ry = rng.randint(int(altura * 0.12), int(altura * 0.32))
        cor = rng.choice(paleta)
        draw.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=cor)

    img = img.filter(ImageFilter.GaussianBlur(radius=max(24, largura // 28)))
    draw_stars = ImageDraw.Draw(img, "RGBA")

    # Estrelas
    qtd_estrelas = max(280, (largura * altura) // 5500)
    for _ in range(qtd_estrelas):
        x = rng.randint(0, largura - 1)
        y = rng.randint(0, altura - 1)
        r = rng.choice([1, 1, 1, 1, 2, 2, 3])
        alpha = rng.randint(90, 255)
        cor = rng.choice([
            (255, 255, 255, alpha),
            (200, 230, 255, alpha),
            (255, 232, 196, alpha),
            (130, 220, 255, alpha),
        ])
        draw_stars.ellipse((x - r, y - r, x + r, y + r), fill=cor)

    # Disco de acreção / planeta em destaque na direita
    px = int(largura * 0.68) if largura > altura else int(largura * 0.50)
    py = int(altura * 0.50) if largura > altura else int(altura * 0.44)
    pr = int(min(largura, altura) * 0.22)
    draw_glow = Image.new("RGBA", (largura, altura), (0, 0, 0, 0))
    dg = ImageDraw.Draw(draw_glow, "RGBA")
    dg.ellipse((px - int(pr * 1.45), py - int(pr * 1.45), px + int(pr * 1.45), py + int(pr * 1.45)), fill=(71, 215, 255, 45))
    dg.ellipse((px - int(pr * 1.18), py - int(pr * 1.18), px + int(pr * 1.18), py + int(pr * 1.18)), fill=(255, 190, 120, 75))
    draw_glow = draw_glow.filter(ImageFilter.GaussianBlur(radius=32))
    img = Image.alpha_composite(img.convert("RGBA"), draw_glow)

    dp = ImageDraw.Draw(img, "RGBA")
    dp.ellipse((px - pr, py - pr, px + pr, py + pr), fill=(6, 9, 18, 255), outline=(255, 210, 150, 180), width=4)
    # Anel de lente gravitacional
    dp.arc((px - int(pr * 1.38), py - int(pr * 0.28), px + int(pr * 1.38), py + int(pr * 0.28)), start=0, end=180, fill=(255, 224, 175, 220), width=6)

    img.convert("RGB").save(destino, quality=94)

    return MidiaEspacial(
        midia_id=f"offline_teste_{semente}",
        titulo=titulo,
        query="teste offline",
        fonte="esa_webb",
        url_origem="https://esawebb.org/",
        url_download="",
        caminho_local=str(destino),
        tipo_midia="image",
        credito_texto="Crédito: ESA/Webb, NASA & CSA · CC BY 4.0 (DEMO OFFLINE)",
        licenca="CC BY 4.0",
        obrigatorio_em_tela=True,
    )


def formatar_bloco_creditos(midias: list[MidiaEspacial]) -> str:
    linhas: list[str] = ["Fontes e créditos espaciais:"]
    vistos: set[str] = set()
    for m in midias:
        chave = f"{m.credito_texto}|{m.url_origem}"
        if chave in vistos:
            continue
        vistos.add(chave)
        if m.url_origem:
            linhas.append(f"- {m.titulo} — {m.credito_texto} ({m.licenca}): {m.url_origem}")
        else:
            linhas.append(f"- {m.titulo} — {m.credito_texto} ({m.licenca})")
    return "\n".join(linhas)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Capturador de mídia espacial real (NASA API).")
    parser.add_argument("--query", default="James Webb nebula", help="Termo de busca em inglês.")
    parser.add_argument("--saida", default="tmp/midia_nasa", help="Pasta de destino.")
    parser.add_argument("--offline", action="store_true", help="Gera imagem de teste offline.")
    args = parser.parse_args()

    pasta = Path(args.saida)
    if args.offline:
        res = criar_imagem_espacial_teste_offline(pasta / "teste_offline.jpg")
        print(json.dumps(res.para_dict(), ensure_ascii=False, indent=2))
    else:
        cfg = json.loads(Path("config/nicho.json").read_text(encoding="utf-8")).get("captura", {})
        res = buscar_midia_nasa(args.query, pasta, cfg)
        if res:
            print(json.dumps(res.para_dict(), ensure_ascii=False, indent=2))
        else:
            print("Nenhuma mídia encontrada para a query:", args.query)
