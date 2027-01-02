"""
Motor v5 Espacial ("Abismo Cinematográfico & Retenção Viral") — Subsolo Cósmico.

Novidades v5:
- Legendas karaokê palavra-por-palavra (destaque amarelo ouro #FFD400) queimadas
  em Shorts E Vídeos Longos via edge-tts WordBoundary + FFmpeg ASS.
- Overlay de gancho de alto contraste nos 3,4s iniciais dos Shorts.
- Múltiplas cenas reais NASA por capítulo nos Vídeos Longos (12+ cenas dinâmicas)
  + Card Cinematográfico de Escala/Estatística no meio do documentário.
- Thumbnail 1280x720 de Alto CTR (Astrum/Desvende style) com selo + badge numérico.
- Proteção anti-corte: vídeo sempre >= duração real da narração (+0,35s).
"""

from __future__ import annotations

import argparse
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
from src.legendador_cosmico import (
    gerar_arquivo_ass_karaoke,
    gerar_palavras_estimadas,
    sintetizar_narracao_com_palavras,
)
from src.motor_visual_espacial import (
    criar_overlay_hook_short,
    gerar_card_estatistica_espacial,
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


def _obter_duracao_midia(caminho: Path) -> float:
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
        p
        for p in pasta_musicas.iterdir()
        if p.is_file() and p.suffix.lower() in {".mp3", ".m4a", ".wav", ".ogg"}
    ]
    return random.choice(candidatas) if candidatas else None


