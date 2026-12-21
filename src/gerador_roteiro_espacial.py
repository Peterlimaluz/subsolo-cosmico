from __future__ import annotations

import json
import os
import re
from typing import Any

import requests

ROTEIROS_FALLBACK_LONGO = [
    {
        "titulo": "Sagitário A*: O Que Acontece Quando Você Cruza o Horizonte de Eventos",
        "thumbnail_texto": "TEMPO CONGELADO",
        "tema": "buraco_negro",
        "capitulos": [
            {
                "titulo": "A 26.670 anos-luz daqui",
                "query_nasa": "Sagittarius A black hole",
                "hud_metrica": "DISTÂNCIA: 26.670 ANOS-LUZ · SAGITÁRIO A*",
                "narracao": (
                    "Bem no centro da Via Láctea existe um objeto com cerca de quatro milhões de vezes a massa do Sol, "
                    "compactado em uma região menor que a órbita de Mercúrio. Ele se chama Sagitário A* — e, apesar "
                    "da fama cinematográfica, nada na nossa vizinhança está sendo sugado para lá agora."
                ),
            },
            {
                "titulo": "Por que o tempo parece parar",
                "query_nasa": "Milky Way galactic center",
                "hud_metrica": "MASSA: ~4,3 MILHÕES DE SÓIS",
                "narracao": (
                    "Segundo a relatividade geral de Einstein, quanto mais intensa a gravidade, mais devagar o tempo "
                    "passa para quem observa de longe. Um astronauta caindo rumo ao horizonte de eventos veria o próprio "
                    "relógio andar normalmente, enquanto quem assiste de fora veria a imagem dele desacelerar e avermelhar."
                ),
            },
            {
                "titulo": "A primeira foto real feita pela humanidade",
                "query_nasa": "black hole accretion disk",
                "hud_metrica": "EHT · REDE DE RADIOTELESCÓPIOS",
                "narracao": (
                    "Em 2022, a colaboração Event Horizon Telescope revelou a sombra de Sagitário A*, combinando "
                    "radiotelescópios espalhados pelo planeta inteiro. O anel brilhante não é o buraco negro em si: "
                    "é gás superaquecido girando a velocidades próximas à da luz ao redor dele."
                ),
            },
            {
                "titulo": "Espaguetificação: fato vs mito",
                "query_nasa": "deep space galaxy stars",
                "hud_metrica": "FORÇA DE MARÉ EXTREMAS",
                "narracao": (
                    "Em um buraco negro pequeno, de massa estelar, a diferença de gravidade entre seus pés e sua cabeça "
                    "esticaria você ainda do lado de fora. Mas em um gigante supermassivo como Sagitário A*, o horizonte "
                    "é tão amplo que você cruzaria a fronteira sem sentir um tranco imediato — até chegar perto demais do centro."
                ),
            },
            {
                "titulo": "O disco de acreção em detalhe",
                "query_nasa": "supernova remnant nebula",
                "hud_metrica": "TEMPERATURA DO GÁS: BILHÕES DE °C",
                "narracao": (
                    "Ao contrário de monstros famintos como o quasar TON 618, Sagitário A* hoje é relativamente calmo. "
                    "A quantidade de gás que ele captura é pequena comparada ao seu tamanho colossal, mas de tempos em tempos "
                    "o James Webb detecta clarões infravermelhos quando nuvens de plasma são comprimidas por campos magnéticos."
                ),
            },
            {
                "titulo": "O que o James Webb ainda vai descobrir",
                "query_nasa": "James Webb deep field",
                "hud_metrica": "TELESCÓPIO JWST · INFRAVERMELHO",
                "narracao": (
                    "Por enxergar no infravermelho, o telescópio espacial James Webb consegue atravessar a poeira espessa "
                    "que esconde o coração da Via Láctea. A cada nova observação, medimos estrelas orbitando Sagitário A* "
                    "com precisão suficiente para testar os limites da física moderna."
                ),
            },
        ],
    }
]

