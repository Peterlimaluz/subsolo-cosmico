"""
Gerador de Roteiros Espaciais v4 Viral — Subsolo Cósmico.

Foco em quebrar o teto de 10 views nos Shorts (2026) + manter longos cinematográficos:
- Shorts curtos e densos (25 a 34 segundos, 65-85 palavras) para maximizar retenção e replay.
- Hook imediato nos primeiros 1,5s (zero intro lenta, zero códigos técnicos no início do título).
- 3 cenas visuais reais por Short (NASA Images API + fallback Wikimedia) com headline de impacto nos 3s iniciais.
- Trava anti-repetição de prefixos (nunca mais 3 Shorts seguidos começando com "O que acontece com seu corpo").
"""

from __future__ import annotations

import json
import os
import random
import re
from pathlib import Path
from typing import Any

import requests

CATALOGO_PAUTAS_FAMOSAS_SHORT: list[dict[str, Any]] = [
    {
        "titulo": "A Foto a 6 Bilhões de km Que Fez o Mundo Silenciar 🌍 #shorts",
        "thumbnail_texto": "6 BILHÕES DE KM",
        "hook_topo": "ESSE PIXEL É A TERRA",
        "tema": "voyager",
        "capitulos": [
            {
                "titulo": "O Pálido Ponto Azul",
                "query_nasa": "Pale Blue Dot Voyager 1",
                "hud_metrica": "VOYAGER 1 · 6 BI KM",
                "narracao": (
                    "Esse pontinho menor que um pixel é a Terra vista de 6 bilhões de quilômetros. "
                    "Em 1990, a sonda Voyager 1 girou a câmera para trás pela última vez antes de desligar os olhos para sempre."
                ),
            },
            {
                "titulo": "Tudo o que existe",
                "query_nasa": "Earth from space Apollo blue marble",
                "hud_metrica": "CARL SAGAN · 1990",
                "narracao": (
                    "Toda guerra, todo império e todas as pessoas que você já amou viveram naquele grão de poeira suspenso num raio de sol."
                ),
            },
            {
                "titulo": "Sonda no escuro",
                "query_nasa": "Voyager spacecraft interstellar space",
                "hud_metrica": "24 BI KM HOJE",
                "narracao": (
                    "Hoje a Voyager está quatro vezes mais longe, viajando sozinha no escuro eterno. Isso te dá paz ou arrepio? Comenta abaixo."
                ),
            },
        ],
    },
    {
        "titulo": "O Planeta Onde Chove VIDRO a 8.700 km/h 🪐😱 #shorts",
        "thumbnail_texto": "CHOVE VIDRO!",
        "hook_topo": "CHOVE VIDRO DE LADO",
        "tema": "exoplaneta",
        "capitulos": [
            {
                "titulo": "Parece a Terra",
                "query_nasa": "HD 189733b blue exoplanet",
                "hud_metrica": "64 ANOS-LUZ · AZUL MORTAL",
                "narracao": (
                    "De longe esse planeta azul parece a Terra, mas pisar lá significa ser fatiado em menos de um segundo."
                ),
            },
            {
                "titulo": "Ventos de 8.700 km/h",
                "query_nasa": "exoplanet storm atmosphere Hubble",
                "hud_metrica": "VENTOS: 8.700 KM/H",
                "narracao": (
                    "Na atmosfera dele, silicato derretido condensa em cacos de vidro e cai de lado em ventos sete vezes mais rápidos que o som."
                ),
            },
            {
                "titulo": "Calor extremo",
                "query_nasa": "hot Jupiter exoplanet star close",
                "hud_metrica": "TEMPERATURA: 1.000 °C",
                "narracao": (
                    "A cor azul não é oceano: é uma tempestade infinita de vidro a mil graus. Você encararia ver isso de uma nave? Comenta SIM ou NÃO."
                ),
            },
        ],
    },
    {
        "titulo": "O Sinal de 72 Segundos Que o Espaço Nunca Repetiu 📡 #shorts",
        "thumbnail_texto": "SINAL WOW!",
        "hook_topo": "72 SEGUNDOS SEM EXPLICAÇÃO",
        "tema": "sinal_wow",
        "capitulos": [
            {
                "titulo": "15 de agosto de 1977",
                "query_nasa": "Deep Space Network radio telescope dish",
                "hud_metrica": "1977 · 1420 MHz",
                "narracao": (
                    "Durante exatos 72 segundos em 1977, um radiotelescópio captou um sinal 30 vezes mais forte que o ruído do espaço."
                ),
            },
            {
                "titulo": "A frequência do hidrogênio",
                "query_nasa": "Sagittarius constellation Milky Way center",
                "hud_metrica": "CONSTELAÇÃO DE SAGITÁRIO",
                "narracao": (
                    "Ele veio na frequência exata que cientistas diziam que uma civilização usaria para chamar atenção. O astrônomo só escreveu 'Wow!' na folha."
                ),
            },
            {
                "titulo": "Silêncio eterno",
                "query_nasa": "radio observatory night sky stars",
                "hud_metrica": "49 ANOS DE SILÊNCIO",
                "narracao": (
                    "Apontaram telescópios para o mesmo ponto dezenas de vezes depois, mas o espaço nunca respondeu de novo. Era natural ou artificial? Comenta."
                ),
            },
        ],
    },
    {
        "titulo": "E Se o Sol Apagasse AGORA? Os 8 Minutos de Ilusão ☀️😱 #shorts",
        "thumbnail_texto": "SEM SOL!",
        "hook_topo": "VOCÊ SÓ SABERIA EM 8 MIN",
        "tema": "sol",
        "capitulos": [
            {
                "titulo": "8 minutos e 20 segundos",
                "query_nasa": "Sun solar flare SDO",
                "hud_metrica": "VELOCIDADE DA LUZ · 8m20s",
                "narracao": (
                    "Se o Sol simplesmente desaparecesse agora, você só descobriria oito minutos e vinte segundos depois."
                ),
            },
            {
                "titulo": "Terra à deriva",
                "query_nasa": "Earth night city lights space ISS",
                "hud_metrica": "ÓRBITA PERDIDA · 107.000 KM/H",
                "narracao": (
                    "No mesmo instante em que o céu ficasse preto, a gravidade sumiria e a Terra sairia disparada em linha reta pelo espaço."
                ),
            },
            {
                "titulo": "Congelamento",
                "query_nasa": "frozen planet ice Europa space",
                "hud_metrica": "7 DIAS: 0 °C · 1 ANO: -73 °C",
                "narracao": (
                    "Em uma semana a média global cairia abaixo de zero, mas oceanos profundos ainda manteriam vida por bilhões de anos. Quanto tempo você acha que a humanidade duraria?"
                ),
            },
        ],
    },
    {
        "titulo": "O Lugar Mais Frio do Universo: -272 °C 🥶🌌 #shorts",
        "thumbnail_texto": "-272 °C!",
        "hook_topo": "MAIS FRIO QUE O VÁCUO",
        "tema": "nebulosa",
        "capitulos": [
            {
                "titulo": "Nebulosa do Bumerangue",
                "query_nasa": "Boomerang Nebula Hubble",
                "hud_metrica": "NEBULOSA DO BUMERANGUE · -272 °C",
                "narracao": (
                    "Existe um lugar no espaço mais frio do que o próprio vazio do universo: a Nebulosa do Bumerangue, a apenas 1 grau do zero absoluto."
                ),
            },
            {
                "titulo": "Geladeira cósmica",
                "query_nasa": "planetary nebula gas Hubble",
                "hud_metrica": "5.000 ANOS-LUZ · CENTAURO",
                "narracao": (
                    "Uma estrela morrendo sopra gás a 500 mil quilômetros por hora. Ao se expandir tão rápido, o gás congela tudo ao redor como um spray gigante."
                ),
            },
            {
                "titulo": "Mais frio que o Big Bang",
                "query_nasa": "deep space nebula stars JWST",
                "hud_metrica": "1 KELVIN · RECORDE CÓSMICO",
                "narracao": (
                    "É o único lugar natural conhecido mais gelado que o brilho que sobrou do Big Bang. Você já conhecia essa nebulosa? Comenta SIM ou NÃO."
                ),
            },
        ],
    },
    {
        "titulo": "O Buraco Negro Que Engole 1 SOL Por Dia 🕳️😱 #shorts",
        "thumbnail_texto": "1 SOL POR DIA",
        "hook_topo": "ENGOLE 1 SOL TODO DIA",
        "tema": "buraco_negro",
        "capitulos": [
            {
                "titulo": "Monstro cósmico",
                "query_nasa": "black hole accretion disk simulation",
                "hud_metrica": "QUASAR J0529 · 17 BI DE SÓIS",
                "narracao": (
                    "Astrônomos encontraram o buraco negro que cresce mais rápido no universo: ele devora o equivalente a um Sol inteiro todos os dias."
                ),
            },
            {
                "titulo": "Brilho cegante",
                "query_nasa": "quasar galaxy core Hubble",
                "hud_metrica": "500 TRILHÕES DE VEZES O SOL",
                "narracao": (
                    "O disco de gás girando ao redor dele tem sete anos-luz de largura e brilha 500 trilhões de vezes mais forte que o nosso Sol."
                ),
            },
            {
                "titulo": "Distância segura",
                "query_nasa": "deep field galaxies James Webb",
                "hud_metrica": "12 BILHÕES DE ANOS-LUZ",
                "narracao": (
                    "A sorte é que ele está a 12 bilhões de anos-luz daqui — estamos vendo o monstro como ele era na infância do universo. Assustador ou incrível?"
                ),
            },
        ],
    },
    {
        "titulo": "O Asteroide Que Vai Passar Mais Perto Que Satélites em 2029 ☄️ #shorts",
        "thumbnail_texto": "APOPHIS 2029",
        "hook_topo": "13 DE ABRIL DE 2029",
        "tema": "asteroide",
        "capitulos": [
            {
                "titulo": "Sexta-feira 13",
                "query_nasa": "asteroid near Earth NASA",
                "hud_metrica": "APOPHIS · 340 METROS",
                "narracao": (
                    "Em uma sexta-feira 13 de abril de 2029, um asteroide de 340 metros vai raspar a Terra mais perto do que nossos satélites de TV."
                ),
            },
            {
                "titulo": "Visível a olho nu",
                "query_nasa": "Earth orbit satellite view space",
                "hud_metrica": "DISTÂNCIA: 32.000 KM",
                "narracao": (
                    "O Apophis vai passar a apenas 32 mil quilômetros de altitude e poderá ser visto cruzando o céu a olho nu por bilhões de pessoas."
                ),
            },
            {
                "titulo": "Sem colisão",
                "query_nasa": "OSIRIS-REx asteroid spacecraft",
                "hud_metrica": "IMPACTO DESCARTADO POR 100 ANOS",
                "narracao": (
                    "A NASA confirmou que ele não vai nos atingir neste século, mas já desviou uma sonda para filmá-lo de perto. Você vai olhar para o céu em 2029?"
                ),
            },
        ],
    },
    {
        "titulo": "A Lua Está Fugindo da Terra Todo Ano 🌕😱 #shorts",
        "thumbnail_texto": "LUA FUGINDO",
        "hook_topo": "3,8 CM MAIS LONGE POR ANO",
        "tema": "lua",
        "capitulos": [
            {
                "titulo": "Medido a laser",
                "query_nasa": "Moon surface Apollo Earthrise",
                "hud_metrica": "AFASTAMENTO: 3,8 CM / ANO",
                "narracao": (
                    "A Lua está se afastando da Terra quase quatro centímetros todos os anos — na mesma velocidade em que suas unhas crescem."
                ),
            },
            {
                "titulo": "Espelhos da Apollo",
                "query_nasa": "Apollo 11 lunar retroreflector Moon",
                "hud_metrica": "ESPELHOS APOLLO · 1969",
                "narracao": (
                    "Sabemos isso com precisão milimétrica disparando lasers da Terra contra espelhos deixados lá pelos astronautas da Apollo."
                ),
            },
            {
                "titulo": "Fim dos eclipses totais",
                "query_nasa": "total solar eclipse corona NASA",
                "hud_metrica": "DAQUI A 600 MILHÕES DE ANOS",
                "narracao": (
                    "No futuro distante, a Lua ficará pequena demais no céu para cobrir o Sol — e os eclipses solares totais vão deixar de existir. Já viu um eclipse?"
                ),
            },
        ],
    },
    {
        "titulo": "Planetas Órfãos: Mundos Vagando Sem Nenhum Sol 🌑 #shorts",
        "thumbnail_texto": "SEM NENHUM SOL",
        "hook_topo": "NOITE ETERNA NO ESPAÇO",
        "tema": "planeta_orfao",
        "capitulos": [
            {
                "titulo": "Expulsos de casa",
                "query_nasa": "rogue planet dark space",
                "hud_metrica": "BILHÕES NA VIA LÁCTEA",
                "narracao": (
                    "Existem bilhões de planetas vagando sozinhos pela Via Láctea sem nenhuma estrela para iluminar ou aquecer o céu."
                ),
            },
            {
                "titulo": "Detectados pelo Webb",
                "query_nasa": "Orion Nebula James Webb",
                "hud_metrica": "JAMES WEBB · NEBULOSA DE ÓRION",
                "narracao": (
                    "O telescópio James Webb descobriu dezenas desses mundos errantes flutuando livres no escuro absoluto, alguns até em pares."
                ),
            },
            {
                "titulo": "Oceanos escondidos",
                "query_nasa": "icy moon subsurface ocean space",
                "hud_metrica": "CALOR INTERNO · VIDA POSSÍVEL?",
                "narracao": (
                    "Mesmo sem Sol, o calor interno pode manter oceanos líquidos sob o gelo. Você acha que pode existir vida num mundo sem estrela? Comenta."
                ),
            },
        ],
    },
    {
        "titulo": "O Disco de Ouro Que Vai Sobreviver à Humanidade 📀🌌 #shorts",
        "thumbnail_texto": "DISCO DE OURO",
        "hook_topo": "FEITO PARA 1 BILHÃO DE ANOS",
        "tema": "voyager",
        "capitulos": [
            {
                "titulo": "Mensagem eterna",
                "query_nasa": "Voyager Golden Record cover NASA",
                "hud_metrica": "VOYAGER 1 E 2 · 1977",
                "narracao": (
                    "Preso na lateral das sondas Voyager existe um disco de ouro projetado para durar um bilhão de anos no espaço interestelar."
                ),
            },
            {
                "titulo": "Saudações em português",
                "query_nasa": "Voyager Golden Record diagram",
                "hud_metrica": "55 IDIOMAS · 115 IMAGENS",
                "narracao": (
                    "Ele leva 115 fotos da Terra, som de chuva, batimentos cardíacos, música clássica e saudações em 55 idiomas — inclusive português."
                ),
            },
            {
                "titulo": "Último rastro",
                "query_nasa": "Milky Way galaxy stars night",
                "hud_metrica": "FORA DO SISTEMA SOLAR",
                "narracao": (
                    "Mesmo muito depois de o Sol morrer, esse disco continuará flutuando intacto pela galáxia. Que música você colocaria nele?"
                ),
            },
        ],
    },
]