def _finalizar_video_com_audio_e_legenda(
    video_mudo: Path,
    video_saida: Path,
    narracao_mp3: Path | None,
    musica_fundo: Path | None,
    arquivo_ass: Path | None,
    volume_musica: float = 0.13,
) -> Path:
    """
    Combina vídeo + narração + música royalty-free + queima legendas karaokê ASS.
    Aplica proteção anti-corte garantindo que o vídeo nunca encerre antes da voz.
    """
    video_saida.parent.mkdir(parents=True, exist_ok=True)

    dur_vid = _obter_duracao_midia(video_mudo)
    dur_voz = _obter_duracao_midia(narracao_mp3) if (narracao_mp3 and narracao_mp3.exists()) else 0.0
    extra_pad = max(0.0, (dur_voz + 0.35) - dur_vid)

    filtros_v: list[str] = []
    if extra_pad > 0.05:
        filtros_v.append(f"tpad=stop_mode=clone:stop_duration={extra_pad:.2f}")
    if arquivo_ass and arquivo_ass.exists():
        caminho_esc = (
            str(arquivo_ass.resolve())
            .replace("\\", "/")
            .replace(":", "\\:")
            .replace("=", "\\=")
            .replace("'", "\\'")
        )
        filtros_v.append(f"ass=filename='{caminho_esc}'")

    precisa_reencode_v = bool(filtros_v)
    cmd = ["ffmpeg", "-y", "-i", str(video_mudo)]
    filter_parts: list[str] = []

    if precisa_reencode_v:
        filter_parts.append(f"[0:v]{','.join(filtros_v)}[vout]")
        v_map = "[vout]"
    else:
        v_map = "0:v:0"

    a_map: str | None = None
    if narracao_mp3 and narracao_mp3.exists() and musica_fundo and musica_fundo.exists():
        cmd.extend(["-i", str(narracao_mp3), "-stream_loop", "-1", "-i", str(musica_fundo)])
        filter_parts.append(
            f"[1:a]volume=1.0[voz];[2:a]volume={volume_musica:.2f}[bgm];"
            f"[voz][bgm]amix=inputs=2:duration=first:dropout_transition=2[aout]"
        )
        a_map = "[aout]"
    elif narracao_mp3 and narracao_mp3.exists():
        cmd.extend(["-i", str(narracao_mp3)])
        a_map = "1:a:0"
    elif musica_fundo and musica_fundo.exists():
        cmd.extend(["-stream_loop", "-1", "-i", str(musica_fundo)])
        filter_parts.append(f"[1:a]volume={volume_musica:.2f}[aout]")
        a_map = "[aout]"

    if filter_parts:
        cmd.extend(["-filter_complex", ";".join(filter_parts)])

    cmd.extend(["-map", v_map])
    if a_map:
        cmd.extend(["-map", a_map])

    if precisa_reencode_v:
        cmd.extend(["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p"])
    else:
        cmd.extend(["-c:v", "copy"])

    if a_map:
        cmd.extend(["-c:a", "aac", "-b:a", "192k", "-shortest"])

    cmd.extend(["-movflags", "+faststart", str(video_saida)])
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
    try:
        mod = importlib.import_module("src.youtube_uploader")
        uploader = getattr(mod, "fazer_upload_youtube", None)
        if not callable(uploader):
            print("    [AVISO] fazer_upload_youtube não encontrada em src.youtube_uploader.")
            return None
    except ImportError as exc:
        print(f"    [ERRO] Falha ao importar src.youtube_uploader ({exc}); verifique requirements.txt.")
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
    cfg_leg = _as_dict(cfg.get("legendas"))
    cfg_meta = _as_dict(cfg.get("metadados"))

    eh_longo = modo == "longo"
    raw_res = cfg_ed.get("resolucao_longo" if eh_longo else "resolucao_short")
    res_padrao = [1920, 1080] if eh_longo else [1080, 1920]
    res = raw_res if isinstance(raw_res, list) and len(raw_res) == 2 else res_padrao
    largura, altura = int(res[0]), int(res[1])
    fps = int(cfg_ed.get("fps", 30))
    zoom_max = float(cfg_ed.get("zoom_max_ken_burns", 1.14))
    escala_aj = int(
        cfg_ed.get(
            "escala_anti_jitter_longo" if eh_longo else "escala_anti_jitter_short",
            5760 if eh_longo else 3240,
        )
    )
    filtro_cor = str(cfg_ed.get("filtro_cor", "eq=contrast=1.12:brightness=-0.01:saturation=1.14"))

    ativar_tts = bool(cfg_nar.get("ativar_edge_tts", True)) and not teste_offline
    voz_tts = str(cfg_nar.get("voz_edge_tts", "pt-BR-AntonioNeural"))
    vel_tts = str(cfg_nar.get("rate_longo" if eh_longo else "rate_short", "-4%" if eh_longo else "+10%"))
    tom_tts = str(cfg_nar.get("pitch_longo" if eh_longo else "pitch_short", "-2Hz" if eh_longo else "+0Hz"))

    ativar_leg = bool(cfg_leg.get("ativar", True))
    cor_leg = str(cfg_leg.get("cor_destaque", "#FFD400"))
    cor_base_leg = str(cfg_leg.get("cor_base", "#FFFFFF"))
    pal_por_linha = int(cfg_leg.get("palavras_por_linha_longo" if eh_longo else "palavras_por_linha_short", 7 if eh_longo else 4))

    pasta_musicas = Path(str(cfg_ed.get("pasta_musicas", "assets/musicas")))
    vol_musica_voz = float(cfg_ed.get("volume_musica_com_voz", 0.13))
    vol_musica_sem_voz = float(cfg_ed.get("volume_musica_sem_voz", 0.40))
    hook_seg = float(cfg_ed.get("mostrar_hook_topo_short_seg", 3.4))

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
    duracoes_capitulos: list[float] = []
    todas_palavras: list[dict[str, Any]] = []

    overlay_hook_short: Path | None = None
    if not eh_longo:
        hook_txt = str(roteiro.get("hook_topo", roteiro.get("thumbnail_texto", "SEGREDO DO ESPAÇO")))
        overlay_hook_short = criar_overlay_hook_short(
            hook_txt,
            pasta_tmp / "hook_topo_short.png",
            largura=largura,
            altura=altura,
        )

    tempo_global = 0.0
    cena_contador = 0
    duracao_padrao_cap = 2.6 if teste_offline else (
        max(45.0, float(cfg_ed.get("duracao_alvo_longo_seg", 420)) / max(len(capitulos), 1))
        if eh_longo
        else max(7.0, float(cfg_ed.get("duracao_alvo_short_seg", 44)) / max(len(capitulos), 1))
    )

    for idx, cap in enumerate(capitulos):
        texto_cap = str(cap.get("narracao", "")).strip()
        duracao_cap = duracao_padrao_cap
        palavras_cap: list[dict[str, Any]] = []

        if ativar_tts and texto_cap:
            audio_cap = pasta_audios / f"cap_{idx + 1:02d}.mp3"
            dur_tts, palavras_cap = sintetizar_narracao_com_palavras(
                texto_cap,
                audio_cap,
                voz=voz_tts,
                velocidade=vel_tts,
                tom=tom_tts,
                offset_global_seg=tempo_global,
            )
            if dur_tts is not None:
                audios_mp3.append(audio_cap)
                duracao_cap = dur_tts + 0.25
        else:
            palavras_cap = gerar_palavras_estimadas(texto_cap, duracao_cap, offset_inicial=tempo_global)

        todas_palavras.extend(palavras_cap)
        duracoes_capitulos.append(duracao_cap)
        tempo_global += duracao_cap

        # Suporte a múltiplas queries NASA por capítulo (ex.: 2 cenas em Vídeos Longos)
        raw_queries = cap.get("queries_nasa")
        if isinstance(raw_queries, list) and raw_queries:
            queries_cap = [str(q) for q in raw_queries if str(q).strip()]
        else:
            q_unica = str(cap.get("query_nasa", "deep space nebula Hubble NASA")).strip()
            queries_cap = [q_unica]

        # No capítulo 2 de um vídeo longo, insere opcionalmente o Card de Escala Cinematográfico
        card_est = _as_dict(roteiro.get("card_estatistica"))
        inserir_card = eh_longo and idx == 1 and bool(card_est.get("numero"))
        total_subcenas = len(queries_cap) + (1 if inserir_card else 0)
        dur_subcena = duracao_cap / max(total_subcenas, 1)

        ov_hud = gerar_overlay_hud_capitulo(
            pasta_tmp / f"hud_{idx + 1}.png",
            largura,
            altura,
            capitulo_label=f"CAP. {idx + 1:02d} · {cap.get('titulo', '')}" if eh_longo else str(cap.get("titulo", "DESTAQUE")),
            metrica_label=str(cap.get("hud_metrica", "")),
        )

        for sub_i, query in enumerate(queries_cap):
            cena_contador += 1
            if teste_offline:
                midia = criar_imagem_espacial_teste_offline(
                    pasta_midia / f"cena_{cena_contador:02d}.jpg",
                    largura=largura,
                    altura=altura,
                    semente=100 + cena_contador,
                    titulo=str(cap.get("titulo", f"Cena {cena_contador}")),
                )
            else:
                midia = buscar_midia_nasa(query, pasta_midia, cfg_cap)
                if midia is None:
                    midia = criar_imagem_espacial_teste_offline(
                        pasta_midia / f"fallback_{cena_contador:02d}.jpg",
                        largura=largura,
                        altura=altura,
                        semente=200 + cena_contador,
                        titulo=str(cap.get("titulo", f"Cena {cena_contador}")),
                    )
            midias_usadas.append(midia)

            ov_credito = gerar_overlay_credito_cc_by(
                pasta_tmp / f"cred_{cena_contador:02d}.png",
                largura,
                altura,
                midia.credito_texto,
            )
            mov = MODOS_MOVIMENTO[(cena_contador - 1) % len(MODOS_MOVIMENTO)]
            clipe_out = pasta_clipes / f"clipe_{cena_contador:02d}.mp4"
            usar_hook = (not eh_longo) and (cena_contador == 1) and (overlay_hook_short is not None)
            renderizar_clipe_ken_burns(
                imagem_entrada=Path(midia.caminho_local),
                saida_mp4=clipe_out,
                duracao_seg=dur_subcena,
                largura=largura,
                altura=altura,
                fps=fps,
                zoom_max=zoom_max,
                escala_anti_jitter=escala_aj if not teste_offline else max(largura * 2, 2160),
                modo_movimento=mov,  # type: ignore[arg-type]
                filtro_cor=filtro_cor,
                overlay_credito_png=ov_credito,
                overlay_hud_png=ov_hud,
                overlay_hook_png=overlay_hook_short if usar_hook else None,
                hook_duracao_seg=hook_seg,
            )
            clipes_mp4.append(clipe_out)

            if inserir_card and sub_i == 0:
                cena_contador += 1
                card_jpg = gerar_card_estatistica_espacial(
                    pasta_midia / f"card_escala_{cena_contador:02d}.jpg",
                    numero_destaque=str(card_est.get("numero", "")),
                    rotulo=str(card_est.get("rotulo", "")),
                    comparacao=str(card_est.get("comparacao", "")),
                    largura=largura,
                    altura=altura,
                )
                clipe_card = pasta_clipes / f"clipe_{cena_contador:02d}.mp4"
                renderizar_clipe_ken_burns(
                    imagem_entrada=card_jpg,
                    saida_mp4=clipe_card,
                    duracao_seg=dur_subcena,
                    largura=largura,
                    altura=altura,
                    fps=fps,
                    zoom_max=1.06,
                    escala_anti_jitter=max(largura * 2, 2160),
                    modo_movimento="zoom_in",
                    filtro_cor="eq=contrast=1.04:saturation=1.05",
                )
                clipes_mp4.append(clipe_card)

    video_mudo = pasta_tmp / f"subsolo_cosmico_{modo}_mudo.mp4"
    _concatenar_arquivos(clipes_mp4, video_mudo, copiar_codec=True)

    narracao_final: Path | None = None
    if audios_mp3:
        narracao_final = pasta_tmp / f"subsolo_cosmico_{modo}_voz.mp3"
        _concatenar_arquivos(audios_mp3, narracao_final, copiar_codec=True)

    arquivo_ass: Path | None = None
    if ativar_leg and todas_palavras:
        arquivo_ass = gerar_arquivo_ass_karaoke(
            palavras=todas_palavras,
            destino_ass=pasta_tmp / f"legendas_{modo}.ass",
            largura=largura,
            altura=altura,
            cor_destaque_hex=cor_leg,
            cor_base_hex=cor_base_leg,
            palavras_por_bloco=pal_por_linha,
        )

    musica_fundo = None if teste_offline else _escolher_musica_fundo(pasta_musicas)
    video_final = pasta_saida / f"subsolo_cosmico_{modo}.mp4"
    _finalizar_video_com_audio_e_legenda(
        video_mudo=video_mudo,
        video_saida=video_final,
        narracao_mp3=narracao_final,
        musica_fundo=musica_fundo,
        arquivo_ass=arquivo_ass,
        volume_musica=vol_musica_voz if narracao_final else vol_musica_sem_voz,
    )

    thumb_final = pasta_saida / f"subsolo_cosmico_{modo}_thumb.jpg"
    gerar_thumbnail_espacial(
        imagem_base=Path(midias_usadas[0].caminho_local),
        destino_jpg=thumb_final,
        texto_curto=str(roteiro.get("thumbnail_texto", "O LIMITE DO UNIVERSO")),
        selo=str(roteiro.get("selo_thumb", cfg_th.get("selo_padrao", "DESCOBERTA NASA"))),
        cor_destaque_hex=str(cfg_th.get("cor_destaque", "#FFD400")),
        credito_rodape=midias_usadas[0].credito_texto,
        badge_escala=str(roteiro.get("badge_escala", "")),
    )

    titulo = str(roteiro.get("titulo", "Subsolo Cósmico"))
    descricao_partes = [
        titulo,
        "",
        str(cfg_meta.get("descricao_rodape", "")),
    ]
    if eh_longo:
        dur_media = sum(duracoes_capitulos) / max(len(duracoes_capitulos), 1)
        descricao_partes.extend(
            ["", montar_capitulos_descricao(capitulos, dur_media, duracoes_reais=duracoes_capitulos)]
        )
    if not eh_longo:
        raw_hash = cfg_meta.get("hashtags_shorts")
        hashtags = [str(h) for h in raw_hash] if isinstance(raw_hash, list) else ["#shorts", "#espaco", "#astronomia"]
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
        "versao": "v5_abismo",
        "modo": modo,
        "titulo": titulo,
        "thumbnail_texto": roteiro.get("thumbnail_texto"),
        "selo_thumb": roteiro.get("selo_thumb"),
        "video_final": str(video_final),
        "thumbnail_final": str(thumb_final),
        "qtd_capitulos": len(capitulos),
        "qtd_cenas_visuais": len(clipes_mp4),
        "duracao_final_seg": round(_obter_duracao_midia(video_final), 2),
        "com_legenda_karaoke": arquivo_ass is not None,
        "com_hook_short": overlay_hook_short is not None,
        "com_narracao_tts": narracao_final is not None,
        "com_musica_fundo": musica_fundo is not None,
        "youtube_id": youtube_id,
    }
    meta_path = pasta_saida / f"subsolo_cosmico_{modo}_meta.json"
    meta_path.write_text(json.dumps(metadados, ensure_ascii=False, indent=2), encoding="utf-8")
    return metadados


