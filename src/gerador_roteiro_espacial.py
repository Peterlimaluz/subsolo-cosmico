from __future__ import annotations

import json
import os
import random
import re
from typing import Any

import requests

# Catálogo de pautas icônicas e famosas (altamente pesquisáveis + fotos reais inconfundíveis na NASA)
CATALOGO_PAUTAS_FAMOSAS_SHORT: list[dict[str, Any]] = [
    {
        "titulo": "O Pálido Ponto Azul: a foto que mudou a humanidade",
        "thumbnail_texto": "PONTO AZUL",
        "tema": "voyager",
        "capitulos": [
            {
                "titulo": "6 bilhões de km",
                "query_nasa": "Pale Blue Dot Voyager 1",
                "hud_metrica": "VOYAGER 1 · 1990 · 6 BI DE KM",
                "narracao": (
                    "Em 1990, a sonda Voyager 1 já estava a 6 bilhões de quilômetros da Terra. "
                    "A pedido de Carl Sagan, ela girou sua câmera para trás pela última vez. "
                    "Aquele pontinho menor que um pixel suspenso num raio de luz solar é tudo o que conhecemos. "
                    "Cada pessoa que você ama viveu ali."
                ),
            }
        ],
    },
    {
        "titulo": "O Sinal Wow!: 72 segundos que a ciência nunca explicou",
        "thumbnail_texto": "SINAL WOW!",
        "tema": "sinal_wow",
        "capitulos": [
            {
                "titulo": "15 de agosto de 1977",
                "query_nasa": "radio telescope deep space network",
                "hud_metrica": "FREQUÊNCIA: 1420 MHz · 72 SEG",
                "narracao": (
                    "Em 15 de agosto de 1977, o radiotelescópio Big Ear captou um sinal 30 vezes mais forte "
                    "que o ruído de fundo do espaço, vindo da constelação de Sagitário. Ele durou exatamente "
                    "72 segundos — e o astrônomo Jerry Ehman escreveu 'Wow!' na folha impressa. "
                    "Mais de 45 anos depois, ele nunca se repetiu."
                ),
            }
        ],
    },
    {
        "titulo": "O Disco de Ouro da Voyager: nossa mensagem para o cosmos",
        "thumbnail_texto": "DISCO DE OURO",
        "tema": "voyager",
        "capitulos": [
            {
                "titulo": "Garrafa no oceano cósmico",
                "query_nasa": "Voyager Golden Record",
                "hud_metrica": "VOYAGER 1 E 2 · 1977",
                "narracao": (
                    "Preso na lateral das sondas Voyager existe um disco de cobre banhado a ouro feito para "
                    "durar um bilhão de anos. Ele leva 115 imagens da Terra, saudações em 55 idiomas — incluindo "
                    "português —, sons de chuva, batimentos cardíacos e música. Se alguém um dia o encontrar, "
                    "saberá que não esteve sozinho."
                ),
            }
        ],
    },
    {
        "titulo": "Pilares da Criação: Hubble vs James Webb",
        "thumbnail_texto": "PILARES REAIS",
        "tema": "jwst",
        "capitulos": [
            {
                "titulo": "6.500 anos-luz",
                "query_nasa": "Pillars of Creation JWST",
                "hud_metrica": "NEBULOSA DA ÁGUIA · JWST",
                "narracao": (
                    "Essas colunas gigantes de gás e poeira na Nebulosa da Águia têm anos-luz de altura "
                    "e funcionam como um berçário de estrelas. Quando o James Webb olhou para elas em infravermelho, "
                    "a poeira ficou transparente — revelando centenas de estrelas recém-nascidas que o Hubble "
                    "não conseguia ver."
                ),
            }
        ],
    },
    {
        "titulo": "Oumuamua: o primeiro visitante de outra estrela",
        "thumbnail_texto": "OUMUAMUA",
        "tema": "interestelar",
        "capitulos": [
            {
                "titulo": "Visitante de fora",
                "query_nasa": "Oumuamua interstellar object",
                "hud_metrica": "DESCOBERTO EM OUT/2017",
                "narracao": (
                    "Em 2017, um objeto em formato alongado atravessou o Sistema Solar rápido demais para "
                    "estar preso ao Sol. Batizado de Oumuamua, ele acelerou levemente ao se afastar, sem exibir "
                    "a cauda brilhante de um cometa comum. Até hoje os astrônomos debatem do que exatamente ele era feito."
                ),
            }
        ],
    },
    {
        "titulo": "Terra Nascente: a foto acidental da Apollo 8",
        "thumbnail_texto": "TERRA NASCENTE",
        "tema": "apollo",
        "capitulos": [
            {
                "titulo": "Véspera de Natal de 1968",
                "query_nasa": "Earthrise Apollo 8",
                "hud_metrica": "APOLLO 8 · 24/12/1968",
                "narracao": (
                    "Os astronautas da Apollo 8 viajaram para fotografar crateras da Lua. Mas, ao contornar o lado "
                    "lunar, viram algo inesperado: o nosso planeta azul surgindo sobre o horizonte cinza e sem vida. "
                    "Bill Anders correu para pegar o filme colorido — e registrou a foto mais famosa do século XX."
                ),
            }
        ],
    },
]