PREFIXOS_PROIBIDOS = (
    "o que acontece com seu corpo",
    "o que acontece com você na",
    "hd 189733b:",
)


def _normalizar(texto: str) -> str:
    return re.sub(r"\s+", " ", (texto or "").strip().lower())


def _extrair_json(texto: str) -> dict[str, Any]:
    limpo = (texto or "").strip()
    limpo = re.sub(r"^```(?:json)?\s*", "", limpo)
    limpo = re.sub(r"\s*```$", "", limpo)
    try:
        obj = json.loads(limpo)
        return obj if isinstance(obj, dict) else {}
    except Exception:
        m = re.search(r"\{[\s\S]*\}", limpo)
        if not m:
            return {}
        try:
            obj = json.loads(m.group(0))
            return obj if isinstance(obj, dict) else {}
        except Exception:
            return {}


def gerar_roteiro_espacial(
    modo: str = "short",
    titulos_ja_usados: list[str] | None = None,
) -> dict[str, Any]:
    """
    Gera pacote estruturado de roteiro espacial:
    - No modo 'short': prioriza o catálogo viral (25-34s, 3 cenas reais NASA, hook no topo)
      antes de acionar Gemini/Groq com a mesma fórmula viral.
    - No modo 'longo': gera documentário em 5 capítulos via Gemini/Groq com fallback curado.
    """
    usados_norm = {_normalizar(t) for t in (titulos_ja_usados or []) if t}

    if modo == "short":
        disponiveis = [
            p for p in CATALOGO_PAUTAS_FAMOSAS_SHORT
            if _normalizar(p["titulo"]) not in usados_norm
        ]
        if disponiveis:
            escolhido = random.choice(disponiveis)
            return json.loads(json.dumps(escolhido, ensure_ascii=False))

    # Tenta gerar via Gemini / Groq com a fórmula viral de 2026
    gerado = _gerar_via_llm(modo=modo, titulos_ja_usados=titulos_ja_usados or [])
    if gerado:
        return gerado

    # Fallback garantido do catálogo
    return json.loads(json.dumps(random.choice(CATALOGO_PAUTAS_FAMOSAS_SHORT), ensure_ascii=False))


