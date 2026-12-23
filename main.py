from __future__ import annotations

import argparse
import asyncio
import importlib
import json
import random
import subprocess
import time
from pathlib import Path
from typing import Any

from src.capturador_nasa import (
    MidiaEspacial,
    buscar_midia_nasa,
    criar_imagem_espacial_teste_offline,
    formatar_bloco_creditos,
)
from src.gerador_roteiro_espacial import montar_capitulos_descricao, obter_roteiro
from src.motor_visual_espacial import (
    gerar_overlay_credito_cc_by,
    gerar_overlay_hud_capitulo,
    gerar_thumbnail_espacial,
    renderizar_clipe_ken_burns,
)

MODOS_MOVIMENTO = ("zoom_in", "pan_lr", "zoom_out", "pan_rl")


def _as_dict(valor: Any) -> dict[str, Any]:
    return valor if isinstance(valor, dict) else {}


def carregar_config(caminho: Path = Path("config/nicho.json")) -> dict[str, Any]:
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    return _as_dict(dados)


def _obter_duracao_audio(caminho_audio: Path) -> float:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(caminho_audio),
    ]
    res = subprocess.run(cmd, check=True, capture_output=True, text=True)
    return max(float(res.stdout.strip()), 1.0)


def _sintetizar_narracao_edge_tts(
    texto: str,
    saida_mp3: Path,
    voz: str = "pt-BR-AntonioNeural",
    velocidade: str = "+0%",
    tom: str = "-2Hz",
) -> float | None:
    """Gera narração em PT-BR com edge-tts e retorna a duração real em segundos."""
    texto_limpo = " ".join(texto.strip().split())
    if not texto_limpo:
        return None
    saida_mp3.parent.mkdir(parents=True, exist_ok=True)
    try:
        edge_tts = importlib.import_module("edge_tts")
    except ImportError:
        print("    [AVISO] edge-tts não instalado; seguindo sem narração.")
        return None

    async def _gerar() -> None:
        com = edge_tts.Communicate(texto_limpo, voice=voz, rate=velocidade, pitch=tom)
        await com.save(str(saida_mp3))

    try:
        asyncio.run(_gerar())
        if saida_mp3.exists() and saida_mp3.stat().st_size > 1_000:
            return _obter_duracao_audio(saida_mp3)
    except Exception as exc:
        print(f"    [AVISO] Falha ao gerar áudio edge-tts: {exc}")
    return None


def _concatenar_arquivos(arquivos: list[Path], saida: Path, copiar_codec: bool = True) -> Path:
    saida.parent.mkdir(parents=True, exist_ok=True)
    if len(arquivos) == 1:
        saida.write_bytes(arquivos[0].read_bytes())
        return saida
    lista_txt = saida.with_suffix(".concat.txt")
    linhas = [f"file '{c.resolve()}'" for c in arquivos]
    lista_txt.write_text("\n".join(linhas), encoding="utf-8")
    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lista_txt)]
    if copiar_codec:
        cmd.extend(["-c", "copy"])
    cmd.append(str(saida))
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    lista_txt.unlink(missing_ok=True)
    return saida


def _escolher_musica_fundo(pasta_musicas: Path) -> Path | None:
    if not pasta_musicas.exists() or not pasta_musicas.is_dir():
        return None
    candidatas = [
        p for p in pasta_musicas.iterdir()
        if p.is_file() and p.suffix.lower() in {".mp3", ".m4a", ".wav", ".ogg"}
    ]
    if not candidatas:
        return None
    return random.choice(candidatas)


def _mixar_audio_no_video(
    video_mudo: Path,
    video_saida: Path,
    narracao_mp3: Path | None,
    musica_fundo: Path | None,
    volume_musica: float = 0.12,
) -> Path:
    """Combina vídeo + narração + música royalty-free opcional."""
    if not narracao_mp3 and not musica_fundo:
        video_saida.write_bytes(video_mudo.read_bytes())
        return video_saida

    video_saida.parent.mkdir(parents=True, exist_ok=True)
    if narracao_mp3 and musica_fundo:
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            str(video_mudo),
            "-i",
            str(narracao_mp3),
            "-stream_loop",
            "-1",
            "-i",
            str(musica_fundo),
            "-filter_complex",
            f"[1:a]volume=1.0[voz];[2:a]volume={volume_musica:.2f}[bgm];[voz][bgm]amix=inputs=2:duration=first:dropout_transition=2[aout]",
            "-map",
            "0:v:0",
            "-map",
            "[aout]",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            "-movflags",
            "+faststart",
            str(video_saida),
        ]
    elif narracao_mp3:
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            str(video_mudo),
            "-i",
            str(narracao_mp3),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            "-movflags",
            "+faststart",
            str(video_saida),
        ]
    else:
        assert musica_fundo is not None
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            str(video_mudo),
            "-stream_loop",
            "-1",
            "-i",
            str(musica_fundo),
            "-filter_complex",
            f"[1:a]volume={volume_musica:.2f}[aout]",
            "-map",
            "0:v:0",
            "-map",
            "[aout]",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            "-movflags",
            "+faststart",
            str(video_saida),
        ]

    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    return video_saida


