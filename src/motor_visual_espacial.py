from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Literal

from PIL import Image, ImageDraw, ImageFont

COR_CIANO = (71, 215, 255)
COR_BRANCO = (255, 255, 255)
COR_FUNDO_PILL = (8, 14, 24, 195)
COR_BORDA_PILL = (71, 215, 255, 130)

FONTES_CANDIDATAS_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]
FONTES_CANDIDATAS_MONO = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
    "C:/Windows/Fonts/consolab.ttf",
]


def _carregar_fonte(caminhos: list[str], tamanho: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for c in caminhos:
        p = Path(c)
        if p.exists():
            try:
                return ImageFont.truetype(str(p), tamanho)
            except OSError:
                continue
    return ImageFont.load_default()


def gerar_overlay_credito_cc_by(
    destino_png: Path,
    largura: int,
    altura: int,
    credito_texto: str,
    posicao: Literal["bottom_left", "bottom_right"] = "bottom_left",
) -> Path:
    """Cria overlay transparente PNG com crédito CC BY 4.0 / NASA queimado em tela."""
    destino_png.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGBA", (largura, altura), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img, "RGBA")

    eh_vertical = altura > largura
    tam_fonte = 22 if eh_vertical else 20
    fonte = _carregar_fonte(FONTES_CANDIDATAS_MONO, tam_fonte)

    texto = credito_texto.strip()
    bbox = draw.textbbox((0, 0), texto, font=fonte)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]

    pad_x = 18
    pad_y = 10
    margem_x = 36 if not eh_vertical else 44
    margem_y = 34 if not eh_vertical else 110

    x0 = margem_x if posicao == "bottom_left" else largura - tw - (pad_x * 2) - margem_x
    y0 = altura - th - (pad_y * 2) - margem_y
    x1 = x0 + tw + (pad_x * 2)
    y1 = y0 + th + (pad_y * 2)

    draw.rounded_rectangle((x0, y0, x1, y1), radius=10, fill=COR_FUNDO_PILL, outline=(255, 255, 255, 55), width=1)
    draw.text((x0 + pad_x, y0 + pad_y - 1), texto, font=fonte, fill=(230, 238, 248, 240))
    img.save(destino_png)
    return destino_png


def gerar_overlay_hud_capitulo(
    destino_png: Path,
    largura: int,
    altura: int,
    capitulo_label: str,
    metrica_label: str = "",
) -> Path:
    """Cria HUD minimalista de telemetria espacial no canto superior esquerdo."""
    destino_png.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGBA", (largura, altura), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img, "RGBA")

    eh_vertical = altura > largura
    tam_titulo = 26 if eh_vertical else 22
    tam_sub = 20 if eh_vertical else 18
    f_titulo = _carregar_fonte(FONTES_CANDIDATAS_BOLD, tam_titulo)
    f_sub = _carregar_fonte(FONTES_CANDIDATAS_MONO, tam_sub)

    margem_x = 44 if eh_vertical else 42
    margem_y = 105 if eh_vertical else 38

    b1 = draw.textbbox((0, 0), capitulo_label.upper(), font=f_titulo)
    w1, h1 = b1[2] - b1[0], b1[3] - b1[1]

    w2, h2 = 0, 0
    if metrica_label.strip():
        b2 = draw.textbbox((0, 0), metrica_label.upper(), font=f_sub)
        w2, h2 = b2[2] - b2[0], b2[3] - b2[1]

    largura_box = max(w1, w2) + 46
    altura_box = h1 + (h2 + 10 if h2 else 0) + 26

    draw.rounded_rectangle(
        (margem_x, margem_y, margem_x + largura_box, margem_y + altura_box),
        radius=12,
        fill=COR_FUNDO_PILL,
        outline=COR_BORDA_PILL,
        width=2,
    )
    # Barra vertical ciano à esquerda
    draw.rounded_rectangle(
        (margem_x + 12, margem_y + 12, margem_x + 18, margem_y + altura_box - 12),
        radius=3,
        fill=(*COR_CIANO, 255),
    )

    draw.text((margem_x + 30, margem_y + 10), capitulo_label.upper(), font=f_titulo, fill=(255, 255, 255, 250))
    if metrica_label.strip():
        draw.text((margem_x + 30, margem_y + 18 + h1), metrica_label.upper(), font=f_sub, fill=(*COR_CIANO, 240))

    img.save(destino_png)
    return destino_png