CATALOGO_PAUTAS_FAMOSAS_LONGO: list[dict[str, Any]] = [
    {
        "titulo": "Voyager 1: A História Completa da Máquina Mais Distante da Humanidade",
        "thumbnail_texto": "VOYAGER 1",
        "tema": "voyager",
        "capitulos": [
            {
                "titulo": "Lançada em 1977",
                "query_nasa": "Voyager spacecraft launch Titan",
                "hud_metrica": "LANÇAMENTO · 5 SET 1977",
                "narracao": (
                    "Em 1977, os planetas gigantes do Sistema Solar estavam em um alinhamento raro que só acontece "
                    "a cada 175 anos. A NASA aproveitou a janela para lançar as sondas Voyager 1 e 2, inicialmente "
                    "planejadas para durar apenas cinco anos."
                ),
            },
            {
                "titulo": "O encontro histórico com Júpiter e Saturno",
                "query_nasa": "Jupiter Great Red Spot Voyager",
                "hud_metrica": "JÚPITER & SATURNO · 1979–1980",
                "narracao": (
                    "Pela primeira vez vimos de perto os vulcões ativos em Io, o oceano congelado de Europa e a "
                    "complexidade dos anéis de Saturno. Cada foto enviada exigiu anos de trabalho de engenharia "
                    "e mudou completamente os livros de astronomia."
                ),
            },
            {
                "titulo": "O Pálido Ponto Azul",
                "query_nasa": "Pale Blue Dot Voyager 1",
                "hud_metrica": "14 FEV 1990 · 6 BI DE KM",
                "narracao": (
                    "Depois de concluir sua missão principal, a Voyager 1 virou sua câmera uma última vez para "
                    "registrar a Terra. Carl Sagan transformou aquele pontinho azul em uma das maiores reflexões "
                    "sobre o nosso lugar no universo."
                ),
            },
            {
                "titulo": "O Disco de Ouro",
                "query_nasa": "Voyager Golden Record",
                "hud_metrica": "55 IDIOMAS · 115 IMAGENS",
                "narracao": (
                    "Caso uma civilização futura encontre a Voyager, o Disco de Ouro guarda músicas de diferentes "
                    "culturas, sons da natureza e saudações humanas em 55 línguas, além de um mapa pulsar indicando "
                    "a posição aproximada do Sol."
                ),
            },
            {
                "titulo": "Cruzando o espaço interestelar",
                "query_nasa": "Voyager interstellar space heliosphere",
                "hud_metrica": "HELIOAUSA · AGOSTO 2012",
                "narracao": (
                    "Em 2012, a Voyager 1 atravessou a heliopausa e se tornou o primeiro objeto feito pelo ser humano "
                    "a entrar no espaço interestelar, onde o vento solar perde força diante do meio entre as estrelas."
                ),
            },
            {
                "titulo": "Como ela ainda fala conosco hoje",
                "query_nasa": "Deep Space Network antenna NASA",
                "hud_metrica": "SINAL: ~23 HORAS DE VIAGEM",
                "narracao": (
                    "Mesmo funcionando com menos potência do que uma lâmpada comum e a mais de 24 bilhões de quilômetros, "
                    "a antena gigante da Deep Space Network continua captando seu sinal fraquíssimo — uma conversa "
                    "que leva quase um dia inteiro apenas para ir e outro para voltar."
                ),
            },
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

    raw_roteiro = config.get("roteiro")
    cfg_rot: dict[str, Any] = raw_roteiro if isinstance(raw_roteiro, dict) else {}
    diretrizes = str(cfg_rot.get("diretrizes", ""))
    raw_evitar = cfg_rot.get("palavras_evitar_titulo")
    evitar = [str(x) for x in raw_evitar] if isinstance(raw_evitar, list) else []

    eh_longo = modo == "longo"
    qtd_cap = "6 a 8 capítulos" if eh_longo else "1 capítulo único curto (22 a 35 segundos)"
    palavras = "1.400 a 1.900 palavras no total" if eh_longo else "55 a 85 palavras"

    temas_prioritarios = (
        "O Pálido Ponto Azul, Sondas Voyager 1 e 2, Disco de Ouro, Sinal Wow!, "
        "Pilares da Criação (Hubble vs Webb), Terra Nascente (Apollo 8), Oumuamua, "
        "Mensagem de Arecibo, Telescópio James Webb, Primeira foto do buraco negro M87*."
    )

    prompt = f"""
Crie um roteiro inédito em português do Brasil para o canal de astronomia real "Subsolo Cósmico".
Foque OBRIGATORIAMENTE em histórias espaciais FAMOSAS, icônicas e pesquisáveis: {temas_prioritarios}
Evite temas genéricos e repetidos como "o que acontece com seu corpo em...".
Diretrizes: {diretrizes}
Formato: {qtd_cap}, {palavras}.
Para cada capítulo, gere uma `query_nasa` ESPECÍFICA em inglês com o nome exato da missão/foto real
(ex.: "Pale Blue Dot Voyager 1", "Pillars of Creation JWST", "Earthrise Apollo 8") para que a imagem
combine 100% com a narração.
Evite totalmente no título: {evitar}.

Retorne APENAS um JSON válido no formato:
{{
  "titulo": "Título forte, famoso e cientificamente real (até 78 caracteres)",
  "thumbnail_texto": "MAX 3 PALAVRAS",
  "tema": "voyager|sinal_wow|jwst|apollo|interestelar|m87",
  "capitulos": [
    {{
      "titulo": "Nome do capítulo",
      "query_nasa": "nome exato da missao ou foto na NASA Image API",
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
        "generationConfig": {"temperature": 0.7, "responseMimeType": "application/json"},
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
    lista = CATALOGO_PAUTAS_FAMOSAS_LONGO if modo == "longo" else CATALOGO_PAUTAS_FAMOSAS_SHORT
    roteiro = dict(random.choice(lista))
    raw_roteiro = config.get("roteiro")
    cfg_rot: dict[str, Any] = raw_roteiro if isinstance(raw_roteiro, dict) else {}
    raw_evitar = cfg_rot.get("palavras_evitar_titulo")
    evitar = [str(x) for x in raw_evitar] if isinstance(raw_evitar, list) else []
    roteiro["titulo"] = validar_titulo_cientifico(str(roteiro["titulo"]), evitar)
    return roteiro