def _carregar_historico_diario(hist_path: Path) -> dict[str, Any]:
    if not hist_path.exists():
        return {}
    try:
        dados = json.loads(hist_path.read_text(encoding="utf-8"))
        return dados if isinstance(dados, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _resolver_modo_auto(cfg: dict[str, Any]) -> str | None:
    hoje = time.strftime("%Y-%m-%d", time.localtime())
    hist_path = Path("data/historico_execucao_v3.json")
    hist = _carregar_historico_diario(hist_path)

    raw_dia = hist.get(hoje)
    dia_info: dict[str, Any] = dict(raw_dia) if isinstance(raw_dia, dict) else {"longo": 0, "short": 0}
    longos_hoje = int(dia_info.get("longo", 0))
    shorts_hoje = int(dia_info.get("short", 0))

    limites = _as_dict(cfg.get("limites"))
    max_longos = int(limites.get("max_longos_dia", 1))
    max_shorts = int(limites.get("max_shorts_dia", 2))

    print(f"[COTA HOJE {hoje}] Longos: {longos_hoje}/{max_longos} | Shorts: {shorts_hoje}/{max_shorts}")

    if longos_hoje < max_longos:
        return "longo"
    if shorts_hoje < max_shorts:
        return "short"
    return None


def _registrar_upload_dia(modo: str) -> None:
    if modo not in ("longo", "short"):
        return
    hoje = time.strftime("%Y-%m-%d", time.localtime())
    hist_path = Path("data/historico_execucao_v3.json")
    hist = _carregar_historico_diario(hist_path)
    raw_dia = hist.get(hoje)
    dia_info: dict[str, Any] = dict(raw_dia) if isinstance(raw_dia, dict) else {"longo": 0, "short": 0}
    dia_info[modo] = int(dia_info.get(modo, 0)) + 1
    hist[hoje] = dia_info
    hist_path.parent.mkdir(parents=True, exist_ok=True)
    hist_path.write_text(json.dumps(hist, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Motor v5 Abismo Cinematográfico — Subsolo Cósmico")
    parser.add_argument("--modo", choices=["auto", "longo", "short", "shorts", "teste"], default="auto")
    parser.add_argument("--saida", default="saida_v5", help="Pasta de saída.")
    parser.add_argument("--sem-upload", action="store_true", help="Gera o vídeo sem publicar no YouTube.")
    args = parser.parse_args()

    pasta = Path(args.saida)
    pasta.mkdir(parents=True, exist_ok=True)

    modo_escolhido: str | None = str(args.modo)
    if modo_escolhido == "shorts":
        modo_escolhido = "short"
    elif modo_escolhido == "auto":
        modo_escolhido = _resolver_modo_auto(carregar_config())
        if modo_escolhido is None:
            print("[auto] Cota diária já concluída (1 longo + 2 shorts). Encerrando sem duplicar.")
            return
        print(f"[auto] Modo selecionado para esta execução: {modo_escolhido}")

    if modo_escolhido == "teste":
        res_longo = executar_pipeline("longo", pasta, teste_offline=True, publicar=False)
        res_short = executar_pipeline("short", pasta, teste_offline=True, publicar=False)
        print(json.dumps({"longo": res_longo, "short": res_short}, ensure_ascii=False, indent=2))
    else:
        res = executar_pipeline(modo_escolhido, pasta, teste_offline=False, publicar=not args.sem_upload)
        if res.get("youtube_id"):
            _registrar_upload_dia(modo_escolhido)
        print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