def gerar_thumbnail_espacial(
    imagem_base: Path,
    destino_jpg: Path,
    texto_curto: str,
    selo: str = "SUBSOLO CÓSMICO",
    cor_destaque_hex: str = "#47D7FF",
    credito_rodape: str = "",
) -> Path:
    """Gera thumbnail 1280x720 limpa estilo JWST/NASA com no máximo 3 palavras."""
    destino_jpg.parent.mkdir(parents=True, exist_ok=True)
    palavras = [p for p in texto_curto.strip().upper().split() if p][:3]
    if not palavras:
        palavras = ["UNIVERSO", "REAL"]

    base = Image.open(imagem_base).convert("RGBA")
    # Crop centralizado mantendo proporção 16:9
    tw, th = 1280, 720
    ratio_src = base.width / max(base.height, 1)
    ratio_dst = tw / th
    if ratio_src > ratio_dst:
        nova_larg = int(base.height * ratio_dst)
        esq = (base.width - nova_larg) // 2
        base = base.crop((esq, 0, esq + nova_larg, base.height))
    else:
        nova_alt = int(base.width / ratio_dst)
        topo = (base.height - nova_alt) // 2
        base = base.crop((0, topo, base.width, topo + nova_alt))
    base = base.resize((tw, th), Image.Resampling.LANCZOS)

    # Gradiente escuro à esquerda para máxima legibilidade
    overlay = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ov_draw = ImageDraw.Draw(overlay, "RGBA")
    for x in range(int(tw * 0.72)):
        t = 1.0 - (x / (tw * 0.72))
        alpha = int(225 * (t ** 1.35))
        ov_draw.line([(x, 0), (x, th)], fill=(3, 6, 14, alpha))
    base = Image.alpha_composite(base, overlay)

    draw = ImageDraw.Draw(base, "RGBA")
    hex_limpo = cor_destaque_hex.lstrip("#")
    cor_destaque = (
        int(hex_limpo[0:2], 16),
        int(hex_limpo[2:4], 16),
        int(hex_limpo[4:6], 16),
    ) if len(hex_limpo) == 6 else COR_CIANO

    # Selo discreto no topo esquerdo
    f_selo = _carregar_fonte(FONTES_CANDIDATAS_MONO, 22)
    sb = draw.textbbox((0, 0), selo.upper(), font=f_selo)
    sw, sh = sb[2] - sb[0], sb[3] - sb[1]
    draw.rounded_rectangle((62, 58, 62 + sw + 28, 58 + sh + 16), radius=8, fill=(8, 16, 28, 220), outline=(*cor_destaque, 200), width=2)
    draw.text((76, 65), selo.upper(), font=f_selo, fill=(*cor_destaque, 255))

    # Título gigante (máx 3 palavras, última palavra destacada em ciano)
    f_titulo = _carregar_fonte(FONTES_CANDIDATAS_BOLD, 88)
    linhas: list[str]
    if len(palavras) == 3:
        linhas = [f"{palavras[0]} {palavras[1]}", palavras[2]]
    else:
        linhas = palavras

    y = 220 if len(linhas) == 2 else 280
    for idx, linha in enumerate(linhas):
        cor = (*cor_destaque, 255) if idx == len(linhas) - 1 else (255, 255, 255, 255)
        draw.text((64, y + 6), linha, font=f_titulo, fill=(0, 0, 0, 195))
        draw.text((62, y), linha, font=f_titulo, fill=cor)
        y += 100

    # Barra fina ciano abaixo do título
    draw.rounded_rectangle((62, y + 18, 240, y + 28), radius=4, fill=(*cor_destaque, 255))

    if credito_rodape.strip():
        f_cred = _carregar_fonte(FONTES_CANDIDATAS_MONO, 16)
        draw.text((62, th - 38), credito_rodape.strip(), font=f_cred, fill=(215, 225, 240, 185))

    base.convert("RGB").save(destino_jpg, "JPEG", quality=93, optimize=True)
    return destino_jpg


