"""
Legendador Karaokê Palavra-por-Palavra v5 — Subsolo Cósmico.

Usa edge-tts com boundary="WordBoundary" para sincronizar cada palavra falada
e gera arquivo ASS com destaque ativo (cor ouro #FFD400 + leve zoom 108%)
tanto para Shorts (9:16) quanto para Vídeos Longos (16:9).
"""

from __future__ import annotations

import asyncio
import importlib
import subprocess
from pathlib import Path
from typing import Any


def _hex_para_ass_bgr(hex_cor: str, padrao: str = "&H0000D4FF&") -> str:
    limpo = hex_cor.strip().lstrip("#")
    if len(limpo) != 6:
        return padrao
    try:
        r = limpo[0:2].upper()
        g = limpo[2:4].upper()
        b = limpo[4:6].upper()
        return f"&H00{b}{g}{r}&"
    except Exception:
        return padrao


def _formatar_tempo_ass(segundos: float) -> str:
    seg = max(0.0, float(segundos))
    h = int(seg // 3600)
    m = int((seg % 3600) // 60)
    s = seg % 60.0
    cs = int(round((s - int(s)) * 100))
    s_int = int(s)
    if cs >= 100:
        cs = 0
        s_int += 1
    if s_int >= 60:
        s_int = 0
        m += 1
    return f"{h}:{m:02d}:{s_int:02d}.{cs:02d}"


def _escapar_ass(texto: str) -> str:
    return (
        texto.replace("\\", "\\\\")
        .replace("{", "(")
        .replace("}", ")")
        .replace("\n", " ")
        .strip()
    )


def _obter_duracao_mp3(caminho: Path) -> float:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(caminho),
    ]
    res = subprocess.run(cmd, check=True, capture_output=True, text=True)
    return max(float(res.stdout.strip()), 0.5)


def gerar_palavras_estimadas(texto: str, duracao_seg: float, offset_inicial: float = 0.0) -> list[dict[str, Any]]:
    """Fallback proporcional quando WordBoundary não é retornado (ex.: teste offline)."""
    palavras = [p for p in texto.strip().split() if p]
    if not palavras:
        return []
    pesos = [max(len(p), 2) for p in palavras]
    soma_pesos = float(sum(pesos))
    cursor = float(offset_inicial)
    saida: list[dict[str, Any]] = []
    for pal, peso in zip(palavras, pesos):
        dur = max((peso / soma_pesos) * duracao_seg, 0.08)
        saida.append({"inicio": cursor, "fim": cursor + dur, "texto": pal})
        cursor += dur
    return saida


def sintetizar_narracao_com_palavras(
    texto: str,
    saida_mp3: Path,
    voz: str = "pt-BR-AntonioNeural",
    velocidade: str = "+0%",
    tom: str = "-2Hz",
    offset_global_seg: float = 0.0,
) -> tuple[float | None, list[dict[str, Any]]]:
    """
    Gera áudio MP3 via edge-tts capturando WordBoundary por palavra.
    Retorna (duracao_real_seg, lista_palavras_com_timestamps).
    """
    texto_limpo = " ".join(texto.strip().split())
    if not texto_limpo:
        return None, []
    saida_mp3.parent.mkdir(parents=True, exist_ok=True)
    try:
        edge_tts = importlib.import_module("edge_tts")
    except ImportError:
        print("    [AVISO] edge-tts não instalado; seguindo sem narração.")
        return None, []

    palavras_brutas: list[dict[str, Any]] = []

    async def _run() -> None:
        com = edge_tts.Communicate(
            texto_limpo,
            voice=voz,
            rate=velocidade,
            pitch=tom,
            boundary="WordBoundary",
        )
        with open(saida_mp3, "wb") as f_audio:
            async for chunk in com.stream():
                if not isinstance(chunk, dict):
                    continue
                tipo = chunk.get("type")
                if tipo == "audio":
                    dados = chunk.get("data")
                    if isinstance(dados, (bytes, bytearray)):
                        f_audio.write(dados)
                elif tipo == "WordBoundary":
                    raw_off = chunk.get("offset")
                    raw_dur = chunk.get("duration")
                    raw_txt = chunk.get("text")
                    if isinstance(raw_off, (int, float)) and isinstance(raw_dur, (int, float)):
                        palavra = str(raw_txt or "").strip()
                        if palavra:
                            ini = float(raw_off) / 10_000_000.0 + offset_global_seg
                            dur = max(float(raw_dur) / 10_000_000.0, 0.08)
                            palavras_brutas.append(
                                {
                                    "inicio": ini,
                                    "fim": ini + dur,
                                    "texto": palavra,
                                }
                            )

    try:
        asyncio.run(_run())
        if saida_mp3.exists() and saida_mp3.stat().st_size > 1_000:
            dur_real = _obter_duracao_mp3(saida_mp3)
            if not palavras_brutas:
                palavras_brutas = gerar_palavras_estimadas(
                    texto_limpo, dur_real, offset_inicial=offset_global_seg
                )
            return dur_real, palavras_brutas
    except Exception as exc:
        print(f"    [AVISO] Falha ao gerar áudio/timestamps edge-tts: {exc}")
    return None, []


def gerar_arquivo_ass_karaoke(
    palavras: list[dict[str, Any]],
    destino_ass: Path,
    largura: int = 1920,
    altura: int = 1080,
    cor_destaque_hex: str = "#FFD400",
    cor_base_hex: str = "#FFFFFF",
    palavras_por_bloco: int | None = None,
) -> Path:
    """
    Gera arquivo ASS com destaque palavra-por-palavra (karaokê ativo)
    calibrado para 1080x1920 (Short) ou 1920x1080 (Longo).
    """
    destino_ass.parent.mkdir(parents=True, exist_ok=True)
    eh_vertical = altura > largura

    cor_ativo = _hex_para_ass_bgr(cor_destaque_hex, "&H0000D4FF&")
    cor_base = _hex_para_ass_bgr(cor_base_hex, "&H00FFFFFF&")

    if palavras_por_bloco is None:
        palavras_por_bloco = 4 if eh_vertical else 7

    tam_fonte = 72 if eh_vertical else 56
    outline = 5 if eh_vertical else 4
    shadow = 3 if eh_vertical else 2
    margin_v = 360 if eh_vertical else 78
    margin_lr = 64 if eh_vertical else 120

    cabecalho = [
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {largura}",
        f"PlayResY: {altura}",
        "WrapStyle: 2",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, "
        "Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Default,DejaVu Sans,{tam_fonte},{cor_base},{cor_ativo},&H00000000&,&H96000000&,"
        f"-1,0,0,0,100,100,0,0,1,{outline},{shadow},2,{margin_lr},{margin_lr},{margin_v},1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]

    eventos: list[str] = []
    # Agrupa palavras em blocos curtos respeitando pausas naturais > 0.65s
    blocos: list[list[dict[str, Any]]] = []
    bloco_atual: list[dict[str, Any]] = []
    for p in palavras:
        if bloco_atual:
            pausa = float(p["inicio"]) - float(bloco_atual[-1]["fim"])
            if len(bloco_atual) >= palavras_por_bloco or pausa > 0.65:
                blocos.append(bloco_atual)
                bloco_atual = []
        bloco_atual.append(p)
    if bloco_atual:
        blocos.append(bloco_atual)

    for bloco in blocos:
        for i_ativa, pal_ativa in enumerate(bloco):
            t_ini = float(pal_ativa["inicio"])
            if i_ativa + 1 < len(bloco):
                t_fim = max(float(bloco[i_ativa + 1]["inicio"]), t_ini + 0.06)
            else:
                t_fim = max(float(pal_ativa["fim"]), t_ini + 0.12)

            partes: list[str] = []
            for j, item in enumerate(bloco):
                txt = _escapar_ass(str(item["texto"]))
                if eh_vertical:
                    txt = txt.upper()
                if j == i_ativa:
                    partes.append(f"{{\\c{cor_ativo}\\fscx108\\fscy108}}{txt}{{\\r}}")
                else:
                    partes.append(txt)

            linha_txt = " ".join(partes)
            eventos.append(
                f"Dialogue: 0,{_formatar_tempo_ass(t_ini)},{_formatar_tempo_ass(t_fim)},Default,,0,0,0,,{linha_txt}"
            )

    destino_ass.write_text("\n".join(cabecalho + eventos) + "\n", encoding="utf-8")
    return destino_ass
