# Motor v3 Espacial — Subsolo Cósmico

Pacote atualizado para tirar o **Subsolo Cósmico** (`@SubsoloCósmico1`) da zona morta de **1:43–2:16** e eliminar B-roll fora de contexto (bolhas, cavalos, prédios, aurora para buraco negro).

## O que mudou na v3
- **`src/capturador_nasa.py`**: busca imagens reais na **NASA Image & Video Library API** (`images-api.nasa.gov`, sem chave de API), bloqueia logos/diagramas/fotos de reuniões, evita repetição via `data/historico_midia.json` e carrega metadados de licença.
- **`src/motor_visual_espacial.py`**:
  - **Ken Burns anti-jitter**: supersampling (`scale=7680:-2` no longo) + cosseno suave baseado em `on` para eliminar tremor.
  - **Crédito CC BY 4.0 queimado em tela** (PNG transparente via Pillow — imune a bugs de escaping do `drawtext` com `*`, `:` e acentos).
  - **HUD minimalista de capítulo** (`CAP. 01 · ...` + métrica científica em ciano `#47D7FF`).
  - **Thumbnail limpa 1280×720** estilo JWST/NASA (máx. 3 palavras, gradiente esquerdo, selo discreto).
- **`src/gerador_roteiro_espacial.py`**: roteiros em **6 a 8 capítulos (10–15 min)** para vídeos longos e **20–35s** para Shorts, com validação que bloqueia fake news (`NASA escondeu`, `superfície de Júpiter`) e preserva asteriscos (`Sagitário A*`).

## Como instalar e testar
```bash
pip install -r requirements.txt
python3 main.py --modo teste --saida saida_teste
```

Para rodar em produção (GitHub Actions):
```bash
python3 main.py --modo longo --saida saida_v3
python3 main.py --modo short --saida saida_v3
```

## Checklist de licença CC BY 4.0
- NASA (`images-api.nasa.gov`): domínio público, **não** usar logo NASA como selo de endosso.
- ESA/Webb, ESA/Hubble e ESO: uso comercial permitido **desde que o crédito apareça em tela** (já automatizado pelo overlay PNG) e na descrição do vídeo.
- Evite imagens genéricas de `esa.int` (não é CC BY 4.0) e trilha sonora nativa do SpaceEngine.
