"""
Motor Visual Espacial v5 — Subsolo Cósmico.

Upgrades v5:
- Thumbnail 1280x720 de ALTO CTR estilo Astrum Brasil / Desvende & Descubra:
  headline gigante auto-ajustada (110-136px), contorno preto grosso, contraste
  Branco + Amarelo Ouro (#FFD400) ou Vermelho Alerta (#FF3B30), selo editorial
  de descoberta e badge de escala numérica.
- Card visual de Escala/Dado Cinematográfico (1920x1080 / 1080x1920) para
  quebrar monotonia em vídeos longos.
- Overlay de Hook de alto contraste para os 3,4s iniciais do Short.
- Ken Burns anti-jitter + suporte a overlay de hook com enable='between(t,0,X)'.
"""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Literal

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

COR_CIANO = (71, 215, 255)
COR_OURO = (255, 212, 0)
COR_ALERTA = (255, 59, 48)
COR_BRANCO = (255, 255, 255)
COR_FUNDO_PILL = (8, 12, 22, 210)
COR_BORDA_PILL = (255, 212, 0, 165)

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


def _hex_para_rgb(hex_cor: str, padrao: tuple[int, int, int] = COR_OURO) -> tuple[int, int, int]:
    limpo = hex_cor.strip().lstrip("#")
    if len(limpo) != 6:
        return padrao
    try:
        return (int(limpo[0:2], 16), int(limpo[2:4], 16), int(limpo[4:6], 16))
    except ValueError:
        return padrao


def _ajustar_crop_cover(base: Image.Image, tw: int, th: int) -> Image.Image:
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
    return base.resize((tw, th), Image.Resampling.LANCZOS)


def gerar_overlay_credito_cc_by(
    destino_png: Path,
    largura: int,
    altura: int,
    credito_texto: str,
    posicao: Literal["bottom_left", "bottom_right"] = "bottom_right",
) -> Path:
    """Cria overlay discreto PNG com crédito NASA/ESA/Wikimedia."""
    destino_png.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGBA", (largura, altura), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img, "RGBA")

    eh_vertical = altura > largura
    tam_fonte = 18 if eh_vertical else 17
    fonte = _carregar_fonte(FONTES_CANDIDATAS_MONO, tam_fonte)

    texto = credito_texto.strip()[:52]
    bbox = draw.textbbox((0, 0), texto, font=fonte)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]

    pad_x, pad_y = 14, 8
    margem_x = 34
    margem_y = 26 if not eh_vertical else 72

    x0 = margem_x if posicao == "bottom_left" else largura - tw - (pad_x * 2) - margem_x
    y0 = altura - th - (pad_y * 2) - margem_y
    x1 = x0 + tw + (pad_x * 2)
    y1 = y0 + th + (pad_y * 2)

    draw.rounded_rectangle((x0, y0, x1, y1), radius=8, fill=(5, 9, 18, 175), outline=(255, 255, 255, 45), width=1)
    draw.text((x0 + pad_x, y0 + pad_y - 1), texto, font=fonte, fill=(218, 228, 242, 225))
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
    tam_titulo = 24 if eh_vertical else 22
    tam_sub = 19 if eh_vertical else 18
    f_titulo = _carregar_fonte(FONTES_CANDIDATAS_BOLD, tam_titulo)
    f_sub = _carregar_fonte(FONTES_CANDIDATAS_MONO, tam_sub)

    margem_x = 42
    margem_y = 95 if eh_vertical else 34

    cap_txt = capitulo_label.strip().upper()[:42]
    met_txt = metrica_label.strip().upper()[:44]

    b1 = draw.textbbox((0, 0), cap_txt, font=f_titulo)
    w1, h1 = b1[2] - b1[0], b1[3] - b1[1]

    w2, h2 = 0, 0
    if met_txt:
        b2 = draw.textbbox((0, 0), met_txt, font=f_sub)
        w2, h2 = b2[2] - b2[0], b2[3] - b2[1]

    largura_box = min(max(w1, w2) + 46, largura - (margem_x * 2))
    altura_box = h1 + (h2 + 10 if h2 else 0) + 26

    draw.rounded_rectangle(
        (margem_x, margem_y, margem_x + largura_box, margem_y + altura_box),
        radius=12,
        fill=COR_FUNDO_PILL,
        outline=COR_BORDA_PILL,
        width=2,
    )
    draw.rounded_rectangle(
        (margem_x + 12, margem_y + 12, margem_x + 18, margem_y + altura_box - 12),
        radius=3,
        fill=(*COR_OURO, 255),
    )

    draw.text((margem_x + 30, margem_y + 10), cap_txt, font=f_titulo, fill=(255, 255, 255, 250))
    if met_txt:
        draw.text((margem_x + 30, margem_y + 18 + h1), met_txt, font=f_sub, fill=(*COR_OURO, 245))

    img.save(destino_png)
    return destino_png