def renderizar_clipe_ken_burns(
    imagem_entrada: Path,
    saida_mp4: Path,
    duracao_seg: float,
    largura: int = 1920,
    altura: int = 1080,
    fps: int = 30,
    zoom_max: float = 1.12,
    escala_anti_jitter: int = 7680,
    modo_movimento: Literal["zoom_in", "zoom_out", "pan_lr", "pan_rl"] = "zoom_in",
    filtro_cor: str = "eq=contrast=1.10:brightness=-0.02:saturation=1.08",
    overlay_credito_png: Path | None = None,
    overlay_hud_png: Path | None = None,
) -> Path:
    """
    Renderiza um clipe Ken Burns sem tremor (anti-jitter) usando supersampling + cosseno em `on`.
    Sobrepõe opcionalmente crédito CC BY 4.0 e HUD de capítulo via PNGs transparentes.
    """
    saida_mp4.parent.mkdir(parents=True, exist_ok=True)
    total_frames = max(int(round(duracao_seg * fps)), fps)
    delta = max(zoom_max - 1.0, 0.02)

    if modo_movimento == "zoom_in":
        z_expr = f"1.0+{delta:.4f}*(0.5-0.5*cos(PI*on/{total_frames}))"
        x_expr = "iw/2-(iw/zoom/2)"
        y_expr = "ih/2-(ih/zoom/2)"
    elif modo_movimento == "zoom_out":
        z_expr = f"{zoom_max:.4f}-{delta:.4f}*(0.5-0.5*cos(PI*on/{total_frames}))"
        x_expr = "iw/2-(iw/zoom/2)"
        y_expr = "ih/2-(ih/zoom/2)"
    elif modo_movimento == "pan_lr":
        z_expr = f"{zoom_max:.4f}"
        x_expr = f"(iw-iw/zoom)*(0.5-0.5*cos(PI*on/{total_frames}))"
        y_expr = "ih/2-(ih/zoom/2)"
    else:  # pan_rl
        z_expr = f"{zoom_max:.4f}"
        x_expr = f"(iw-iw/zoom)*(0.5+0.5*cos(PI*on/{total_frames}))"
        y_expr = "ih/2-(ih/zoom/2)"

    # Supersampling garante sub-pixel suave antes do zoompan
    pre_scale = (
        f"scale={escala_anti_jitter}:-2:flags=lanczos,"
        f"crop='min(iw,ih*{largura}/{altura})':'min(ih,iw*{altura}/{largura})'"
    )
    zoom_filter = (
        f"zoompan=z='{z_expr}':x='{x_expr}':y='{y_expr}':"
        f"d={total_frames}:s={largura}x{altura}:fps={fps}"
    )

    inputs = ["-y", "-loop", "1", "-t", f"{duracao_seg:.2f}", "-i", str(imagem_entrada)]
    cadeia = [f"[0:v]{pre_scale},{zoom_filter},{filtro_cor},format=yuv420p[base]"]
    atual = "[base]"
    idx = 1

    if overlay_hud_png and overlay_hud_png.exists():
        inputs.extend(["-i", str(overlay_hud_png)])
        cadeia.append(f"{atual}[{idx}:v]overlay=0:0:format=auto[v_hud]")
        atual = "[v_hud]"
        idx += 1

    if overlay_credito_png and overlay_credito_png.exists():
        inputs.extend(["-i", str(overlay_credito_png)])
        cadeia.append(f"{atual}[{idx}:v]overlay=0:0:format=auto[v_cred]")
        atual = "[v_cred]"
        idx += 1

    cmd = [
        "ffmpeg",
        *inputs,
        "-filter_complex",
        ";".join(cadeia),
        "-map",
        atual,
        "-t",
        f"{duracao_seg:.2f}",
        "-r",
        str(fps),
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "20",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(saida_mp4),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    return saida_mp4


def criar_overlay_hook_short(
    texto_hook: str,
    caminho_saida: str,
    largura: int = 1080,
    altura: int = 1920,
) -> str:
    """
    Gera PNG transparente com headline de alto contraste no topo da tela
    para os primeiros 3 segundos do Short (trava o dedo no feed).
    """
    from PIL import Image, ImageDraw, ImageFont

    img = Image.new("RGBA", (largura, altura), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fonte = None
    for fpath in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        if Path(fpath).exists():
            fonte = ImageFont.truetype(fpath, 64)
            break
    if fonte is None:
        fonte = ImageFont.load_default()

    txt = (texto_hook or "SEGREDO DO ESPAÇO").strip().upper()[:28]
    bbox = draw.textbbox((0, 0), txt, font=fonte)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]

    pad_x, pad_y = 44, 24
    cx = largura // 2
    y_top = 210
    box = [cx - tw // 2 - pad_x, y_top, cx + tw // 2 + pad_x, y_top + th + pad_y * 2]

    # Fundo escuro translúcido + borda ciano espacial
    draw.rounded_rectangle(box, radius=22, fill=(7, 14, 28, 225), outline=(56, 189, 248, 255), width=5)
    # Texto branco com sombra
    tx = cx - tw // 2
    ty = y_top + pad_y - 4
    draw.text((tx + 3, ty + 3), txt, font=fonte, fill=(0, 0, 0, 220))
    draw.text((tx, ty), txt, font=fonte, fill=(255, 255, 255, 255))

    Path(caminho_saida).parent.mkdir(parents=True, exist_ok=True)
    img.save(caminho_saida, "PNG")
    return caminho_saida