def _gerar_via_llm(modo: str, titulos_ja_usados: list[str]) -> dict[str, Any] | None:
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    if not gemini_key and not groq_key:
        return None

    evitar = "\n".join(f"- {t}" for t in titulos_ja_usados[-20:])
    if modo == "short":
        regras = (
            "Crie um YouTube Short de astronomia ALTAMENTE VIRAL (25 a 34 segundos no total, 65 a 85 palavras somando todos os capítulos).\n"
            "Divida em EXATAMENTE 3 capítulos curtos (cada um com 20 a 30 palavras e uma query_nasa real diferente em inglês).\n"
            "PROIBIDO começar título com 'O que acontece com seu corpo' ou códigos técnicos como 'HD 189733b:'.\n"
            "Use um destes 4 formatos comprovados: (1) Recorde extremo sensorial, (2) 'E se...' com escala humana, "
            "(3) Missão/Mistério real da NASA/ESA, (4) Comparação de escala chocante.\n"
            "O campo 'hook_topo' deve ter 3 a 5 palavras em MAIÚSCULAS para aparecer no topo da tela nos primeiros 3 segundos.\n"
            "Termine o 3º capítulo com uma pergunta curta de 1 palavra para comentários ('Comenta SIM ou NÃO')."
        )
    else:
        regras = (
            "Crie um mini-documentário espacial envolvente de 5 capítulos (total 650 a 900 palavras).\n"
            "Cada capítulo deve ter uma 'query_nasa' específica em inglês para fotos reais da NASA/ESA/JWST.\n"
            "Tema famoso e pesquisável (ex.: Voyager, Buraco Negro Sagitário A*, James Webb, Europa, Titan, Apophis, Apollo)."
        )

    prompt = (
        f"Você é roteirista viral de astronomia em Português do Brasil para o canal Subsolo Cósmico.\n"
        f"{regras}\n"
        f"NÃO repita estes títulos:\n{evitar}\n\n"
        f"Responda APENAS com JSON válido neste formato:\n"
        f'{{"titulo": "...", "thumbnail_texto": "ATÉ 3 PALAVRAS", "hook_topo": "3 A 5 PALAVRAS", "tema": "espaco", '
        f'"capitulos": [{{"titulo": "...", "query_nasa": "english NASA photo query", "hud_metrica": "DADO REAL", "narracao": "..."}}]}}'
    )

    raw = ""
    if gemini_key:
        for modelo in ("gemini-2.5-flash", "gemini-2.0-flash", "gemini-2.5-flash-lite"):
            try:
                resp = requests.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
                    params={"key": gemini_key},
                    json={
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {"temperature": 0.85, "responseMimeType": "application/json"},
                    },
                    timeout=40,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    raw = str(data["candidates"][0]["content"]["parts"][0]["text"])
                    break
            except Exception:
                continue

    if not raw and groq_key:
        try:
            resp = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"},
                json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}], "temperature": 0.85},
                timeout=40,
            )
            if resp.status_code == 200:
                raw = str(resp.json()["choices"][0]["message"]["content"])
        except Exception:
            pass

    parsed = _extrair_json(raw)
    titulo = str(parsed.get("titulo", "")).strip()
    caps = parsed.get("capitulos", [])
    if not titulo or not isinstance(caps, list) or not caps:
        return None
    if any(_normalizar(titulo).startswith(p) for p in PREFIXOS_PROIBIDOS):
        return None
    return parsed