def gerar_thumbnail_espacial(
    imagem_base: Path,
    destino_jpg: Path,
    texto_curto: str,
    selo: str = "DESCOBERTA NASA",
    cor_destaque_hex: str = "#FFD400",
    credito_rodape: str = "",
    badge_escala: str = "",
) -> Path:
    """
    Gera thumbnail 1280x720 de ALTO CTR estilo Astrum Brasil / Desvende & Descubra:
    - Foto espacial realçada (contraste + saturação)
    - Vinheta escura à esquerda preservando o astro iluminado à direita
    - Selo de credibilidade/alerta no topo
    - Headline GIGANTE (2-3 linhas, até 132px) com contorno preto grosso
    - Badge de número/escala no rodapé esquerdo para disparar curiosidade
    """
    destino_jpg.parent.mkdir(parents=True, exist_ok=True)
    tw, th = 1280, 720

    base = Image.open(imagem_base).convert("RGB")
    base = _ajustar_crop_cover(base, tw, th)
    base = ImageEnhance.Contrast(base).enhance(1.22)
    base = ImageEnhance.Color(base).enhance(1.25)
    base_rgba = base.convert("RGBA")

    # Gradiente escuro cinematográfico à esquerda (deixa a direita brilhar)
    overlay = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ov_draw = ImageDraw.Draw(overlay, "RGBA")
    faixa_grad = int(tw * 0.78)
    for x in range(faixa_grad):
        t = 1.0 - (x / faixa_grad)
        alpha = int(242 * (t ** 1.28))
        ov_draw.line([(x, 0), (x, th)], fill=(4, 7, 15, alpha))
    # Vinheta sutil inferior
    for y in range(th - 120, th):
        t = (y - (th - 120)) / 120.0
        ov_draw.line([(0, y), (tw, y)], fill=(4, 7, 15, int(135 * t)))
    base_rgba = Image.alpha_composite(base_rgba, overlay)

    draw = ImageDraw.Draw(base_rgba, "RGBA")
    cor_destaque = _hex_para_rgb(cor_destaque_hex, COR_OURO)

    # Selo editorial no topo esquerdo (ex.: "JAMES WEBB 2026", "ESCALA REAL")
    selo_txt = (selo or "DESCOBERTA NASA").strip().upper()[:24]
    f_selo = _carregar_fonte(FONTES_CANDIDATAS_BOLD, 28)
    sb = draw.textbbox((0, 0), selo_txt, font=f_selo)
    sw, sh = sb[2] - sb[0], sb[3] - sb[1]
    draw.rounded_rectangle(
        (56, 48, 56 + sw + 34, 48 + sh + 20),
        radius=10,
        fill=(*COR_ALERTA, 245) if "ALERTA" in selo_txt or "MORTAL" in selo_txt else (*cor_destaque, 245),
    )
    cor_txt_selo = (255, 255, 255, 255) if ("ALERTA" in selo_txt or "MORTAL" in selo_txt) else (10, 14, 24, 255)
    draw.text((73, 56), selo_txt, font=f_selo, fill=cor_txt_selo)

    # Divide texto_curto em 2 ou 3 linhas fortes (máx ~14 chars por linha)
    palavras = [p for p in texto_curto.strip().upper().split() if p]
    if not palavras:
        palavras = ["O", "MONSTRO", "DO", "ESPAÇO"]

    linhas: list[str] = []
    linha_atual = ""
    for p in palavras:
        candidata = f"{linha_atual} {p}".strip()
        if len(candidata) <= 13 or not linha_atual:
            linha_atual = candidata
        else:
            linhas.append(linha_atual)
            linha_atual = p
    if linha_atual:
        linhas.append(linha_atual)
    linhas = linhas[:3]

    # Auto-ajuste da fonte gigante para caber confortavelmente em 68% da largura
    largura_max_texto = int(tw * 0.68)
    tam = 132 if len(linhas) <= 2 else 112
    f_titulo = _carregar_fonte(FONTES_CANDIDATAS_BOLD, tam)
    while tam > 72:
        f_titulo = _carregar_fonte(FONTES_CANDIDATAS_BOLD, tam)
        maior_w = max((draw.textbbox((0, 0), ln, font=f_titulo)[2] for ln in linhas), default=0)
        if maior_w <= largura_max_texto:
            break
        tam -= 6

    altura_linha = int(tam * 1.14)
    y_ini = 165 if len(linhas) == 3 else 205

    for idx, ln in enumerate(linhas):
        cor = (*cor_destaque, 255) if idx == len(linhas) - 1 else (255, 255, 255, 255)
        y_pos = y_ini + (idx * altura_linha)
        # Sombra profunda
        draw.text((62, y_pos + 9), ln, font=f_titulo, fill=(0, 0, 0, 225))
        # Texto com contorno preto espesso
        draw.text(
            (56, y_pos),
            ln,
            font=f_titulo,
            fill=cor,
            stroke_width=8,
            stroke_fill=(0, 0, 0, 255),
        )

    # Badge de escala / dado chocante no rodapé esquerdo
    y_badge = y_ini + (len(linhas) * altura_linha) + 26
    if badge_escala.strip():
        f_badge = _carregar_fonte(FONTES_CANDIDATAS_MONO, 30)
        b_txt = badge_escala.strip().upper()[:30]
        bb = draw.textbbox((0, 0), b_txt, font=f_badge)
        bw, bh = bb[2] - bb[0], bb[3] - bb[1]
        y_b = min(y_badge, th - bh - 56)
        draw.rounded_rectangle(
            (56, y_b, 56 + bw + 34, y_b + bh + 20),
            radius=10,
            fill=(8, 16, 30, 235),
            outline=(*cor_destaque, 235),
            width=3,
        )
        draw.text((73, y_b + 9), b_txt, font=f_badge, fill=(255, 255, 255, 255))
    else:
        draw.rounded_rectangle((56, min(y_badge, th - 64), 290, min(y_badge, th - 64) + 12), radius=5, fill=(*cor_destaque, 255))

    if credito_rodape.strip():
        f_cred = _carregar_fonte(FONTES_CANDIDATAS_MONO, 16)
        c_txt = credito_rodape.strip()[:44]
        cb = draw.textbbox((0, 0), c_txt, font=f_cred)
        cw = cb[2] - cb[0]
        draw.text((tw - cw - 28, th - 34), c_txt, font=f_cred, fill=(215, 225, 240, 175))

    base_rgba.convert("RGB").save(destino_jpg, "JPEG", quality=94, optimize=True)
    return destino_jpg