ROTEIROS_FALLBACK_SHORT = [
    {
        "titulo": "HD 189733b: O Planeta Onde Chove Vidro a 8.700 km/h",
        "thumbnail_texto": "CHUVA DE VIDRO",
        "tema": "exoplaneta",
        "capitulos": [
            {
                "titulo": "Gancho",
                "query_nasa": "exoplanet atmosphere artist concept",
                "hud_metrica": "HD 189733b · 64,5 ANOS-LUZ",
                "narracao": (
                    "À primeira vista, esse planeta azul parece um paraíso como a Terra. Mas chegar perto dele seria fatal "
                    "em menos de um segundo. Em HD 189733b, os ventos passam de 8.700 quilômetros por hora e carregam "
                    "partículas de silicato que caem na horizontal como chuva de vidro derretido. Você encararia esse céu?"
                ),
            }
        ],
    }
]


def _formatar_timestamp(segundos: float) -> str:
    total = max(int(segundos), 0)
    m, s = divmod(total, 60)
    h, m = divmod(m, 60)
    if h > 0:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def validar_titulo_cientifico(titulo: str, palavras_evitar: list[str]) -> str:
    limpo = " ".join(titulo.strip().split())
    lower = limpo.lower()
    for proibida in palavras_evitar:
        if proibida.lower() in lower:
            raise ValueError(f"Título bloqueado por política científica/editorial: '{proibida}' em '{limpo}'")
    return limpo


def montar_capitulos_descricao(capitulos: list[dict[str, Any]], duracao_por_cap_seg: float) -> str:
    linhas = ["Capítulos:"]
    cursor = 0.0
    for cap in capitulos:
        ts = _formatar_timestamp(cursor)
        titulo_cap = str(cap.get("titulo", "Capítulo"))
        linhas.append(f"{ts} - {titulo_cap}")
        cursor += duracao_por_cap_seg
    return "\n".join(linhas)


def gerar_roteiro_gemini(modo: str, config: dict[str, Any]) -> dict[str, Any] | None:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None

    diretrizes = str(config.get("roteiro", {}).get("diretrizes", ""))
    evitar = list(config.get("roteiro", {}).get("palavras_evitar_titulo", []))
    eh_longo = modo == "longo"
    qtd_cap = "6 a 8 capítulos" if eh_longo else "1 capítulo único curto (20 a 35 segundos)"
    palavras = "1.400 a 1.900 palavras no total" if eh_longo else "55 a 85 palavras"

    prompt = f"""
Crie um roteiro inédito em português do Brasil para o canal de astronomia real "Subsolo Cósmico".
Diretrizes: {diretrizes}
Formato: {qtd_cap}, {palavras}.
Evite totalmente no título: {evitar}.

Retorne APENAS um JSON válido no formato:
{{
  "titulo": "Título forte e cientificamente real (até 78 caracteres)",
  "thumbnail_texto": "MAX 3 PALAVRAS",
  "tema": "buraco_negro|exoplaneta|jwst|escala_cosmica|destino_cosmico",
  "capitulos": [
    {{
      "titulo": "Nome do capítulo",
      "query_nasa": "query curta em ingles para NASA Image API",
      "hud_metrica": "METRICA CURTA EM CAIXA ALTA",
      "narracao": "Texto falado natural em PT-BR"
    }}
  ]
}}
""".strip()

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.5-flash:generateContent?key={api_key}"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.75, "responseMimeType": "application/json"},
    }
    try:
        resp = requests.post(url, json=payload, timeout=45)
        resp.raise_for_status()
        data = resp.json()
        texto = data["candidates"][0]["content"]["parts"][0]["text"]
        texto = re.sub(r"^```json\s*|\s*```$", "", texto.strip())
        roteiro = json.loads(texto)
        if not isinstance(roteiro, dict) or not roteiro.get("capitulos"):
            return None
        roteiro["titulo"] = validar_titulo_cientifico(str(roteiro.get("titulo", "")), evitar)
        return roteiro
    except (requests.RequestException, KeyError, IndexError, ValueError, json.JSONDecodeError):
        return None


def obter_roteiro(modo: str, config: dict[str, Any], permitir_api: bool = True) -> dict[str, Any]:
    if permitir_api:
        gerado = gerar_roteiro_gemini(modo, config)
        if gerado:
            return gerado
    lista = ROTEIROS_FALLBACK_LONGO if modo == "longo" else ROTEIROS_FALLBACK_SHORT
    roteiro = dict(lista[0])
    evitar = list(config.get("roteiro", {}).get("palavras_evitar_titulo", []))
    roteiro["titulo"] = validar_titulo_cientifico(str(roteiro["titulo"]), evitar)
    return roteiro