CATALOGO_PAUTAS_FAMOSAS_LONGO: list[dict[str, Any]] = [
    {
        "titulo": "Voyager 1: A Jornada Solitária da Sonda Mais Distante da Humanidade",
        "thumbnail_texto": "VOYAGER 1",
        "hook_topo": "24 BILHÕES DE KM DA TERRA",
        "tema": "voyager",
        "capitulos": [
            {
                "titulo": "O Lançamento de 1977",
                "query_nasa": "Voyager 1 Titan launch 1977",
                "hud_metrica": "5 DE SETEMBRO DE 1977",
                "narracao": (
                    "Em setembro de 1977, aproveitando um alinhamento planetário que só acontece a cada 176 anos, "
                    "a NASA lançou a Voyager 1. O objetivo inicial era visitar Júpiter e Saturno em cinco anos. "
                    "Quase cinquenta anos depois, ela ainda está respondendo lá fora."
                ),
            },
            {
                "titulo": "O Encontro com Júpiter e Saturno",
                "query_nasa": "Voyager Jupiter Saturn rings NASA",
                "hud_metrica": "JÚPITER 1979 · SATURNO 1980",
                "narracao": (
                    "Ao passar por Júpiter, ela revelou vulcões ativos na lua Io e tempestades maiores que a Terra. "
                    "Em Saturno, mostrou os anéis em detalhes jamais vistos e mergulhou na atmosfera densa de Titã."
                ),
            },
            {
                "titulo": "O Pálido Ponto Azul",
                "query_nasa": "Pale Blue Dot Voyager 1",
                "hud_metrica": "14 DE FEVEREIRO DE 1990 · 6 BI KM",
                "narracao": (
                    "Antes de desligar sua câmera para economizar energia, Carl Sagan convenceu a NASA a virar "
                    "a Voyager para trás. A Terra apareceu como um ponto menor que um pixel suspenso num raio de sol."
                ),
            },
            {
                "titulo": "Cruzando a Heliopausa",
                "query_nasa": "heliosphere interstellar space Voyager",
                "hud_metrica": "2012 · ESPAÇO INTERESTELAR",
                "narracao": (
                    "Em 2012, a Voyager 1 cruzou a fronteira onde o vento solar perde força e se tornou o primeiro "
                    "objeto feito por mãos humanas a entrar no espaço interestelar."
                ),
            },
            {
                "titulo": "O Silêncio Eterno",
                "query_nasa": "Voyager Golden Record space",
                "hud_metrica": "22 HORAS DE SINAL · DISCO DE OURO",
                "narracao": (
                    "Hoje cada comando de rádio leva mais de 22 horas para alcançá-la. Quando sua bateria nuclear "
                    "se apagar, ela continuará vagando pela galáxia carregando o Disco de Ouro como o último rastro da humanidade."
                ),
            },
        ],
    }
]