def _publicar_no_youtube(
    video_final: Path,
    thumb_final: Path | None,
    titulo: str,
    descricao: str,
    tags: list[str],
    eh_short: bool,
    cfg: dict[str, Any],
) -> str | None:
    """Chama src.youtube_uploader.fazer_upload_youtube usando a assinatura padrão do repositório."""
    try:
        mod = importlib.import_module("src.youtube_uploader")
        uploader = getattr(mod, "fazer_upload_youtube", None)
        if not callable(uploader):
            print("    [AVISO] fazer_upload_youtube não encontrada em src.youtube_uploader.")
            return None
    except ImportError:
        print("    [AVISO] src.youtube_uploader ausente neste ambiente; pulando upload.")
        return None

    yt_id = uploader(
        caminho_arquivo=str(video_final),
        titulo=titulo,
        descricao=descricao,
        tags=tags,
        eh_short=eh_short,
        cfg=cfg,
        caminho_thumb=str(thumb_final) if (thumb_final and thumb_final.exists() and not eh_short) else None,
    )
    return str(yt_id) if yt_id else None


def executar_pipeline(
    modo: str,
    pasta_saida: Path,
    teste_offline: bool = False,
    publicar: bool = True,
) -> dict[str, Any]:
    cfg = carregar_config()
    cfg_cap = _as_dict(cfg.get("captura"))
    cfg_ed = _as_dict(cfg.get("edicao"))
    cfg_th = _as_dict(cfg.get("thumbnail"))
    cfg_nar = _as_dict(cfg.get("narracao"))
    cfg_meta = _as_dict(cfg.get("metadados"))

    eh_longo = modo == "longo"
    raw_res = cfg_ed.get("resolucao_longo" if eh_longo else "resolucao_short")
    res_padrao = [1920, 1080] if eh_longo else [1080, 1920]
    res = raw_res if isinstance(raw_res, list) and len(raw_res) == 2 else res_padrao
    largura, altura = int(res[0]), int(res[1])
    fps = int(cfg_ed.get("fps", 30))
    zoom_max = float(cfg_ed.get("zoom_max_ken_burns", 1.12))
    escala_aj = int(
        cfg_ed.get(
            "escala_anti_jitter_longo" if eh_longo else "escala_anti_jitter_short",
            7680 if eh_longo else 4320,
        )
    )
    filtro_cor = str(cfg_ed.get("filtro_cor", "eq=contrast=1.10:brightness=-0.02:saturation=1.08"))
    ativar_tts = bool(cfg_nar.get("ativar_edge_tts", True)) and not teste_offline
    voz_tts = str(cfg_nar.get("voz_edge_tts", "pt-BR-AntonioNeural"))
    vel_tts = str(cfg_nar.get("velocidade", "+0%"))
    tom_tts = str(cfg_nar.get("tom", "-2Hz"))
    pasta_musicas = Path(str(cfg_ed.get("pasta_musicas", "assets/musicas")))
    vol_musica_voz = float(cfg_ed.get("volume_musica_com_voz", 0.12))
    vol_musica_sem_voz = float(cfg_ed.get("volume_musica_sem_voz", 0.42))

    roteiro = obter_roteiro(modo, cfg, permitir_api=not teste_offline)
    raw_caps = roteiro.get("capitulos")
    capitulos: list[dict[str, Any]] = [c for c in raw_caps if isinstance(c, dict)] if isinstance(raw_caps, list) else []

    pasta_tmp = pasta_saida / f"tmp_{modo}"
    pasta_midia = pasta_tmp / "midia"
    pasta_clipes = pasta_tmp / "clipes"
    pasta_audios = pasta_tmp / "audios"
    pasta_midia.mkdir(parents=True, exist_ok=True)
    pasta_clipes.mkdir(parents=True, exist_ok=True)
    pasta_audios.mkdir(parents=True, exist_ok=True)

    midias_usadas: list[MidiaEspacial] = []
    clipes_mp4: list[Path] = []
    audios_mp3: list[Path] = []
    duracoes_reais: list[float] = []

    duracao_padrao_cap = 3.0 if teste_offline else (
        max(45.0, float(cfg_ed.get("duracao_alvo_longo_seg", 720)) / max(len(capitulos), 1))
        if eh_longo
        else float(cfg_ed.get("duracao_alvo_short_seg", 28))
    )

    for idx, cap in enumerate(capitulos):
        # 1) Áudio primeiro para que a imagem fique 100% sincronizada com a fala
        duracao_cap = duracao_padrao_cap
        if ativar_tts:
            audio_cap = pasta_audios / f"cap_{idx+1:02d}.mp3"
            dur_tts = _sintetizar_narracao_edge_tts(
                str(cap.get("narracao", "")),
                audio_cap,
                voz=voz_tts,
                velocidade=vel_tts,
                tom=tom_tts,
            )
            if dur_tts is not None:
                audios_mp3.append(audio_cap)
                duracao_cap = dur_tts + 0.35
        duracoes_reais.append(duracao_cap)

        # 2) Mídia espacial real da NASA Image Library com query específica do capítulo
        if teste_offline:
            midia = criar_imagem_espacial_teste_offline(
                pasta_midia / f"cap_{idx+1}.jpg",
                largura=largura,
                altura=altura,
                semente=100 + idx,
                titulo=str(cap.get("titulo", f"Cena {idx+1}")),
            )
        else:
            query = str(cap.get("query_nasa", "Pale Blue Dot Voyager 1"))
            midia = buscar_midia_nasa(query, pasta_midia, cfg_cap)
            if midia is None:
                midia = criar_imagem_espacial_teste_offline(
                    pasta_midia / f"fallback_{idx+1}.jpg",
                    largura=largura,
                    altura=altura,
                    semente=200 + idx,
                    titulo=str(cap.get("titulo", f"Cena {idx+1}")),
                )
        midias_usadas.append(midia)

        ov_credito = gerar_overlay_credito_cc_by(
            pasta_tmp / f"cred_{idx+1}.png",
            largura,
            altura,
            midia.credito_texto,
        )
        ov_hud = gerar_overlay_hud_capitulo(
            pasta_tmp / f"hud_{idx+1}.png",
            largura,
            altura,
            capitulo_label=f"CAP. {idx+1:02d} · {cap.get('titulo', '')}" if eh_longo else str(cap.get("titulo", "DESTAQUE")),
            metrica_label=str(cap.get("hud_metrica", "")),
        )
        mov = MODOS_MOVIMENTO[idx % len(MODOS_MOVIMENTO)]
        clipe_out = pasta_clipes / f"clipe_{idx+1:02d}.mp4"
        renderizar_clipe_ken_burns(
            imagem_entrada=Path(midia.caminho_local),
            saida_mp4=clipe_out,
            duracao_seg=duracao_cap,
            largura=largura,
            altura=altura,
            fps=fps,
            zoom_max=zoom_max,
            escala_anti_jitter=escala_aj if not teste_offline else max(largura * 2, 2160),
            modo_movimento=mov,  # type: ignore[arg-type]
            filtro_cor=filtro_cor,
            overlay_credito_png=ov_credito,
            overlay_hud_png=ov_hud,
        )
        clipes_mp4.append(clipe_out)

    video_mudo = pasta_tmp / f"subsolo_cosmico_{modo}_mudo.mp4"
    _concatenar_arquivos(clipes_mp4, video_mudo, copiar_codec=True)

    narracao_final: Path | None = None
    if audios_mp3:
        narracao_final = pasta_tmp / f"subsolo_cosmico_{modo}_voz.mp3"
        _concatenar_arquivos(audios_mp3, narracao_final, copiar_codec=True)

    musica_fundo = None if teste_offline else _escolher_musica_fundo(pasta_musicas)
    video_final = pasta_saida / f"subsolo_cosmico_{modo}.mp4"
    _mixar_audio_no_video(
        video_mudo=video_mudo,
        video_saida=video_final,
        narracao_mp3=narracao_final,
        musica_fundo=musica_fundo,
        volume_musica=vol_musica_voz if narracao_final else vol_musica_sem_voz,
    )

    thumb_final = pasta_saida / f"subsolo_cosmico_{modo}_thumb.jpg"
    gerar_thumbnail_espacial(
        imagem_base=Path(midias_usadas[0].caminho_local),
        destino_jpg=thumb_final,
        texto_curto=str(roteiro.get("thumbnail_texto", "UNIVERSO REAL")),
        selo=str(cfg_th.get("selo", "SUBSOLO CÓSMICO")),
        cor_destaque_hex=str(cfg_th.get("cor_destaque", "#47D7FF")),
        credito_rodape=midias_usadas[0].credito_texto,
    )

    titulo = str(roteiro.get("titulo", "Subsolo Cósmico"))
    descricao_partes = [
        titulo,
        "",
        str(cfg_meta.get("descricao_rodape", "")),
    ]
    if eh_longo:
        dur_media = sum(duracoes_reais) / max(len(duracoes_reais), 1)
        descricao_partes.extend(["", montar_capitulos_descricao(capitulos, dur_media)])
    if not eh_longo:
        raw_hash = cfg_meta.get("hashtags_shorts")
        hashtags = [str(h) for h in raw_hash] if isinstance(raw_hash, list) else ["#Shorts", "#astronomia"]
        descricao_partes.extend(["", " ".join(hashtags)])
    descricao_partes.extend(["", formatar_bloco_creditos(midias_usadas)])
    descricao = "\n".join(descricao_partes)

    raw_tags = cfg_meta.get("tags_base")
    tags = [str(t) for t in raw_tags] if isinstance(raw_tags, list) else ["subsolo cosmico", "astronomia", "nasa"]

    youtube_id: str | None = None
    if publicar and not teste_offline:
        youtube_id = _publicar_no_youtube(
            video_final=video_final,
            thumb_final=thumb_final,
            titulo=titulo,
            descricao=descricao,
            tags=tags,
            eh_short=not eh_longo,
            cfg=cfg,
        )

    metadados: dict[str, Any] = {
        "modo": modo,
        "titulo": titulo,
        "thumbnail_texto": roteiro.get("thumbnail_texto"),
        "video_final": str(video_final),
        "thumbnail_final": str(thumb_final),
        "descricao": descricao,
        "qtd_capitulos": len(capitulos),
        "duracao_aprox_seg": round(sum(duracoes_reais), 2),
        "com_narracao_tts": narracao_final is not None,
        "com_musica_fundo": musica_fundo is not None,
        "youtube_id": youtube_id,
    }
    meta_path = pasta_saida / f"subsolo_cosmico_{modo}_meta.json"
    meta_path.write_text(json.dumps(metadados, ensure_ascii=False, indent=2), encoding="utf-8")
    return metadados


