"""
Gerador de Roteiros Espaciais v5 ("Abismo Cinematográfico & Retenção Viral") — Subsolo Cósmico.

Baseado em auditoria real dos maiores canais de espaço do Brasil (Desvende & Descubra,
Astrum Brasil, Ciência Todo Dia, Abismo Silencioso, Ao Infinito e Além):
- SHORTS (38-50s, 5 cenas rápidas): corte visual a cada 7-9s, hook imediato no 1º segundo,
  overlay de topo, escala chocante e pergunta de fechamento para disparar comentários.
- LONGOS (6-8 min, 6 capítulos × 2 cenas NASA + card de estatística): estrutura de
  mini-documentário com capítulos reais, dados de 2026 (James Webb, NASA, Voyager, Phoenix A*)
  e thumbnails de alto CTR com selo editorial e badge numérico.
- Quarentena anti-repetição de 8 temas em data/historico_temas_cosmico.json.
"""

from __future__ import annotations

import json
import os
import random
import re
from pathlib import Path
from typing import Any

import requests

ARQUIVO_HISTORICO_TEMAS = Path("data/historico_temas_cosmico.json")

# ---------------------------------------------------------------------------
# CATÁLOGO DE SHORTS VIRAIS v5 (5 cenas rápidas por Short = ~40-48 segundos)
# ---------------------------------------------------------------------------
CATALOGO_SHORTS_V5: list[dict[str, Any]] = [
    {
        "tema": "phoenix_a_maior_buraco_negro",
        "titulo": "Esse é o MAIOR Buraco Negro Já Encontrado no Universo ⚫😱 #shorts",
        "thumbnail_texto": "100 BILHÕES DE SÓIS",
        "selo_thumb": "NOVO RECORDE",
        "badge_escala": "PHOENIX A* · 590 BI KM",
        "hook_topo": "TON 618 PERDEU O TRONO",
        "capitulos": [
            {
                "titulo": "O novo monstro",
                "query_nasa": "black hole accretion disk simulation NASA",
                "hud_metrica": "PHOENIX A* · 100 BI SÓIS",
                "narracao": (
                    "Se você achava que o TON 618 era o maior buraco negro do universo, ele acabou de perder o posto."
                ),
            },
            {
                "titulo": "Escala impossível",
                "query_nasa": "Phoenix Cluster galaxy Chandra X-ray NASA",
                "hud_metrica": "5,8 BILHÕES DE ANOS-LUZ",
                "narracao": (
                    "No coração do Aglomerado de Phoenix existe um colosso chamado Phoenix A, com cem bilhões de vezes a massa do nosso Sol."
                ),
            },
            {
                "titulo": "Engole o Sistema Solar",
                "query_nasa": "Solar System planets scale NASA",
                "hud_metrica": "DIÂMETRO: 590 BILHÕES KM",
                "narracao": (
                    "O horizonte de eventos dele tem quinhentos e noventa bilhões de quilômetros. "
                    "Nosso Sistema Solar inteiro, até além de Plutão, caberia lá dentro mais de cem vezes seguidas."
                ),
            },
            {
                "titulo": "Fábrica de estrelas",
                "query_nasa": "supermassive black hole jet galaxy Hubble",
                "hud_metrica": "CRESCE 60 SÓIS POR ANO",
                "narracao": (
                    "E o mais assustador: ele ainda está crescendo, devorando o equivalente a sessenta sóis por ano."
                ),
            },
            {
                "titulo": "Você encarava?",
                "query_nasa": "deep space galaxies James Webb",
                "hud_metrica": "SUBSOLO CÓSMICO",
                "narracao": (
                    "Se um monstro desses existisse na nossa galáxia, a Via Láctea inteira giraria sob o comando dele. "
                    "Isso te fascina ou te dá arrepio? Comenta aqui."
                ),
            },
        ],
    },
    {
        "tema": "james_webb_tres_buracos_negros_2026",
        "titulo": "O James Webb Acabou de Flagrar 3 Buracos Negros Prestes a Colidir 🔭 #shorts",
        "thumbnail_texto": "3 BURACOS NEGROS",
        "selo_thumb": "JAMES WEBB 2026",
        "badge_escala": "COLISÃO CÓSMICA REAL",
        "hook_topo": "FLAGRA DO JAMES WEBB",
        "capitulos": [
            {
                "titulo": "O impossível aconteceu",
                "query_nasa": "James Webb Space Telescope deep field galaxies",
                "hud_metrica": "JWST · DESCOBERTA 2026",
                "narracao": (
                    "O Telescópio James Webb apontou para o universo primordial e flagrou algo que os astrônomos achavam quase impossível."
                ),
            },
            {
                "titulo": "Trio supermassivo",
                "query_nasa": "merging galaxies black holes Hubble NASA",
                "hud_metrica": "ATÉ 80 MILHÕES DE SÓIS",
                "narracao": (
                    "Uma única galáxia abrigando três buracos negros supermassivos ao mesmo tempo, sendo que o maior tem oitenta milhões de vezes a massa do Sol."
                ),
            },
            {
                "titulo": "Dança da morte",
                "query_nasa": "binary black holes gravitational waves NASA",
                "hud_metrica": "FUSÃO IMINENTE",
                "narracao": (
                    "Dois deles estão tão colados que já iniciaram a dança final antes de se fundir, "
                    "enquanto o terceiro observa pronto para entrar na colisão."
                ),
            },
            {
                "titulo": "Quebrando a teoria",
                "query_nasa": "early universe quasars James Webb",
                "hud_metrica": "UNIVERSO PRIMORDIAL",
                "narracao": (
                    "O choque é que o Webb está achando muito mais gigantes jovens do que nossos modelos conseguiam explicar."
                ),
            },
            {
                "titulo": "O que vem aí?",
                "query_nasa": "Milky Way Andromeda collision NASA",
                "hud_metrica": "COMENTA ABAIXO",
                "narracao": (
                    "Quando esses monstros colidem, eles fazem o próprio espaço-tempo tremer. "
                    "Você acha que o James Webb ainda vai encontrar vida fora da Terra? Comenta."
                ),
            },
        ],
    },
    {
        "tema": "buraco_negro_moeda_terra",
        "titulo": "E Se Um Buraco Negro do Tamanho de Uma Moeda Nascesse na Terra? 🪙⚫ #shorts",
        "thumbnail_texto": "TAMANHO DE MOEDA",
        "selo_thumb": "SIMULAÇÃO REAL",
        "badge_escala": "MASSA DA TERRA EM 1,8 CM",
        "hook_topo": "1,8 CM QUE ENGOLIRIA TUDO",
        "capitulos": [
            {
                "titulo": "A moeda mortal",
                "query_nasa": "black hole gravity warp light NASA",
                "hud_metrica": "RAIO DE SCHWARZSCHILD",
                "narracao": (
                    "Se você espremesse a Terra inteira até ela caber numa moeda de um real, ela viraria um buraco negro."
                ),
            },
            {
                "titulo": "O primeiro segundo",
                "query_nasa": "Earth from space night lights ISS NASA",
                "hud_metrica": "SEGUNDO 01 · QUEDA LIVRE",
                "narracao": (
                    "Se essa moedinha aparecesse na sua mão, ela não ficaria parada. "
                    "Pela densidade absurda, atravessaria o chão instantaneamente como ferro quente na manteiga."
                ),
            },
            {
                "titulo": "Comendo o núcleo",
                "query_nasa": "Earth core magma tectonic NASA",
                "hud_metrica": "DEVORANDO O NÚCLEO",
                "narracao": (
                    "Ela cairia até o centro da Terra, voltaria para o outro lado e ficaria oscilando, "
                    "arrancando toneladas de rocha e magma a cada passagem."
                ),
            },
            {
                "titulo": "O fim dos oceanos",
                "query_nasa": "asteroid impact Earth atmosphere NASA",
                "hud_metrica": "CROSTA EM COLAPSO",
                "narracao": (
                    "A radiação gerada pela matéria sendo triturada aqueceria o planeta por dentro, "
                    "provocando megaterremotos e evaporando os oceanos."
                ),
            },
            {
                "titulo": "O que sobraria?",
                "query_nasa": "Moon orbiting Earth space NASA",
                "hud_metrica": "A LUA NEM SENTIRIA",
                "narracao": (
                    "No final, sobraria uma bolinha invisível no vazio. E o detalhe mais bizarro: "
                    "a Lua continuaria orbitando exatamente igual. Qual cenário é pior: isso ou um asteroide?"
                ),
            },
        ],
    },
    {
        "tema": "venus_destruiu_sondas_127_min",
        "titulo": "Por Que Nenhuma Sonda Sobrevive Mais de 2 Horas em Vênus 🔥🪐 #shorts",
        "thumbnail_texto": "127 MINUTOS DE VIDA",
        "selo_thumb": "PLANETA LETAL",
        "badge_escala": "465 °C · 92 ATM",
        "hook_topo": "DERRETE CHUMBO NA HORA",
        "capitulos": [
            {
                "titulo": "O gêmeo infernal",
                "query_nasa": "Venus planet clouds Mariner Akatsuki NASA",
                "hud_metrica": "VÊNUS · 465 °C",
                "narracao": (
                    "Vênus é quase do mesmo tamanho da Terra, mas pousar lá é assinar uma sentença de morte instantânea."
                ),
            },
            {
                "titulo": "Pressão de abismo",
                "query_nasa": "Venus surface radar Magellan NASA",
                "hud_metrica": "PRESSÃO: 92 VEZES A TERRA",
                "narracao": (
                    "A atmosfera é tão densa que a pressão no chão equivale a estar quase um quilômetro abaixo do oceano, "
                    "esmagando metal como se fosse lata de refrigerante."
                ),
            },
            {
                "titulo": "Chuva de ácido",
                "query_nasa": "Venus atmosphere sulfuric acid clouds NASA",
                "hud_metrica": "ÁCIDO SULFÚRICO",
                "narracao": (
                    "Lá em cima chove ácido sulfúrico, mas o calor de quatrocentos e sessenta e cinco graus é tão brutal "
                    "que a chuva evapora antes mesmo de tocar o solo."
                ),
            },
            {
                "titulo": "O recorde da Venera 13",
                "query_nasa": "Venera Venus surface Soviet probe",
                "hud_metrica": "RECORDE: 127 MINUTOS",
                "narracao": (
                    "Em 1982, a sonda blindada Venera 13 conseguiu mandar as únicas fotos coloridas do chão de Vênus. "
                    "Ela durou exatos cento e vinte e sete minutos antes de derreter."
                ),
            },
            {
                "titulo": "Vida nas nuvens?",
                "query_nasa": "Venus clouds ultraviolet NASA",
                "hud_metrica": "50 KM DE ALTITUDE",
                "narracao": (
                    "Hoje cientistas estudam se micróbios poderiam flutuar nas nuvens mais frias de Vênus. "
                    "Você acha que existe vida lá em cima? Comenta SIM ou NÃO."
                ),
            },
        ],
    },
    {
        "tema": "planetas_bebes_james_webb_2026",
        "titulo": "James Webb Flagra Planetas-Bebês Disparando Explosões Como Estrelas 🌠 #shorts",
        "thumbnail_texto": "PLANETAS EXPLOSIVOS",
        "selo_thumb": "DEZEMBRO 2026",
        "badge_escala": "DESCOBERTA INÉDITA JWST",
        "hook_topo": "NUNCA VISTO ANTES",
        "capitulos": [
            {
                "titulo": "Flagra inédito",
                "query_nasa": "Orion Nebula protoplanetary disk James Webb",
                "hud_metrica": "JWST · DEZEMBRO 2026",
                "narracao": (
                    "Em dezembro de 2026, astrônomos usando o James Webb flagraram planetas recém-nascidos fazendo algo que só estrelas deveriam fazer."
                ),
            },
            {
                "titulo": "Erupções colossais",
                "query_nasa": "solar flare coronal mass ejection NASA SDO",
                "hud_metrica": "ERUPÇÕES ENERGÉTICAS",
                "narracao": (
                    "Esses mundos bebês estavam disparando explosões luminosas violentas de energia, "
                    "muito parecidas com tempestades solares."
                ),
            },
            {
                "titulo": "Berçário cósmico",
                "query_nasa": "Carina Nebula star forming region James Webb",
                "hud_metrica": "PLANETAS EM FORMAÇÃO",
                "narracao": (
                    "Nenhuma teoria previa que objetos com massa de planeta pudessem liberar clarões tão poderosos enquanto ainda estão se formando."
                ),
            },
            {
                "titulo": "Pistas de exoluas",
                "query_nasa": "exoplanet moon rings artist concept NASA",
                "hud_metrica": "3 POSSÍVEIS EXOLUAS",
                "narracao": (
                    "O mesmo monitoramento já levantou pistas de três possíveis luas fora do Sistema Solar nascendo no meio desse caos."
                ),
            },
            {
                "titulo": "A Terra já foi assim?",
                "query_nasa": "early Earth formation volcanic NASA",
                "hud_metrica": "SUBSOLO CÓSMICO",
                "narracao": (
                    "Olhar para esses planetas bebês é como assistir a um filme de quatro bilhões de anos atrás sobre o nosso próprio nascimento. "
                    "Qual descoberta do Webb mais te impressionou até hoje?"
                ),
            },
        ],
    },
    {
        "tema": "som_real_buraco_negro_perseu",
        "titulo": "O Som Real de Um Buraco Negro Que a NASA Conseguiu Gravar 🔊⚫ #shorts",
        "thumbnail_texto": "O SOM DO ABISMO",
        "selo_thumb": "ÁUDIO REAL NASA",
        "badge_escala": "240 MILHÕES ANOS-LUZ",
        "hook_topo": "O ESPAÇO NÃO É MUDO",
        "capitulos": [
            {
                "titulo": "O mito do silêncio",
                "query_nasa": "Perseus galaxy cluster black hole sound NASA Chandra",
                "hud_metrica": "AGLOMERADO DE PERSEU",
                "narracao": (
                    "Todo mundo aprende na escola que não existe som no espaço. Mas a NASA provou que isso não é totalmente verdade."
                ),
            },
            {
                "titulo": "Ondas no gás quente",
                "query_nasa": "Chandra X-ray galaxy cluster gas ripples",
                "hud_metrica": "240 MILHÕES ANOS-LUZ",
                "narracao": (
                    "No Aglomerado de Perseu, um buraco negro gigante está cercado por tanto gás quente que suas erupções criam ondas de pressão reais."
                ),
            },
            {
                "titulo": "A nota mais grave",
                "query_nasa": "black hole M87 Event Horizon Telescope",
                "hud_metrica": "57 OITAVAS ABAIXO DO DÓ",
                "narracao": (
                    "Essas ondas formam uma nota musical cinquenta e sete oitavas abaixo do dó central. "
                    "Um som tão grave que nenhum ouvido humano jamais conseguiria escutar."
                ),
            },
            {
                "titulo": "Tradução da NASA",
                "query_nasa": "deep space nebula dark eerie Hubble",
                "hud_metrica": "SONIFICAÇÃO NASA",
                "narracao": (
                    "Quando os engenheiros aceleraram a frequência milhões de vezes para ficarem audíveis, "
                    "o resultado pareceu o lamento profundo de um filme de terror cósmico."
                ),
            },
            {
                "titulo": "O universo canta",
                "query_nasa": "pulsar neutron star beams NASA",
                "hud_metrica": "COMENTA ABAIXO",
                "narracao": (
                    "O espaço pode ser silencioso perto de nós, mas em escala galáctica ele vibra o tempo todo. "
                    "Você teria coragem de ouvir esse som no escuro com fone de ouvido?"
                ),
            },
        ],
    },
    {
        "tema": "voyager_muro_de_fogo_24_bi_km",
        "titulo": "A Barreira de 30.000 °C Que a Voyager Encontrou na Borda do Sistema Solar 🚀 #shorts",
        "thumbnail_texto": "MURO DE 30.000 °C",
        "selo_thumb": "FRONTEIRA REAL",
        "badge_escala": "VOYAGER · 24 BI KM",
        "hook_topo": "A BORDA DO SISTEMA SOLAR",
        "capitulos": [
            {
                "titulo": "O muro invisível",
                "query_nasa": "Voyager heliopause solar system boundary NASA",
                "hud_metrica": "HELIOPAUSA · 18 BI KM",
                "narracao": (
                    "Quando a sonda Voyager 2 atravessou a fronteira final do Sistema Solar, os sensores registraram algo bizarro: uma parede de plasma a trinta mil graus."
                ),
            },
            {
                "titulo": "Por que não derreteu?",
                "query_nasa": "Voyager spacecraft deep space artist NASA",
                "hud_metrica": "PLASMA EXTREMAMENTE RARO",
                "narracao": (
                    "Mesmo mais quente que a superfície do Sol, a sonda passou intacta. "
                    "O segredo é que as partículas ali são tão espalhadas que quase não encostam no metal para transferir calor."
                ),
            },
            {
                "titulo": "Além do Sol",
                "query_nasa": "interstellar medium stars Milky Way Hubble",
                "hud_metrica": "ESPAÇO INTERESTELAR",
                "narracao": (
                    "Aquele muro marca o ponto exato onde o vento do nosso Sol perde força e o vento de outras estrelas mortas assume o controle."
                ),
            },
            {
                "titulo": "Quase sem bateria",
                "query_nasa": "Voyager Golden Record NASA",
                "hud_metrica": "49 ANOS VOANDO",
                "narracao": (
                    "Lançadas em 1977, as Voyagers já estão a mais de vinte e quatro bilhões de quilômetros "
                    "e um simples comando da Terra leva quase um dia inteiro para chegar."
                ),
            },
            {
                "titulo": "O silêncio eterno",
                "query_nasa": "Pale Blue Dot Voyager 1",
                "hud_metrica": "SUBSOLO CÓSMICO",
                "narracao": (
                    "Em poucos anos a bateria nuclear vai acabar, e elas vão vagar mudas pela galáxia por bilhões de anos. "
                    "Você acha que alguém vai encontrar o Disco de Ouro um dia?"
                ),
            },
        ],
    },
    {
        "tema": "planeta_chove_vidro_8700kmh",
        "titulo": "O Planeta Azul Onde Chove VIDRO Derretido a 8.700 km/h 🪐😱 #shorts",
        "thumbnail_texto": "CHOVE VIDRO A 8.700 KM/H",
        "selo_thumb": "EXOPLANETA LETAL",
        "badge_escala": "7X A VELOCIDADE DO SOM",
        "hook_topo": "PARECE A TERRA, MAS MATA",
        "capitulos": [
            {
                "titulo": "Ilusão azul",
                "query_nasa": "HD 189733b blue exoplanet NASA",
                "hud_metrica": "64 ANOS-LUZ DA TERRA",
                "narracao": (
                    "De longe esse planeta azul-cobalto parece um paraíso oceânico igual à Terra. "
                    "Mas chegar perto significa ser triturado em segundos."
                ),
            },
            {
                "titulo": "Furacão supersônico",
                "query_nasa": "hot Jupiter exoplanet storm NASA",
                "hud_metrica": "VENTOS: 8.700 KM/H",
                "narracao": (
                    "Os ventos lá sopram a oito mil e setecentos quilômetros por hora, sete vezes mais rápidos que a velocidade do som."
                ),
            },
            {
                "titulo": "Chuva horizontal",
                "query_nasa": "exoplanet atmosphere Hubble Spitzer NASA",
                "hud_metrica": "CHUVA DE SILICATO",
                "narracao": (
                    "E o pior não é o vento: a atmosfera é cheia de partículas de silicato que condensam em lâminas de vidro derretido voando na horizontal."
                ),
            },
            {
                "titulo": "Calor de fornalha",
                "query_nasa": "exoplanet close to star artist concept NASA",
                "hud_metrica": "TEMPERATURA: 1.000 °C",
                "narracao": (
                    "Ele orbita tão colado na própria estrela que completa um ano em apenas dois dias terrestres, sob mil graus de calor constante."
                ),
            },
            {
                "titulo": "Enganado pela cor",
                "query_nasa": "Earth blue marble space NASA",
                "hud_metrica": "COMENTA ABAIXO",
                "narracao": (
                    "No universo, nem tudo que é azul tem água. Às vezes é só uma tempestade infinita de vidro. "
                    "Você toparia ver esse planeta de uma nave blindada?"
                ),
            },
        ],
    },
]

