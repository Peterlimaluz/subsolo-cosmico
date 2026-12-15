import json
import os
import re
import requests

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


def _extrair_json(texto: str) -> dict:
    limpo = texto.strip()
    bloco = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", limpo, re.DOTALL)
    if bloco:
        limpo = bloco.group(1)
    return json.loads(limpo)


def gerar_roteiro_automatico(
    cfg: dict,
    formato: str = "shorts",
    titulos_ja_usados: list[str] | None = None,
) -> tuple[str | None, str | None]:
    """
    Gera um título único e um roteiro de narração original para o nicho configurado
    usando a API gratuita do Gemini (GEMINI_API_KEY), evitando repetir temas recentes.
    """
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None, None

    canal_nome = cfg["canal"]["nome"]
    nicho = cfg["canal"]["nicho"]
    eh_short = formato == "shorts"

    evitar = ""
    if titulos_ja_usados:
        lista = "\n".join(f"- {t}" for t in titulos_ja_usados[-20:])
        evitar = f"\nNÃO repita nem faça variações parecidas com estes títulos já publicados:\n{lista}\n"

    if eh_short:
        regras_tamanho = (
            "Formato: YouTube Shorts (30 a 45 segundos de fala).\n"
            "Escreva entre 75 e 115 palavras na narração.\n"
            "Abra nos primeiros 3 segundos com um gancho forte de curiosidade ou impacto."
        )
    else:
        regras_tamanho = (
            "Formato: Vídeo longo de YouTube (2 a 4 minutos de fala).\n"
            "Escreva entre 350 e 550 palavras na narração, dividido em gancho inicial, "
            "desenvolvimento com 3 pontos concretos e fechamento marcante."
        )

    prompt = (
        f"Você é roteirista especialista em canais dark de alta retenção no YouTube.\n"
        f"Canal: {canal_nome}\n"
        f"Nicho: {nicho}\n"
        f"Idioma: Português do Brasil (natural, envolvente, direto, sem clichês robóticos).\n"
        f"{regras_tamanho}\n"
        f"{evitar}\n"
        f"REGRAS IMPORTANTES:\n"
        f"- O título deve ter no máximo 75 caracteres, ser chamativo e único (sem aspas e sem símbolos < ou >).\n"
        f"- A narração deve ser texto corrido pronto para leitura em voz alta (sem rubricas como [corte], sem asteriscos, sem emojis).\n"
        f"- Responda APENAS com um JSON válido neste formato exato:\n"
        f'{{"titulo": "...", "narracao": "..."}}'
    )

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.9,
            "responseMimeType": "application/json",
        },
    }

    try:
        resp = requests.post(url, params={"key": api_key}, json=payload, timeout=45)
        if resp.status_code != 200:
            print(f"    [ERRO Gemini API] HTTP {resp.status_code}: {resp.text[:200]}")
            return None, None

        data = resp.json()
        texto_resp = data["candidates"][0]["content"]["parts"][0]["text"]
        parsed = _extrair_json(texto_resp)
        titulo = str(parsed.get("titulo", "")).strip()
        narracao = str(parsed.get("narracao", "")).strip()

        if len(titulo) < 8 or len(narracao) < 50:
            print("    [AVISO Gemini API] Retorno muito curto ou inválido.")
            return None, None

        return titulo, narracao

    except Exception as e:
        print(f"    [ERRO Gemini API] Falha ao gerar roteiro: {e}")
        return None, None