def gerar_card_estatistica_espacial(
    destino_jpg: Path,
    numero_destaque: str,
    rotulo: str,
    comparacao: str,
    largura: int = 1920,
    altura: int = 1080,
) -> Path:
    """
    Gera um slide cinematográfico de dado/escala (estilo documentário Astrum/Kurzgesagt)
    para intercalar no vídeo e quebrar fadiga visual.
    """
    destino_jpg.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (largura, altura), (5, 9, 20))
    draw = ImageDraw.Draw(img, "RGBA")

    # Fundo radial sutil azul/dourado
    cx, cy = largura // 2, altura // 2
    for r in range(min(largura, altura) // 2, 40, -18):
        t = 1.0 - (r / (min(largura, altura) / 2))
        cor_anel = (int(10 + 18 * t), int(22 + 34 * t), int(48 + 52 * t), 255)
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=cor_anel)

    # Estrelas discretas
    for i in range(110):
        sx = (i * 197 + 43) % largura
        sy = (i * 353 + 91) % altura
        rad = 1 if i % 4 else 2
        draw.ellipse((sx - rad, sy - rad, sx + rad, sy + rad), fill=(220, 235, 255, 140))

    eh_vertical = altura > largura
    f_num = _carregar_fonte(FONTES_CANDIDATAS_BOLD, 118 if not eh_vertical else 96)
    f_rot = _carregar_fonte(FONTES_CANDIDATAS_BOLD, 46 if not eh_vertical else 40)
    f_comp = _carregar_fonte(FONTES_CANDIDATAS_MONO, 30 if not eh_vertical else 28)

    num_txt = numero_destaque.strip().upper()[:22]
    rot_txt = rotulo.strip().upper()[:40]
    comp_txt = comparacao.strip()[:58]

    bn = draw.textbbox((0, 0), num_txt, font=f_num)
    nw, nh = bn[2] - bn[0], bn[3] - bn[1]
    br = draw.textbbox((0, 0), rot_txt, font=f_rot)
    rw, rh = br[2] - br[0], br[3] - br[1]
    bc = draw.textbbox((0, 0), comp_txt, font=f_comp)
    cw, ch = bc[2] - bc[0], bc[3] - bc[1]

    # Moldura HUD central
    box_w = min(max(nw, rw, cw) + 140, largura - 100)
    box_h = nh + rh + ch + 170
    x0, y0 = cx - box_w // 2, cy - box_h // 2
    draw.rounded_rectangle(
        (x0, y0, x0 + box_w, y0 + box_h),
        radius=26,
        fill=(7, 13, 26, 225),
        outline=(*COR_OURO, 220),
        width=4,
    )

    y_cur = y0 + 46
    draw.text((cx - nw // 2, y_cur), num_txt, font=f_num, fill=(*COR_OURO, 255))
    y_cur += nh + 28
    draw.text((cx - rw // 2, y_cur), rot_txt, font=f_rot, fill=(255, 255, 255, 250))
    y_cur += rh + 24
    draw.line([(cx - box_w // 3, y_cur), (cx + box_w // 3, y_cur)], fill=(*COR_CIANO, 180), width=3)
    y_cur += 22
    draw.text((cx - cw // 2, y_cur), comp_txt, font=f_comp, fill=(*COR_CIANO, 245))

    img.save(destino_jpg, "JPEG", quality=92)
    return destino_jpg


def criar_overlay_hook_short(
    texto_hook: str,
    caminho_saida: str | Path,
    largura: int = 1080,
    altura: int = 1920,
) -> Path:
    """
    Gera PNG transparente com headline de alto contraste no topo da tela
    para os primeiros 3,4 segundos do Short (trava o dedo no feed).
    """
    destino = Path(caminho_saida)
    img = Image.new("RGBA", (largura, altura), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img, "RGBA")

    txt = (texto_hook or "SEGREDO DO ESPAÇO").strip().upper()[:30]
    tam = 62
    fonte = _carregar_fonte(FONTES_CANDIDATAS_BOLD, tam)
    while tam > 40:
        fonte = _carregar_fonte(FONTES_CANDIDATAS_BOLD, tam)
        tw = draw.textbbox((0, 0), txt, font=fonte)[2]
        if tw <= largura - 140:
            break
        tam -= 4

    bbox = draw.textbbox((0, 0), txt, font=fonte)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]

    pad_x, pad_y = 38, 22
    cx = largura // 2
    y_top = 240
    box = (cx - tw // 2 - pad_x, y_top, cx + tw // 2 + pad_x, y_top + th + pad_y * 2)

    draw.rounded_rectangle(box, radius=20, fill=(8, 12, 24, 238), outline=(*COR_OURO, 255), width=5)
    tx = cx - tw // 2
    ty = y_top + pad_y - 4
    draw.text((tx + 3, ty + 3), txt, font=fonte, fill=(0, 0, 0, 225))
    draw.text((tx, ty), txt, font=fonte, fill=(*COR_OURO, 255))

    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(destino, "PNG")
    return destino


def renderizar_clipe_ken_burns(
    imagem_entrada: Path,
    saida_mp4: Path,
    duracao_seg: float,
    largura: int = 1920,
    altura: int = 1080,
    fps: int = 30,
    zoom_max: float = 1.14,
    escala_anti_jitter: int = 5760,
    modo_movimento: Literal["zoom_in", "zoom_out", "pan_lr", "pan_rl"] = "zoom_in",
    filtro_cor: str = "eq=contrast=1.12:brightness=-0.01:saturation=1.14",
    overlay_credito_png: Path | None = None,
    overlay_hud_png: Path | None = None,
    overlay_hook_png: Path | None = None,
    hook_duracao_seg: float = 3.4,
) -> Path:
    """
    Renderiza clipe Ken Burns suave (anti-jitter) com overlays opcionais de
    HUD, crédito CC BY 4.0 e hook inicial temporizado nos primeiros segundos.
    """
    saida_mp4.parent.mkdir(parents=True, exist_ok=True)
    duracao_seg = max(float(duracao_seg), 1.0)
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
    else:
        z_expr = f"{zoom_max:.4f}"
        x_expr = f"(iw-iw/zoom)*(0.5+0.5*cos(PI*on/{total_frames}))"
        y_expr = "ih/2-(ih/zoom/2)"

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

    if overlay_hook_png and overlay_hook_png.exists():
        inputs.extend(["-i", str(overlay_hook_png)])
        cadeia.append(
            f"{atual}[{idx}:v]overlay=0:0:format=auto:enable='between(t,0,{hook_duracao_seg:.2f})'[v_hook]"
        )
        atual = "[v_hook]"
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
        "veryfast",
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