# ---------------------------------------------------------------------------
# CATÁLOGO DE LONGOS CINEMATOGRÁFICOS v5 (6 capítulos × 2 cenas NASA = 12 cenas + card)
# Duração real com AntonioNeural (-4%): ~5 a 7 minutos (alto Watch Time!)
# ---------------------------------------------------------------------------
CATALOGO_LONGOS_V5: list[dict[str, Any]] = [
    {
        "tema": "longo_phoenix_a_monstros_cosmicos",
        "titulo": "Phoenix A*: O Monstro de 100 Bilhões de Sóis Que Quebrou a Astronomia",
        "thumbnail_texto": "100 BILHÕES DE SÓIS",
        "selo_thumb": "ESCALA REAL",
        "badge_escala": "MAIOR BURACO NEGRO",
        "card_estatistica": {
            "numero": "100 BILHÕES",
            "rotulo": "MASSAS SOLARES EM UM ÚNICO OBJETO",
            "comparacao": "25.000x maior que o buraco negro da Via Láctea",
        },
        "capitulos": [
            {
                "titulo": "O Trono Que Caiu",
                "hud_metrica": "PHOENIX A* · 5,8 BI ANOS-LUZ",
                "queries_nasa": [
                    "black hole accretion disk simulation NASA",
                    "Phoenix Cluster Chandra X-ray Hubble NASA",
                ],
                "narracao": (
                    "Durante anos, sempre que alguém perguntava qual era o maior buraco negro já descoberto no universo, "
                    "a resposta vinha na ponta da língua: TON 618. Com cerca de sessenta e seis bilhões de massas solares, "
                    "ele parecia estar no limite físico do que a natureza era capaz de construir. "
                    "Mas a astronomia moderna tem o hábito de humilhar qualquer limite que tentamos impor ao cosmos. "
                    "A cinco vírgula oito bilhões de anos-luz da Terra, no coração de um dos aglomerados de galáxias mais energéticos já observados, "
                    "esconde-se um objeto tão desproporcional que redefine tudo o que sabíamos sobre gravidade extrema: Phoenix A estrela. "
                    "Neste documentário do Subsolo Cósmico, vamos cruzar a escala real desse colosso, entender como ele chegou a cem bilhões de sóis "
                    "e descobrir o que aconteceria com a nossa galáxia se ele estivesse aqui do lado."
                ),
            },
            {
                "titulo": "A Escala Que o Cérebro Não Processa",
                "hud_metrica": "DIÂMETRO: 590 BILHÕES KM",
                "queries_nasa": [
                    "Solar System planets scale NASA",
                    "Sagittarius A black hole Event Horizon Telescope",
                ],
                "narracao": (
                    "Para começar a sentir o tamanho de Phoenix A, precisamos de uma régua que conhecemos. "
                    "No centro da nossa Via Láctea existe Sagitário A estrela, um buraco negro supermassivo com quatro milhões de vezes a massa do Sol. "
                    "Parece gigantesco, certo? Agora compare: Phoenix A é vinte e cinco mil vezes mais massivo que o monstro do nosso próprio quintal. "
                    "Ele sozinho carrega quase dez por cento da massa de todas as estrelas da Via Láctea somadas. "
                    "O diâmetro do seu horizonte de eventos chega a impressionantes quinhentos e noventa bilhões de quilômetros. "
                    "Se você disparasse um feixe de luz de uma ponta à outra dessa sombra cósmica, a luz — a coisa mais rápida do universo — "
                    "levaria cerca de vinte e três dias inteiros só para atravessar o diâmetro dele. "
                    "Nosso Sistema Solar inteiro, incluindo a órbita distante de Plutão, caberia ali dentro mais de cem vezes lado a lado."
                ),
            },
            {
                "titulo": "Como Nasce Um Colosso Impossível",
                "hud_metrica": "CRESCIMENTO: 60 SÓIS/ANO",
                "queries_nasa": [
                    "colliding galaxies Hubble NASA",
                    "quasar active galactic nucleus NASA",
                ],
                "narracao": (
                    "A pergunta que tirou o sono dos astrofísicos foi imediata: como um buraco negro fica tão grande se o universo tem menos de quatorze bilhões de anos? "
                    "Buracos negros normais nascem quando estrelas massivas morrem em supernovas, deixando sementes de apenas dez a cem massas solares. "
                    "Mesmo engolindo matéria sem parar, uma semente pequena simplesmente não teria tempo suficiente para virar cem bilhões de sóis. "
                    "A explicação mais aceita envolve um banquete violento no universo primordial: fusões em cascata de galáxias inteiras dentro de um aglomerado superdenso, "
                    "somadas ao colapso direto de nuvens colossais de gás frio antes mesmo de formarem estrelas. "
                    "E o mais impressionante é que Phoenix A não parou de comer. "
                    "Enquanto a maioria dos buracos negros gigantes adormece porque seus jatos de radiação espantam o gás ao redor, "
                    "no Aglomerado de Phoenix o gás esfria rápido demais e despenca em direção ao centro, alimentando o gigante com cerca de sessenta massas solares todo santo ano."
                ),
            },
            {
                "titulo": "O Paradoxo de Cair Lá Dentro",
                "hud_metrica": "GRAVIDADE DE MARÉ SUAVE",
                "queries_nasa": [
                    "black hole gravitational lensing NASA",
                    "astronaut spacewalk deep space NASA",
                ],
                "narracao": (
                    "Aqui entra um dos paradoxos mais fascinantes da relatividade geral de Einstein. "
                    "Se você caísse em um buraco negro pequeno, com dez vezes a massa do Sol, morreria muito antes de encostar no horizonte de eventos. "
                    "A gravidade puxaria seus pés com muito mais violência do que a sua cabeça, esticando seu corpo em um fio de átomos — a famosa espaguetificação. "
                    "Mas em Phoenix A acontece o exato oposto. Como o horizonte de eventos está a centenas de bilhões de quilômetros da singularidade central, "
                    "a diferença de gravidade entre sua cabeça e seus pés na borda é praticamente imperceptível. "
                    "Você cruzaria o ponto sem retorno sem sentir nenhum puxão imediato, sem aviso, sem barulho. "
                    "Você só descobriria que cruzou a fronteira tarde demais, quando percebesse que toda direção possível no espaço agora aponta inevitavelmente para o futuro no centro."
                ),
            },
            {
                "titulo": "O Limite Teórico da Física",
                "hud_metrica": "LIMITE DE 50 A 100 BI SÓIS",
                "queries_nasa": [
                    "James Webb Space Telescope deep field",
                    "supermassive black hole jet M87 NASA",
                ],
                "narracao": (
                    "Durante muito tempo, cálculos teóricos sugeriam que um buraco negro que cresce apenas puxando gás não deveria passar de cinquenta bilhões de massas solares. "
                    "Acima disso, o disco de acreção em volta dele se tornaria instável e se fragmentaria em estrelas antes de cair para dentro. "
                    "Phoenix A opera justamente nessa fronteira proibida, provando que fusões entre buracos negros já gigantescos conseguem furar esse teto. "
                    "E em 2026, com os olhos infravermelhos do Telescópio Espacial James Webb enxergando cada vez mais fundo no passado cósmico, "
                    "astrônomos já começam a desconfiar que monstros da classe de Phoenix A podem não ser tão solitários quanto imaginávamos."
                ),
            },
            {
                "titulo": "O Fim Lento do Maior Gigante",
                "hud_metrica": "RADIAÇÃO HAWKING",
                "queries_nasa": [
                    "deep space stars dark cosmos Hubble",
                    "Milky Way night sky cosmos NASA",
                ],
                "narracao": (
                    "Mesmo o objeto mais imponente do universo conhecido tem data de validade. "
                    "Segundo a radiação Hawking, buracos negros perdem energia lentamente ao longo de escalas de tempo quase inconcebíveis. "
                    "Quando todas as estrelas do universo já tiverem se apagado há trilhões de anos, "
                    "Phoenix A ainda estará lá, reinando em absoluta escuridão por um número de anos com mais de cem zeros. "
                    "Ele é um lembrete silencioso de que a nossa noção humana de grandeza não chega nem perto do que o cosmos constrói no escuro. "
                    "Se você curtiu essa viagem pela escala real do universo, inscreva-se no Subsolo Cósmico e conta nos comentários: "
                    "qual objeto extremo do espaço você quer ver dissecado no próximo documentário?"
                ),
            },
        ],
    },
    {
        "tema": "longo_venus_planeta_mais_mortal",
        "titulo": "Vênus: Por Que Nosso Vizinho Destruiu Todas as Sondas em Menos de 2 Horas",
        "thumbnail_texto": "O PLANETA MAIS MORTAL",
        "selo_thumb": "ALERTA CÓSMICO",
        "badge_escala": "465 °C · CHUVA ÁCIDA",
        "card_estatistica": {
            "numero": "127 MIN",
            "rotulo": "RECORDE DE SOBREVIVÊNCIA NA SUPERFÍCIE",
            "comparacao": "Venera 13 (1982) sob 465 °C e 92 atm de pressão",
        },
        "capitulos": [
            {
                "titulo": "O Engano da Estrela D'Alva",
                "hud_metrica": "VÊNUS · 40 MILHÕES KM",
                "queries_nasa": [
                    "Venus planet clouds Mariner NASA",
                    "Venus Earth size comparison NASA",
                ],
                "narracao": (
                    "Olhando da Terra ao amanhecer, Vênus parece o astro mais sereno do céu. "
                    "Ele brilha mais forte que qualquer estrela, tem quase o mesmo diâmetro do nosso planeta, massa semelhante e gravidade parecida. "
                    "Por séculos, astrônomos e escritores juravam que sob aquele véu branco espesso existiam selvas tropicais, oceanos quentes e talvez até vida avançada. "
                    "Foi só na Era Espacial, quando enviamos as primeiras sondas para mergulhar naquelas nuvens, que a ilusão virou pesadelo. "
                    "Vênus não é um paraíso irmão da Terra: ele é o ambiente planetário mais hostil de todo o Sistema Solar. "
                    "Hoje no Subsolo Cósmico vamos reviver a batalha da engenharia contra o inferno venusiano e descobrir por que a ciência quer voltar lá."
                ),
            },
            {
                "titulo": "A Armadilha do Efeito Estufa Descontrolado",
                "hud_metrica": "465 °C DIA E NOITE",
                "queries_nasa": [
                    "Venus atmosphere Akatsuki ultraviolet NASA",
                    "Sun flare solar radiation NASA",
                ],
                "narracao": (
                    "Mercúrio fica muito mais perto do Sol, mas Vênus é ainda mais quente. "
                    "O motivo está na sua atmosfera sufocante, composta por mais de noventa e seis por cento de dióxido de carbono. "
                    "Ela age como um cobertor de chumbo térmico: deixa parte da radiação solar entrar, mas impede que o calor escape de volta para o espaço. "
                    "O resultado é uma fornalha uniforme de quatrocentos e sessenta e cinco graus Celsius — quente o suficiente para derreter chumbo e zinco "
                    "tanto ao meio-dia quanto na meia-noite polar. "
                    "Não existe sombra fresca em Vênus. Não existe inverno. A atmosfera inteira circula calor como um forno industrial pressurizado."
                ),
            },
            {
                "titulo": "A Guerra das Sondas Venera",
                "hud_metrica": "VENERA 7 A 13 · 1970-1982",
                "queries_nasa": [
                    "Venus surface radar Magellan NASA",
                    "spacecraft landing probe concept NASA",
                ],
                "narracao": (
                    "Nas décadas de sessenta e setenta, a União Soviética travou uma das batalhas de engenharia mais teimosas da história humana. "
                    "As primeiras sondas enviadas a Vênus foram literalmente esmagadas no ar antes mesmo de enxergar o chão, "
                    "porque ninguém imaginava que a pressão na superfície era noventa e duas vezes maior que a da Terra — "
                    "o equivalente a mergulhar novecentos metros abaixo do nível do mar. "
                    "Os engenheiros tiveram que redesenhar as cápsulas como submarinos blindados de titânio, pré-resfriados a menos dez graus antes de entrar na atmosfera. "
                    "Em 1982, a lendária Venera 13 finalmente pousou, abriu a tampa da câmera e transmitiu as únicas imagens coloridas panorâmicas da superfície de Vênus. "
                    "Ela registrou rochas vulcânicas alaranjadas sob um céu cor de enxofre e resistiu por exatos cento e vinte e sete minutos antes que seus circuitos derretessem para sempre."
                ),
            },
            {
                "titulo": "Chuva Que Nunca Toca o Chão",
                "hud_metrica": "NUVENS DE ÁCIDO SULFÚRICO",
                "queries_nasa": [
                    "Venus clouds atmosphere NASA",
                    "volcano lava planetary surface NASA",
                ],
                "narracao": (
                    "Enquanto um vento furioso gira ao redor do planeta em apenas quatro dias terrestres, "
                    "camadas densas de nuvens despejam chuva constante de ácido sulfúrico. "
                    "Mas existe um fenômeno chamado virga: o ar perto da superfície é tão escaldante que as gotas de ácido evaporam a vinte e cinco quilômetros de altura, "
                    "sem nunca conseguir molhar as planícies vulcânicas lá embaixo. "
                    "E por falar em vulcões, reanálises recentes dos dados de radar da sonda Magalhães da NASA confirmaram que Vênus não está geologicamente morto: "
                    "há aberturas vulcânicas mudando de formato e derramando lava fresca na superfície ainda hoje."
                ),
            },
            {
                "titulo": "O Passado Habitável Perdido",
                "hud_metrica": "HÁ 3 BILHÕES DE ANOS",
                "queries_nasa": [
                    "early Earth ocean planet NASA",
                    "exoplanet habitable zone NASA",
                ],
                "narracao": (
                    "O detalhe mais perturbador sobre Vênus é que ele provavelmente nem sempre foi esse inferno. "
                    "Modelos climáticos da NASA indicam que, durante os primeiros dois ou três bilhões de anos do Sistema Solar, "
                    "quando o Sol era mais jovem e menos luminoso, Vênus pode ter tido temperaturas amenas e oceanos líquidos rasos. "
                    "Em algum ponto catastrófico — talvez uma erupção vulcânica global que liberou bilhões de toneladas de gás carbônico — "
                    "os oceanos ferveram, o vapor amplificou o calor e o planeta entrou em um ciclo irreversível. "
                    "Estudar Vênus é olhar para um espelho sombrio do que pode acontecer com um planeta rochoso quando o equilíbrio climático se rompe."
                ),
            },
            {
                "titulo": "O Retorno da Humanidade a Vênus",
                "hud_metrica": "DAVINCI · VERITAS · ENVISION",
                "queries_nasa": [
                    "DAVINCI Venus probe NASA",
                    "Venus solar system space NASA",
                ],
                "narracao": (
                    "Depois de décadas focando quase exclusivamente em Marte, as agências espaciais voltaram os olhos para nosso vizinho esquecido. "
                    "A missão DAVINCI da NASA foi projetada para mergulhar uma sonda química pelas nuvens venusianas medindo cada camada da atmosfera, "
                    "enquanto a VERITAS e a europeia EnVision vão mapear o relevo e os vulcões ativos em altíssima resolução. "
                    "E a cinquenta quilômetros de altitude, onde a pressão e a temperatura são surpreendentemente parecidas com as da Terra, "
                    "cientistas ainda debatem se bolhas de nuvens poderiam abrigar vida microbiana extrema. "
                    "Inscreva-se no Subsolo Cósmico e deixa nos comentários: você acha que vale mais investir em Marte ou desvendar os segredos de Vênus?"
                ),
            },
        ],
    },
    {
        "tema": "longo_fronteira_silenciosa_voyager",
        "titulo": "A Fronteira Silenciosa: O Ponto Mais Distante Que a Humanidade Já Alcançou",
        "thumbnail_texto": "O LIMITE HUMANO",
        "selo_thumb": "24 BILHÕES DE KM",
        "badge_escala": "VOYAGER 1 NO ESCURO",
        "card_estatistica": {
            "numero": "24,9 BI KM",
            "rotulo": "DISTÂNCIA DA VOYAGER 1 ATÉ A TERRA",
            "comparacao": "Um sinal de rádio leva mais de 22 horas só para ir",
        },
        "capitulos": [
            {
                "titulo": "Um Sinal Que Leva Um Dia",
                "hud_metrica": "VOYAGER 1 · 1977-2026",
                "queries_nasa": [
                    "Voyager spacecraft interstellar space NASA",
                    "Deep Space Network antenna dish NASA",
                ],
                "narracao": (
                    "Neste exato momento, enquanto você assiste a este vídeo, existe uma máquina construída por mãos humanas "
                    "viajando a mais de sessenta mil quilômetros por hora em um vazio onde o Sol não passa de uma estrela um pouco mais brilhante no escuro. "
                    "A Voyager 1 já ultrapassou a marca de vinte e quatro bilhões de quilômetros de distância. "
                    "Quando os engenheiros da NASA enviam um comando de rádio na velocidade da luz, "
                    "o sinal atravessa o espaço por quase vinte e três horas até alcançar a antena da sonda — e leva outras vinte e três horas para a resposta voltar. "
                    "Essa é a história da fronteira mais distante que a nossa espécie já tocou."
                ),
            },
            {
                "titulo": "O Alinhamento Que Só Acontece a Cada 176 Anos",
                "hud_metrica": "GRANDE TOUR · 1977",
                "queries_nasa": [
                    "Jupiter Voyager 1 NASA",
                    "Saturn rings Voyager NASA",
                ],
                "narracao": (
                    "O programa Voyager nasceu de uma coincidência orbital rara. "
                    "No final dos anos setenta, Júpiter, Saturno, Urano e Netuno se alinharam de tal forma que uma única nave "
                    "poderia usar a gravidade de um planeta como estilingue para saltar até o próximo, economizando décadas de viagem. "
                    "Esse alinhamento só acontece uma vez a cada cento e setenta e seis anos. "
                    "Construídas com computadores menos potentes que o controle remoto de um carro moderno, "
                    "as gêmeas Voyager 1 e 2 revelaram vulcões ativos em Io, oceanos ocultos sob o gelo de Europa e tempestades supersônicas em Netuno."
                ),
            },
            {
                "titulo": "A Última Foto da Casa",
                "hud_metrica": "PÁLIDO PONTO AZUL · 1990",
                "queries_nasa": [
                    "Pale Blue Dot Voyager 1",
                    "Earth from space Apollo NASA",
                ],
                "narracao": (
                    "Em quatorze de fevereiro de 1990, já a seis bilhões de quilômetros de casa, a missão principal havia terminado. "
                    "Os engenheiros precisavam desligar as câmeras para economizar energia e memória. "
                    "Mas o astrônomo Carl Sagan insistiu em um último gesto poético: girar a Voyager 1 para trás e fotografar o Sistema Solar pela última vez. "
                    "Na imagem granulada atravessada por um raio de luz solar, a Terra apareceu como um ponto solitário menor que um único pixel. "
                    "Aquele retrato ficou conhecido como o Pálido Ponto Azul e mudou para sempre a forma como enxergamos nossa fragilidade no cosmos."
                ),
            },
            {
                "titulo": "Atravessando o Muro de Plasma",
                "hud_metrica": "HELIOPAUSA · 30.000 °C",
                "queries_nasa": [
                    "heliosphere solar wind interstellar NASA",
                    "Voyager 2 heliopause NASA",
                ],
                "narracao": (
                    "O Sol sopra continuamente um vento de partículas carregadas que cria uma bolha protetora gigantesca ao redor dos planetas, chamada heliosfera. "
                    "Em 2012, a Voyager 1 cruzou a parede dessa bolha — a heliopausa — e entrou oficialmente no espaço interestelar. "
                    "Seis anos depois, a Voyager 2 fez o mesmo e confirmou a existência de uma barreira de plasma com temperaturas entre trinta mil e cinquenta mil graus. "
                    "Mesmo assim, as sondas não derreteram porque a densidade de matéria ali é quase nula. "
                    "Do outro lado da bolha, a radiação cósmica vinda de estrelas mortas disparou, provando o quanto a bolha do Sol protege a vida na Terra."
                ),
            },
            {
                "titulo": "O Milagre da Engenharia à Distância",
                "hud_metrica": "PLUTÔNIO EM QUEDA",
                "queries_nasa": [
                    "Voyager Golden Record NASA",
                    "NASA JPL mission control space",
                ],
                "narracao": (
                    "Manter essas naves vivas quase cinquenta anos depois do lançamento é um feito de paciência extrema. "
                    "Os geradores de plutônio perdem cerca de quatro watts de potência por ano, obrigando a equipe da NASA a desligar instrumentos um por um "
                    "para manter os aquecedores e o transmissor ligados. "
                    "Em 2024, quando um chip de memória corrompido fez a Voyager 1 enviar apenas código ilegível por meses, "
                    "os engenheiros reescreveram o software em blocos minúsculos e resgataram a nave a vinte e quatro bilhões de quilômetros de distância."
                ),
            },
            {
                "titulo": "A Mensagem Que Sobreviverá à Terra",
                "hud_metrica": "SILÊNCIO APÓS 2030",
                "queries_nasa": [
                    "Milky Way galaxy stars NASA",
                    "deep space stars nebula Hubble",
                ],
                "narracao": (
                    "Na próxima década, o último watt de energia vai se apagar e as Voyagers entrarão em silêncio definitivo. "
                    "Mas a viagem delas estará apenas começando. "
                    "Preso à lateral de cada nave existe um disco de cobre banhado a ouro contendo músicas, saudações em cinquenta e cinco idiomas — incluindo o português — "
                    "batimentos cardíacos e um mapa apontando onde fica o nosso Sol. "
                    "Daqui a quarenta mil anos, a Voyager 1 passará perto de outra estrela, e esses discos podem continuar vagando intactos pela Via Láctea "
                    "mesmo bilhões de anos depois que a Terra deixar de existir. "
                    "Inscreva-se no Subsolo Cósmico e conta nos comentários: se você pudesse colocar um único som humano no Disco de Ouro, qual escolheria?"
                ),
            },
        ],
    },
]