def _resolver_modo_auto(cfg: dict[str, Any]) -> str:
    """Resolve --modo auto respeitando limites diários sem depender de banco externo."""
    hoje = time.strftime("%Y-%m-%d", time.gmtime())
    hist_path = Path("data/historico_execucao_v3.json")
    hist: dict[str, Any] = {}
    if hist_path.exists():
        try:
            dados = json.loads(hist_path.read_text(encoding="utf-8"))
            if isinstance(dados, dict):
                hist = dados
        except (OSError, json.JSONDecodeError):
            hist = {}

    raw_dia = hist.get(hoje)
    dia_info: dict[str, Any] = dict(raw_dia) if isinstance(raw_dia, dict) else {"longo": 0, "short": 0}
    longos_hoje = int(dia_info.get("longo", 0))
    shorts_hoje = int(dia_info.get("short", 0))

    limites = _as_dict(cfg.get("limites"))
    max_longos = int(limites.get("max_longos_dia", 1))
    max_shorts = int(limites.get("max_shorts_dia", 2))

    if longos_hoje < max_longos:
        escolha = "longo"
        dia_info["longo"] = longos_hoje + 1
    elif shorts_hoje < max_shorts:
        escolha = "short"
        dia_info["short"] = shorts_hoje + 1
    else:
        escolha = "short"

    hist[hoje] = dia_info
    hist_path.parent.mkdir(parents=True, exist_ok=True)
    hist_path.write_text(json.dumps(hist, ensure_ascii=False, indent=2), encoding="utf-8")
    return escolha


def main() -> None:
    parser = argparse.ArgumentParser(description="Motor v3 Espacial — Subsolo Cósmico")
    parser.add_argument("--modo", choices=["auto", "longo", "short", "shorts", "teste"], default="auto")
    parser.add_argument("--saida", default="saida_v3", help="Pasta de saída.")
    parser.add_argument("--sem-upload", action="store_true", help="Gera o vídeo sem publicar no YouTube.")
    args = parser.parse_args()

    pasta = Path(args.saida)
    pasta.mkdir(parents=True, exist_ok=True)

    modo = str(args.modo)
    if modo == "shorts":
        modo = "short"
    elif modo == "auto":
        modo = _resolver_modo_auto(carregar_config())
        print(f"[auto] Modo selecionado para esta execução: {modo}")

    if modo == "teste":
        res_longo = executar_pipeline("longo", pasta, teste_offline=True, publicar=False)
        res_short = executar_pipeline("short", pasta, teste_offline=True, publicar=False)
        print(json.dumps({"longo": res_longo, "short": res_short}, ensure_ascii=False, indent=2))
    else:
        res = executar_pipeline(modo, pasta, teste_offline=False, publicar=not args.sem_upload)
        print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
