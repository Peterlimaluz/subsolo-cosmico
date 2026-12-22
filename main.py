from __future__ import annotations

import argparse
import json
import subprocess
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


def carregar_config(caminho: Path = Path("config/nicho.json")) -> dict[str, Any]:
    return json.loads(caminho.read_text(encoding="utf-8"))


def concatenar_clipes(clipes: list[Path], saida_mp4: Path) -> Path:
    saida_mp4.parent.mkdir(parents=True, exist_ok=True)
    if len(clipes) == 1:
        saida_mp4.write_bytes(clipes[0].read_bytes())
        return saida_mp4
    lista_txt = saida_mp4.with_suffix(".concat.txt")
    linhas = [f"file '{c.resolve()}'" for c in clipes]
    lista_txt.write_text("\n".join(linhas), encoding="utf-8")
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(lista_txt),
            "-c",
            "copy",
            str(saida_mp4),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    lista_txt.unlink(missing_ok=True)
    return saida_mp4


def executar_pipeline(modo: str, pasta_saida: Path, teste_offline: bool = False) -> dict[str, Any]:
    cfg = carregar_config()
    cfg_cap = cfg.get("captura", {})
    cfg_ed = cfg.get("edicao", {})
    cfg_th = cfg.get("thumbnail", {})

    eh_longo = modo == "longo"
    res = cfg_ed.get("resolucao_longo" if eh_longo else "resolucao_short", [1920, 1080] if eh_longo else [1080, 1920])
    largura, altura = int(res[0]), int(res[1])
    fps = int(cfg_ed.get("fps", 30))
    zoom_max = float(cfg_ed.get("zoom_max_ken_burns", 1.12))
    escala_aj = int(cfg_ed.get("escala_anti_jitter_longo" if eh_longo else "escala_anti_jitter_short", 7680 if eh_longo else 4320))
    filtro_cor = str(cfg_ed.get("filtro_cor", "eq=contrast=1.10:brightness=-0.02:saturation=1.08"))

    roteiro = obter_roteiro(modo, cfg, permitir_api=not teste_offline)
    capitulos = list(roteiro.get("capitulos", []))

    pasta_tmp = pasta_saida / f"tmp_{modo}"
    pasta_midia = pasta_tmp / "midia"
    pasta_clipes = pasta_tmp / "clipes"
    pasta_midia.mkdir(parents=True, exist_ok=True)
    pasta_clipes.mkdir(parents=True, exist_ok=True)

    midias_usadas: list[MidiaEspacial] = []
    clipes_mp4: list[Path] = []
    duracao_cap = 3.0 if teste_offline else (
        max(60.0, float(cfg_ed.get("duracao_alvo_longo_seg", 720)) / max(len(capitulos), 1))
        if eh_longo
        else float(cfg_ed.get("duracao_alvo_short_seg", 28))
    )

    for idx, cap in enumerate(capitulos):
        if teste_offline:
            midia = criar_imagem_espacial_teste_offline(
                pasta_midia / f"cap_{idx+1}.jpg",
                largura=largura,
                altura=altura,
                semente=100 + idx,
                titulo=str(cap.get("titulo", f"Cena {idx+1}")),
            )
        else:
            query = str(cap.get("query_nasa", "James Webb nebula"))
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

    video_final = pasta_saida / f"subsolo_cosmico_{modo}.mp4"
    concatenar_clipes(clipes_mp4, video_final)

    thumb_final = pasta_saida / f"subsolo_cosmico_{modo}_thumb.jpg"
    gerar_thumbnail_espacial(
        imagem_base=Path(midias_usadas[0].caminho_local),
        destino_jpg=thumb_final,
        texto_curto=str(roteiro.get("thumbnail_texto", "UNIVERSO REAL")),
        selo=str(cfg_th.get("selo", "SUBSOLO CÓSMICO")),
        cor_destaque_hex=str(cfg_th.get("cor_destaque", "#47D7FF")),
        credito_rodape=midias_usadas[0].credito_texto,
    )

    descricao_partes = [
        str(roteiro.get("titulo", "")),
        "",
        str(cfg.get("metadados", {}).get("descricao_rodape", "")),
    ]
    if eh_longo:
        descricao_partes.extend(["", montar_capitulos_descricao(capitulos, duracao_cap)])
    descricao_partes.extend(["", formatar_bloco_creditos(midias_usadas)])

    metadados = {
        "modo": modo,
        "titulo": roteiro.get("titulo"),
        "thumbnail_texto": roteiro.get("thumbnail_texto"),
        "video_final": str(video_final),
        "thumbnail_final": str(thumb_final),
        "descricao": "\n".join(descricao_partes),
        "qtd_capitulos": len(capitulos),
        "duracao_aprox_seg": round(duracao_cap * len(capitulos), 2),
    }
    meta_path = pasta_saida / f"subsolo_cosmico_{modo}_meta.json"
    meta_path.write_text(json.dumps(metadados, ensure_ascii=False, indent=2), encoding="utf-8")
    return metadados


def _resolver_modo_auto(cfg: dict[str, Any]) -> str:
    """Resolve --modo auto respeitando limites diários sem depender de banco externo."""
    import time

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

    raw_limites = cfg.get("limites")
    limites: dict[str, Any] = raw_limites if isinstance(raw_limites, dict) else {}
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
    args = parser.parse_args()

    pasta = Path(args.saida)
    pasta.mkdir(parents=True, exist_ok=True)

    modo = args.modo
    if modo == "shorts":
        modo = "short"
    elif modo == "auto":
        modo = _resolver_modo_auto(carregar_config())
        print(f"[auto] Modo selecionado para esta execução: {modo}")

    if modo == "teste":
        res_longo = executar_pipeline("longo", pasta, teste_offline=True)
        res_short = executar_pipeline("short", pasta, teste_offline=True)
        print(json.dumps({"longo": res_longo, "short": res_short}, ensure_ascii=False, indent=2))
    else:
        res = executar_pipeline(modo, pasta, teste_offline=False)
        print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()