def _carregar_historico_temas() -> list[str]:
    if not ARQUIVO_HISTORICO_TEMAS.exists():
        return []
    try:
        dados = json.loads(ARQUIVO_HISTORICO_TEMAS.read_text(encoding="utf-8"))
        if isinstance(dados, list):
            return [str(x) for x in dados][-20:]
    except (OSError, json.JSONDecodeError):
        pass
    return []


def _registrar_tema_usado(tema: str) -> None:
    hist = _carregar_historico_temas()
    hist.append(tema)
    ARQUIVO_HISTORICO_TEMAS.parent.mkdir(parents=True, exist_ok=True)
    ARQUIVO_HISTORICO_TEMAS.write_text(
        json.dumps(hist[-20:], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def _selecionar_do_catalogo(catalogo: list[dict[str, Any]]) -> dict[str, Any]:
    hist = set(_carregar_historico_temas()[-8:])
    candidatos = [item for item in catalogo if str(item.get("tema", "")) not in hist]
    if not candidatos:
        candidatos = list(catalogo)
    escolhido = random.choice(candidatos)
    _registrar_tema_usado(str(escolhido.get("tema", "")))
    return escolhido


def _extrair_json_resposta(texto: str) -> dict[str, Any] | None:
    bruto = texto.strip()
    m = re.search(r"\{[\s\S]*\}", bruto)
    if not m:
        return None
    try:
        obj = json.loads(m.group(0))
        return obj if isinstance(obj, dict) else None
    except json.JSONDecodeError:
        return None


def _prompt_short_v5(tema_sorteado: str) -> str:
    return (
        "Você é roteirista sênior do canal brasileiro 'Subsolo Cósmico' (estilo Ciência Todo Dia + Abismo + Astrum Brasil). "
        f"Crie UM roteiro de YouTube Short (38 a 48 segundos, ~110 palavras no total) sobre o tema: {tema_sorteado}.\n"
        "REGRAS OBRIGATÓRIAS:\n"
        "1. Título chamativo em PT-BR (máx 68 chars) com 1 emoji + #shorts. PROIBIDO começar com 'O que acontece com seu corpo' ou códigos técnicos (ex: HD 189733b).\n"
        "2. Exatamente 5 capítulos/cenas curtas (~20-25 palavras cada) para corte visual rápido a cada 8 segundos.\n"
        "3. Cena 1 DEVE ser um gancho brutal nos primeiros 2 segundos (quebra de expectativa ou recorde real).\n"
        "4. Cena 5 DEVE terminar com uma pergunta direta para gerar comentários.\n"
        "5. Cada cena tem 'query_nasa' em INGLÊS simples para buscar foto real na NASA Images API.\n"
        "Retorne APENAS JSON válido no formato:\n"
        "{\n"
        '  "tema": "slug_unico",\n'
        '  "titulo": "...",\n'
        '  "thumbnail_texto": "MAX 4 PALAVRAS",\n'
        '  "selo_thumb": "MAX 2 PALAVRAS",\n'
        '  "badge_escala": "DADO CHOCANTE",\n'
        '  "hook_topo": "MAX 4 PALAVRAS TOPO",\n'
        '  "capitulos": [\n'
        '    {"titulo": "...", "query_nasa": "english nasa query", "hud_metrica": "DADO CURTO", "narracao": "..."}\n'
        "  ]\n"
        "}"
    )


def _prompt_longo_v5(tema_sorteado: str) -> str:
    return (
        "Você é roteirista de documentários do canal brasileiro 'Subsolo Cósmico' (estilo Astrum Brasil + Desvende & Descubra). "
        f"Crie UM roteiro de vídeo longo cinematográfico (6 a 7 minutos, ~950 palavras no total) sobre: {tema_sorteado}.\n"
        "REGRAS OBRIGATÓRIAS:\n"
        "1. Título magnético em PT-BR (máx 75 chars) com curiosidade real e escala (sem clickbait falso).\n"
        "2. Exatamente 6 capítulos profundos (~140-170 palavras cada).\n"
        "3. Cada capítulo tem 'queries_nasa' com EXATAMENTE 2 buscas distintas em INGLÊS para a NASA Images API.\n"
        "4. Inclua 'card_estatistica' com numero, rotulo e comparacao real para o card de impacto no meio do vídeo.\n"
        "Retorne APENAS JSON válido no formato:\n"
        "{\n"
        '  "tema": "slug_unico",\n'
        '  "titulo": "...",\n'
        '  "thumbnail_texto": "MAX 4 PALAVRAS",\n'
        '  "selo_thumb": "EX: ESCALA REAL",\n'
        '  "badge_escala": "EX: 100 BILHÕES DE SÓIS",\n'
        '  "card_estatistica": {"numero": "...", "rotulo": "...", "comparacao": "..."},\n'
        '  "capitulos": [\n'
        '    {"titulo": "...", "hud_metrica": "...", "queries_nasa": ["query 1", "query 2"], "narracao": "..."}\n'
        "  ]\n"
        "}"
    )


TEMAS_DINAMICOS_IA_SHORT = [
    "O maior vazio do universo (Vazio de Boötes) onde quase não existem galáxias",
    "O planeta de diamante 55 Cancri e que vale trilhões de vezes a economia da Terra",
    "Por que a Lua está se afastando 3,8 cm da Terra todos os anos e o que muda",
    "O ponto mais frio conhecido do universo: a Nebulosa do Bumerangue a -272 °C",
    "O objeto interestelar que cruzou o Sistema Solar e intrigou astrônomos",
    "Por que o Sol na verdade é branco e não amarelo visto do espaço",
    "O exoplaneta WASP-76b onde chove ferro derretido toda noite",
    "Como uma colher de chá de estrela de nêutrons pesa mais que o Monte Everest",
]

TEMAS_DINAMICOS_IA_LONGO = [
    "O Grande Atrator e o fluxo misterioso que está puxando a Via Láctea inteira",
    "Os exoplanetas mais bizarros e mortais já confirmados pela NASA e James Webb",
    "O que realmente acontece nos últimos segundos de vida de uma estrela gigante",
    "Os 5 maiores mitos sobre o espaço que quase todo mundo ainda acredita",
    "Marte já teve oceanos: o mistério de como o planeta vermelho perdeu sua atmosfera",
    "A jornada impossível até a estrela mais próxima do Sol: Proxima Centauri",
]


def _chamar_gemini(prompt: str) -> dict[str, Any] | None:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    for modelo in ("gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent?key={api_key}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.85, "responseMimeType": "application/json"},
        }
        try:
            resp = requests.post(url, json=payload, timeout=35)
            if resp.status_code != 200:
                continue
            data = resp.json()
            cands = data.get("candidates")
            if isinstance(cands, list) and cands:
                parts = cands[0].get("content", {}).get("parts", [])
                if isinstance(parts, list) and parts:
                    parsed = _extrair_json_resposta(str(parts[0].get("text", "")))
                    if parsed and isinstance(parsed.get("capitulos"), list) and len(parsed["capitulos"]) >= 4:
                        return parsed
        except Exception:
            continue
    return None


def _chamar_groq(prompt: str) -> dict[str, Any] | None:
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        return None
    try:
        resp = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.8,
            },
            timeout=35,
        )
        if resp.status_code == 200:
            content = resp.json()["choices"][0]["message"]["content"]
            parsed = _extrair_json_resposta(str(content))
            if parsed and isinstance(parsed.get("capitulos"), list) and len(parsed["capitulos"]) >= 4:
                return parsed
    except Exception:
        pass
    return None