def _formatar_timestamp(segundos: float) -> str:
    total = max(0, int(segundos))
    mins, secs = divmod(total, 60)
    return f"{mins:02d}:{secs:02d}"


def montar_capitulos_descricao(capitulos: list[dict[str, Any]], duracao_por_cap_seg: float) -> str:
    linhas = ["Capítulos:"]
    cursor = 0.0
    for cap in capitulos:
        ts = _formatar_timestamp(cursor)
        titulo_cap = str(cap.get("titulo", "Capítulo"))
        linhas.append(f"{ts} - {titulo_cap}")
        cursor += float(duracao_por_cap_seg)
    return "\n".join(linhas)


def obter_roteiro(
    modo: str,
    config: dict[str, Any] | None = None,
    permitir_api: bool = True,
) -> dict[str, Any]:
    """
    Wrapper compatível com `main.py` do Subsolo Cósmico:
    - No modo 'short': usa primeiro o catálogo viral (3 cenas NASA, 25-34s) evitando repetições,
      e depois gera novos Shorts via Gemini/Groq na mesma fórmula.
    - No modo 'longo': tenta gerar via Gemini/Groq (se `permitir_api=True`) e cai no catálogo longo curado.
    """
    titulos_ja_usados: list[str] = []
    hist_path = Path("data") / "historico.json"
    if hist_path.exists():
        try:
            raw_hist = json.loads(hist_path.read_text(encoding="utf-8"))
            if isinstance(raw_hist, dict):
                raw_t = raw_hist.get("titulos_usados") or raw_hist.get("titulos") or []
                if isinstance(raw_t, list):
                    titulos_ja_usados = [str(t) for t in raw_t]
        except Exception:
            pass

    if modo == "longo":
        if permitir_api:
            gerado = _gerar_via_llm(modo="longo", titulos_ja_usados=titulos_ja_usados)
            if gerado:
                return gerado
        return json.loads(json.dumps(random.choice(CATALOGO_PAUTAS_FAMOSAS_LONGO), ensure_ascii=False))

    if not permitir_api:
        return json.loads(json.dumps(random.choice(CATALOGO_PAUTAS_FAMOSAS_SHORT), ensure_ascii=False))

    return gerar_roteiro_espacial(modo="short", titulos_ja_usados=titulos_ja_usados)