def obter_roteiro(
    modo: str,
    cfg: dict[str, Any] | None = None,
    permitir_api: bool = True,
) -> dict[str, Any]:
    """
    Retorna roteiro v5 completo (longo ou short).
    Alterna inteligentemente entre o catálogo curado de altíssima retenção (70%)
    e geração dinâmica via Gemini/Groq (30% ou quando o catálogo estiver em quarentena).
    """
    _ = cfg
    eh_longo = modo == "longo"
    catalogo = CATALOGO_LONGOS_V5 if eh_longo else CATALOGO_SHORTS_V5

    hist = set(_carregar_historico_temas()[-8:])
    livres_catalogo = [item for item in catalogo if str(item.get("tema", "")) not in hist]

    usar_ia = permitir_api and (not livres_catalogo or random.random() < 0.35)
    if usar_ia:
        lista_temas = TEMAS_DINAMICOS_IA_LONGO if eh_longo else TEMAS_DINAMICOS_IA_SHORT
        tema_escolhido = random.choice(lista_temas)
        prompt = _prompt_longo_v5(tema_escolhido) if eh_longo else _prompt_short_v5(tema_escolhido)
        roteiro_ia = _chamar_gemini(prompt) or _chamar_groq(prompt)
        if roteiro_ia:
            _registrar_tema_usado(str(roteiro_ia.get("tema", tema_escolhido[:32])))
            return roteiro_ia

    return _selecionar_do_catalogo(catalogo)


def montar_capitulos_descricao(
    capitulos: list[dict[str, Any]],
    duracao_media_seg: float = 60.0,
    duracoes_reais: list[float] | None = None,
) -> str:
    """Formata timestamps de capítulos clicáveis para a descrição do YouTube."""
    linhas = ["CAPÍTULOS:"]
    tempo_acum = 0.0
    for idx, cap in enumerate(capitulos):
        minutos = int(tempo_acum // 60)
        segundos = int(tempo_acum % 60)
        titulo_cap = str(cap.get("titulo", f"Capítulo {idx + 1}")).strip()
        linhas.append(f"{minutos:02d}:{segundos:02d} - {titulo_cap}")
        if duracoes_reais and idx < len(duracoes_reais):
            tempo_acum += max(float(duracoes_reais[idx]), 5.0)
        else:
            tempo_acum += max(float(duracao_media_seg), 5.0)
    return "\n".join(linhas)
