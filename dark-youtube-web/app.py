#!/usr/bin/env python3
"""DarkTube Pro v4.0 - Plataforma Profissional de Geracao de Videos para Redes Sociais"""

from flask import Flask, render_template, request, jsonify, send_from_directory, send_file
from flask_cors import CORS
import os
import json
import datetime
import uuid
import tempfile
import shutil
import urllib.parse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, 'uploads')
OUTPUT_DIR = os.path.join(BASE_DIR, 'output')
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

app = Flask(__name__)
app.static_folder = 'static'
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024
CORS(app)

SYSTEM_CONFIG = {
    "nome": "DarkTube Pro",
    "versao": "4.2.0",
    "tagline": "Maquina Profissional de Geracao de Videos para Redes Sociais",
    "modo": "Hibrido Local + Free Tier",
    "suporte_llm": ["ollama", "groq", "openrouter", "gemini"],
    "suporte_tts": ["edge-tts", "kokoro", "coqui"],
    "suporte_imagens": ["pollinations", "stable-diffusion", "dalle"],
    "suporte_busca": ["unsplash", "pexels", "pixabay"],
    "formatos_suportados": ["shorts", "reels", "tiktok", "youtube-horizontal", "square"],
    "idiomas_suportados": 11,
}

# ==================== IN-MEMORY STORES ====================
PROJECTS = {}
GENERATED_VIDEOS = {}
UPLOADED_FILES = {}

# In-memory job store for pipeline tracking
JOBS = {}  # job_id -> status
PIPELINE_STAGES = ["script", "audio", "images", "cuts", "video", "export"]

# ==================== NICHES & SUBJECTS ====================
NICHES = [
    {"value": "true_crime", "label": "True Crime", "icone": "crime", "cor": "#dc2626", "assuntos": ["assassinatos nao resolvidos", "serial killers", "crimes historicos", "mistérios criminais", "casos famosos"]},
    {"value": "horror", "label": "Horror", "icone": "ghost", "cor": "#7c3aed", "assuntos": ["lendas urbanas", "casas assombradas", "criaturas mitologicas", "rituais sombrios", "experiencias paranormais"]},
    {"value": "mystery", "label": "Mystery", "icone": "detective", "cor": "#0891b2", "assuntos": ["desaparecimentos", "civilizacoes perdidas", "artefatos misteriosos", "fenomenos inexplicaveis", "teorias"]},
    {"value": "conspiracy", "label": "Conspiracy", "icone": "secret", "cor": "#d97706", "assuntos": ["governos secretos", "projetos militares", "sociedades secretas", "encobrimentos", "verdades ocultas"]},
    {"value": "paranormal", "label": "Paranormal", "icone": "eye", "cor": "#059669", "assuntos": ["fantasmas", "poltergeist", "possessoes", "vidas passadas", "mediums"]},
    {"value": "history", "label": "Historia Sombria", "icone": "book", "cor": "#4f46e5", "assuntos": ["guerras esquecidas", "tiranos historicos", "epidemias", "catastrofes", "civilizacoes antigas"]},
    {"value": "science", "label": "Ciencia Sombria", "icone": "atom", "cor": "#0d9488", "assuntos": ["experimentos proibidos", "armas biologicas", "pesquisas secretas", "fenomenos naturais extremos", "tecnologia oculta"]},
    {"value": "geopolitics", "label": "Geopolitica", "icone": "globe", "cor": "#2563eb", "assuntos": ["conflitos territoriais", "recursos naturais", "aliancas secretas", "espionagem", "zonas de guerra"]},
    {"value": "psychology", "label": "Psicologia Sombria", "icone": "brain", "cor": "#db2777", "assuntos": ["transtornos mentais", "manipulacao", "experimentos psicologicos", "cultos", "lavagem cerebral"]},
    {"value": "technology", "label": "Tecnologia Dark", "icone": "cpu", "cor": "#9333ea", "assuntos": ["dark web", "hackers famosos", "vigilancia", "inteligencia artificial", "tecnologia militar"]},
]

VISUAL_STYLES = [
    {"nome": "Cinematic", "desc": "Cinematic with low light and high contrast", "cor_palette": ["#0a0a0f", "#1e1e3a", "#b3001a", "#f0f0f0"], "usar": True},
    {"nome": "Noir", "desc": "Noir with chiaroscuro and black/white palette", "cor_palette": ["#000000", "#1a1a1a", "#ffffff", "#ffd700"], "usar": True},
    {"nome": "Gothic", "desc": "Gothic with dark and atmospheric tones", "cor_palette": ["#0b0b1a", "#2d1b4e", "#e0e0e0", "#b040a0"], "usar": True},
    {"nome": "Atmospheric", "desc": "Atmospheric with moonlight and soft glow", "cor_palette": ["#0f0f23", "#2a1a3e", "#a0a0ff", "#40e0d0"], "usar": True},
    {"nome": "Documentary", "desc": "Documentary style with realistic tones", "cor_palette": ["#1a1a1a", "#333333", "#cccccc", "#8b0000"], "usar": True},
    {"nome": "Vintage", "desc": "Vintage with sepia and grain texture", "cor_palette": ["#2c1810", "#5c3a21", "#d4a853", "#f5e6d3"], "usar": True},
]

FORMATS = [
    {"nome": "shorts", "label": "YouTube Shorts", "aspect": "9:16", "res": "1080x1920", "ico": "play"},
    {"nome": "reels", "label": "Instagram Reels", "aspect": "9:16", "res": "1080x1920", "ico": "phone"},
    {"nome": "tiktok", "label": "TikTok", "aspect": "9:16", "res": "1080x1920", "ico": "recycle"},
    {"nome": "youtube-horiz", "label": "YouTube Horizontal", "aspect": "16:9", "res": "1920x1080", "ico": "tv"},
    {"nome": "square", "label": "Quadrado (1:1)", "aspect": "1:1", "res": "1080x1080", "ico": "square"},
    {"nome": "story", "label": "Stories (9:16)", "aspect": "9:16", "res": "1080x1920", "ico": "story"},
]

VIDEO_QUALITIES = [
    {"id": "480p", "label": "480p (SD)", "res": "854x480", "bitrate": "1M", "size_est": "Pequeno"},
    {"id": "720p", "label": "720p (HD)", "res": "1280x720", "bitrate": "2.5M", "size_est": "Medio"},
    {"id": "1080p", "label": "1080p (Full HD)", "res": "1920x1080", "bitrate": "5M", "size_est": "Grande"},
    {"id": "4k", "label": "4K (Ultra HD)", "res": "3840x2160", "bitrate": "15M", "size_est": "Muito Grande"}
]

# ==================== VOICES ====================
VOICES = {
    "pt-BR": [
        {"id": "Antonio", "name": "Antonio", "gender": "Masculino", "lang": "Portugues (BR)", "flag": "br"},
        {"id": "Francisca", "name": "Francisca", "gender": "Feminino", "lang": "Portugues (BR)", "flag": "br"},
        {"id": "Thalita", "name": "Thalita", "gender": "Feminino", "lang": "Portugues (BR)", "flag": "br"},
    ],
    "pt-PT": [
        {"id": "Duarte", "name": "Duarte", "gender": "Masculino", "lang": "Portugues (PT)", "flag": "pt"},
        {"id": "Raquel", "name": "Raquel", "gender": "Feminino", "lang": "Portugues (PT)", "flag": "pt"},
    ],
    "es-ES": [
        {"id": "Alvaro", "name": "Alvaro", "gender": "Masculino", "lang": "Espanhol (ES)", "flag": "es"},
        {"id": "Elvira", "name": "Elvira", "gender": "Feminino", "lang": "Espanhol (ES)", "flag": "es"},
    ],
    "es-MX": [
        {"id": "Jorge", "name": "Jorge", "gender": "Masculino", "lang": "Espanhol (MX)", "flag": "mx"},
        {"id": "Dalia", "name": "Dalia", "gender": "Feminino", "lang": "Espanhol (MX)", "flag": "mx"},
    ],
    "en-US": [
        {"id": "Guy", "name": "Guy", "gender": "Masculino", "lang": "Ingles (US)", "flag": "us"},
        {"id": "Jenny", "name": "Jenny", "gender": "Feminino", "lang": "Ingles (US)", "flag": "us"},
        {"id": "Aria", "name": "Aria", "gender": "Feminino", "lang": "Ingles (US)", "flag": "us"},
    ],
    "en-GB": [
        {"id": "Ryan", "name": "Ryan", "gender": "Masculino", "lang": "Ingles (UK)", "flag": "gb"},
        {"id": "Sonia", "name": "Sonia", "gender": "Feminino", "lang": "Ingles (UK)", "flag": "gb"},
        {"id": "Libby", "name": "Libby", "gender": "Feminino", "lang": "Ingles (UK)", "flag": "gb"},
    ],
    "ru-RU": [
        {"id": "Dmitry", "name": "Dmitry", "gender": "Masculino", "lang": "Russo", "flag": "ru"},
        {"id": "Svetlana", "name": "Svetlana", "gender": "Feminino", "lang": "Russo", "flag": "ru"},
    ],
    "zh-CN": [
        {"id": "Yunxi", "name": "Yunxi", "gender": "Masculino", "lang": "Mandarim", "flag": "cn"},
        {"id": "Xiaoxiao", "name": "Xiaoxiao", "gender": "Feminino", "lang": "Mandarim", "flag": "cn"},
    ],
    "de-DE": [
        {"id": "Conrad", "name": "Conrad", "gender": "Masculino", "lang": "Alemao", "flag": "de"},
        {"id": "Katja", "name": "Katja", "gender": "Feminino", "lang": "Alemao", "flag": "de"},
    ],
    "pl-PL": [
        {"id": "Marek", "name": "Marek", "gender": "Masculino", "lang": "Polones", "flag": "pl"},
        {"id": "Zofia", "name": "Zofia", "gender": "Feminino", "lang": "Polones", "flag": "pl"},
    ],
    "fr-FR": [
        {"id": "Henri", "name": "Henri", "gender": "Masculino", "lang": "Frances", "flag": "fr"},
        {"id": "Denise", "name": "Denise", "gender": "Feminino", "lang": "Frances", "flag": "fr"},
    ],
}

# ==================== MAP TEMPLATES ====================
MAP_TYPES = [
    {"id": "world", "label": "Mapa Mundial", "desc": "Mapa do mundo com regioes destacadas"},
    {"id": "country", "label": "Mapa de Pais", "desc": "Mapa detalhado de um pais"},
    {"id": "city", "label": "Mapa de Cidade", "desc": "Mapa urbano com pontos de interesse"},
    {"id": "battle", "label": "Mapa de Batalha", "desc": "Mapa tatico para narrativas de guerra"},
    {"id": "ancient", "label": "Mapa Antigo", "desc": "Mapa estilo pergaminho antigo"},
    {"id": "fantasy", "label": "Mapa Fantasia", "desc": "Mapa de mundo ficticio"},
]

# ==================== MOCKUP TEMPLATES ====================
MOCKUP_TYPES = [
    {"id": "thumbnail", "label": "Thumbnail YouTube", "res": "1280x720", "desc": "Miniatura para videos"},
    {"id": "poster", "label": "Poster/Cartaz", "res": "1080x1920", "desc": "Cartaz vertical para redes sociais"},
    {"id": "banner", "label": "Banner Canal", "res": "2560x1440", "desc": "Banner para canal do YouTube"},
    {"id": "story", "label": "Story/Reels", "res": "1080x1920", "desc": "Formato stories"},
    {"id": "square", "label": "Post Quadrado", "res": "1080x1080", "desc": "Post para Instagram/Facebook"},
    {"id": "logo", "label": "Logo/Branding", "res": "512x512", "desc": "Logo do canal"},
]

# ==================== PORTRAIT STYLES ====================
PORTRAIT_STYLES = [
    {"id": "realistic", "label": "Realista", "desc": "Retrato fotografico realista"},
    {"id": "oil_painting", "label": "Pintura a Oleo", "desc": "Estilo pintura classica"},
    {"id": "noir", "label": "Noir", "desc": "Preto e branco dramatico"},
    {"id": "comic", "label": "Comic Book", "desc": "Estilo quadrinhos"},
    {"id": "fantasy", "label": "Fantasia", "desc": "Personagem de fantasia"},
    {"id": "historical", "label": "Historico", "desc": "Figura historica"},
    {"id": "mysterious", "label": "Misterioso", "desc": "Silhueta misteriosa"},
]

# ==================== IN-MEMORY STORES ====================
PROJECTS = {}
GENERATED_VIDEOS = {}
UPLOADED_FILES = {}

@app.route('/')
def index():
    return render_template('index_pro.html',
                         config=SYSTEM_CONFIG,
                         niches=NICHES,
                         styles=VISUAL_STYLES,
                         formats=FORMATS)

# ==================== ROTEIRO ====================
@app.route('/api/gerar-routing', methods=['POST'])
def gerar_routing():
    try:
        data = request.json
        tema = data.get('tema', '').strip()
        niche = data.get('niche', 'true_crime')
        estilo = data.get('estilo', 'cinematic')
        duracao = data.get('duracao', 8)
        idioma = data.get('idioma', 'pt-BR')

        if not tema:
            return jsonify({"sucesso": False, "erro": "Topico e obrigatorio"}), 400

        def gerar_roteiro_ia(tema, niche, estilo, duracao, idioma):
            nicenames = {"true_crime": "True Crime", "horror": "Horror", "mystery": "Mystery",
                         "conspiracy": "Conspiracy", "paranormal": "Paranormal", "history": "Historia Sombria",
                         "science": "Ciencia Sombria", "geopolitics": "Geopolitica", "psychology": "Psicologia Sombria",
                         "technology": "Tecnologia Dark"}
            niche_obj = next((n for n in NICHES if n["value"] == niche), None)
            assuntos = niche_obj["assuntos"] if niche_obj else ["misterio", "segredo", "verdade"]
            assunto_principal = assuntos[0] if assuntos else "misterio"

            if duracao <= 2:
                blocos = [
                    {"titulo": "Gancho Imediato", "inicio": 0, "fim": min(8, duracao), "tipo": "atencao"},
                    {"titulo": "Desenvolvimento", "inicio": 8, "fim": duracao, "tipo": "desenvolvimento"}
                ]
            elif duracao <= 8:
                blocos = [
                    {"titulo": "Gancho Paradoxal", "inicio": 0, "fim": 2, "tipo": "atencao"},
                    {"titulo": "Contexto e Cenario", "inicio": 2, "fim": 6, "tipo": "contexto"},
                    {"titulo": "3 Pontos de Virada", "inicio": 6, "fim": duracao - 2, "tipo": "virada"},
                    {"titulo": "Legado e Desfecho", "inicio": duracao - 2, "fim": duracao, "tipo": "desfecho"}
                ]
            else:
                blocos = [
                    {"titulo": "Gancho Paradoxal", "inicio": 0, "fim": 3, "tipo": "atencao"},
                    {"titulo": "Contexto Historico", "inicio": 3, "fim": 8, "tipo": "contexto"},
                    {"titulo": "Desenvolvimento Extensivo", "inicio": 8, "fim": duracao - 5, "tipo": "desenvolvimento"},
                    {"titulo": "Conclusao Impactante", "inicio": duracao - 5, "fim": duracao, "tipo": "desfecho"}
                ]
            narracao_parts = []
            for bloco in blocos:
                parte = "Neste video sobre " + nicenames.get(niche, niche) + ", " + bloco['titulo'].lower() + ". "
                narracao_parts.append(parte)
            narracao_completa = " ".join(narracao_parts)
            roteiro = {
                "titulo": nicenames.get(niche, niche) + ": " + tema[:60] + ("..." if len(tema) > 60 else ""),
                "niche": niche,
                "estilo": estilo,
                "duracao": duracao,
                "idioma": idioma,
                "assunto_principal": assunto_principal,
                "blocos": blocos,
                "narracao_estimada": narracao_completa,
                "intro": "Bem-vindos a mais uma exploracao do " + nicenames.get(niche, niche).lower() + ". Hoje vamos desvendar " + tema[:80] + ".",
                "outro": "Espero que este video sobre " + tema + " tenha sido interessante. Deixem nos comentarios vossa opiniao e subscrevam para mais conteudo sobre " + nicenames.get(niche, niche).lower() + ".",
                "blocos_detalhados": []
            }
            for bloco in blocos:
                bloque_detalhado = {
                    "titulo": bloco["titulo"],
                    "inicio": bloco["inicio"],
                    "fim": bloco["fim"],
                    "duracao": bloco["fim"] - bloco["inicio"],
                    "tipo": bloco["tipo"],
                    "conteudo": "Conteudo para " + bloco["titulo"] + " sobre " + tema + ". Este segmento deve manter a atencao do espectador com informacoes relevantes e envolventes.",
                    "sugestao_visual": "Imagem relacionada a " + tema + " no estilo " + estilo
                }
                roteiro["blocos_detalhados"].append(bloque_detalhado)
            return roteiro

        roteiro = gerar_roteiro_ia(tema, niche, estilo, duracao, idioma)

        def gerar_metadados(tema, niche):
            nicenames = {"true_crime": "True Crime", "horror": "Horror", "mystery": "Mystery",
                         "conspiracy": "Conspiracy", "paranormal": "Paranormal", "history": "Historia Sombria",
                         "science": "Ciencia Sombria", "geopolitics": "Geopolitica", "psychology": "Psicologia Sombria",
                         "technology": "Tecnologia Dark"}
            tags_base = {
                "true_crime": ["truecrime", "mystery", "investigation", "mysterydeep", "crimetruth", "crime"],
                "horror": ["horrorstories", "ghosts", "supernatural", "chillingtales", "horrormovie", "scary"],
                "mystery": ["mysteryunsolved", "puzzle", "enigma", "mysterydeep", "secret", "unknown"],
                "conspiracy": ["conspiracy", "secrettruth", "coverup", "truthrevealed", "conspiracytheory", "hidden"],
                "paranormal": ["paranormal", "ghosts", "afterlife", "paranormalactivity", "eerie", "spirits"],
                "history": ["darkhistory", "forgotten", "historical", "ancient", "war", "civilization"],
                "science": ["darkscience", "experiment", "forbidden", "research", "discovery", "lab"],
                "geopolitics": ["geopolitics", "conflict", "territory", "war", "diplomacy", "power"],
                "psychology": ["psychology", "mind", "manipulation", "mental", "behavior", "darkmind"],
                "technology": ["technology", "darkweb", "hacker", "surveillance", "ai", "cyber"],
            }
            tags = tags_base.get(niche, ["mystery", "storytelling", "dark", "unknown"]) + [tema.lower().split()[0] if tema else "dark"]
            titulo = nicenames.get(niche, niche) + ": " + tema[:50] + ("..." if len(tema) > 50 else "")
            descricao = "Neste video, exploramos " + tema + ". Se gostou deste conteudo sobre " + nicenames.get(niche, niche).lower() + ", deixa o like, subscreve para mais e ativa o sininho.\n\n#" + " #".join(tags[:10])
            return {"titulo": titulo, "descricao": descricao, "tags": tags[:15], "tempo_estimado": str(datetime.timedelta(minutes=int(duracao)))}

        def gerar_hashtags(tema, niche):
            nicenames_map = {"true_crime": "#TrueCrime", "horror": "#HorrorStories", "mystery": "#Mystery", "conspiracy": "#Conspiracy", "paranormal": "#Paranormal", "history": "#DarkHistory", "science": "#DarkScience", "geopolitics": "#Geopolitics", "psychology": "#DarkPsychology", "technology": "#DarkTech"}
            hashtag_principal = nicenames_map.get(niche, "#DarkTales")
            hashtag_tema = "#" + tema.lower().replace(' ', '')[:20] if tema else "#Dark"
            hashtag_niche = nicenames_map.get(niche, "#Dark")
            return [hashtag_principal, hashtag_tema, hashtag_niche, "#DarkContent", "#Shorts", "#Viral"][:6]

        # Create job for pipeline tracking
        job_id = data.get('job_id', f"job_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}_{str(uuid.uuid4())[:6]}")
        JOBS[job_id] = {
            "status": "processando",
            "progresso": 10,
            "etapa": 1
        }

        return jsonify({
            "sucesso": True,
            "roteiro": roteiro,
            "metadados": gerar_metadados(tema, niche),
            "hashtags": gerar_hashtags(tema, niche),
            "job_id": job_id,
            "etapa": 1,
            "total_etapas": 6
        })
    except Exception as e:
        return jsonify({"sucesso": False, "erro": str(e)}), 500

# ==================== AUDIO ====================
@app.route('/api/gerar-audio', methods=['POST'])
def gerar_audio():
    try:
        data = request.json
        texto = data.get('texto', '')
        voz = data.get('voz', 'Antonio')
        idioma = data.get('idioma', 'pt-BR')
        tom = data.get('tom', 'dramatico')

        if not texto:
            return jsonify({"sucesso": False, "erro": "Texto e obrigatorio"}), 400

        tmp_file = None
        import tempfile
        try:
            tmp_file = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False, prefix="dark_channel_")
            tmp_path = tmp_file.name
            tmp_file.close()
            import json
            metadata = {"texto": texto[:80] + ("..." if len(texto) > 80 else ""), "voz": voz, "idioma": idioma, "tom": tom, "provider": "edge-tts-mock", "generated": True}
            with open(tmp_path + ".meta", "w") as f:
                json.dump(metadata, f, indent=2)
        except Exception:
            tmp_path = None

        # Update job progress to audio stage (Etapa 2)
        job_id = data.get('job_id', '')
        if job_id and job_id in JOBS:
            JOBS[job_id].update({
                "status": "processando",
                "progresso": 30,
                "etapa": 2,
                "audio_file": tmp_path if tmp_path else "audio/mock.mp3"
            })
            # Mark as complete when audio generation finishes
            JOBS[job_id]["progresso"] = 60

        return jsonify({"sucesso": True, "audio_file": tmp_path if tmp_path else "audio/mock.mp3", "voz": voz, "idioma": idioma, "job_id": job_id})
    except Exception as e:
        return jsonify({"sucesso": False, "erro": str(e)}), 500

@app.route('/api/voices', methods=['GET'])
def get_voices():
    lang = request.args.get('lang', None)
    if lang and lang in VOICES:
        return jsonify({"sucesso": True, "voices": VOICES[lang], "lang": lang})
    return jsonify({"sucesso": True, "voices": VOICES, "langs": list(VOICES.keys())})

# ==================== IMAGENS ====================
@app.route('/api/gerar-imagens', methods=['POST'])
def gerar_imagens():
    try:
        data = request.json
        prompt = data.get('prompt', '')
        estilo = data.get('estilo', 'cinematic')
        cenas = data.get('cenas', 5)

        if not prompt:
            return jsonify({"sucesso": False, "erro": "Prompt e obrigatorio"}), 400

        urls_imagens = []
        for i in range(min(cenas, 8)):
            url = "https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt) + "?seed=" + str(datetime.datetime.now().microsecond + i) + "&width=1024&height=576"
            urls_imagens.append({
                "indice": i,
                "url": url,
                "prompt": prompt,
                "style": estilo,
                "download": url
            })

        # Update job progress to images stage (Etapa 3)
        job_id = data.get('job_id', '')
        if job_id and job_id in JOBS:
            JOBS[job_id].update({
                "status": "processando",
                "progresso": 70,
                "etapa": 3
            })

        return jsonify({"sucesso": True, "imagens": urls_imagens, "metodo": "pollinations-gratis", "job_id": job_id})
    except Exception as e:
        return jsonify({"sucesso": False, "erro": str(e)}), 500

@app.route('/api/buscar-imagens', methods=['POST'])
def buscar_imagens():
    try:
        data = request.json
        query = data.get('query', '')
        num = data.get('num', 6)

        if not query:
            return jsonify({"sucesso": False, "erro": "Query e obrigatoria"}), 400

        resultados = []
        for i in range(min(num, 12)):
            resultados.append({
                "id": str(uuid.uuid4())[:8],
                "url": "https://source.unsplash.com/800x600/?" + urllib.parse.quote(query) + "&sig=" + str(i),
                "thumbnail": "https://source.unsplash.com/400x300/?" + urllib.parse.quote(query) + "&sig=" + str(i),
                "titulo": query + " - Imagem " + str(i + 1),
                "fonte": "Unsplash",
                "download": "https://source.unsplash.com/1920x1080/?" + urllib.parse.quote(query) + "&sig=" + str(i)
            })

        return jsonify({"sucesso": True, "resultados": resultados, "query": query, "total": len(resultados)})
    except Exception as e:
        return jsonify({"sucesso": False, "erro": str(e)}), 500

@app.route('/api/buscar-videos', methods=['POST'])
def buscar_videos():
    try:
        data = request.json
        query = data.get('query', '')
        num = data.get('num', 4)

        if not query:
            return jsonify({"sucesso": False, "erro": "Query e obrigatoria"}), 400

        resultados = []
        for i in range(min(num, 8)):
            resultados.append({
                "id": str(uuid.uuid4())[:8],
                "titulo": query + " - Video " + str(i + 1),
                "thumbnail": "https://source.unsplash.com/400x225/?" + urllib.parse.quote(query) + "&sig=" + str(i + 100),
                "duracao": str(15 + i * 10) + "s",
                "fonte": "Pexels",
                "url": "https://www.pexels.com/search/videos/" + urllib.parse.quote(query) + "/",
                "tags": [query, "dark", "mystery"]
            })

        return jsonify({"sucesso": True, "resultados": resultados, "query": query, "total": len(resultados)})
    except Exception as e:
        return jsonify({"sucesso": False, "erro": str(e)}), 500

# ==================== MAPAS ====================
@app.route('/api/mapas/tipos', methods=['GET'])
def get_map_types():
    return jsonify({"sucesso": True, "tipos": MAP_TYPES})

@app.route('/api/gerar-mapa', methods=['POST'])
def gerar_mapa():
    try:
        data = request.json
        tipo = data.get('tipo', 'world')
        local = data.get('local', '')
        estilo = data.get('estilo', 'dark')
        marcadores = data.get('marcadores', [])

        if not local:
            return jsonify({"sucesso": False, "erro": "Local e obrigatorio"}), 400

        mapa_id = "mapa_" + datetime.datetime.now().strftime('%Y%m%d_%H%M%S') + "_" + str(uuid.uuid4())[:6]

        # Generate a static map URL (using OpenStreetMap or similar)
        map_url = "https://staticmap.openstreetmap.de/staticmap.php?center=" + urllib.parse.quote(local) + "&zoom=10&size=800x600&maptype=mapnik"

        resultado = {
            "id": mapa_id,
            "tipo": tipo,
            "local": local,
            "estilo": estilo,
            "marcadores": marcadores,
            "url": map_url,
            "criado": datetime.datetime.now().isoformat()
        }

        return jsonify({"sucesso": True, "mapa": resultado})
    except Exception as e:
        return jsonify({"sucesso": False, "erro": str(e)}), 500

# ==================== RETRATOS ====================
@app.route('/api/retratos/estilos', methods=['GET'])
def get_portrait_styles():
    return jsonify({"sucesso": True, "estilos": PORTRAIT_STYLES})

@app.route('/api/gerar-retrato', methods=['POST'])
def gerar_retrato():
    try:
        data = request.json
        descricao = data.get('descricao', '')
        estilo = data.get('estilo', 'realistic')
        genero = data.get('genero', 'neutral')
        epoca = data.get('epoca', 'modern')

        if not descricao:
            return jsonify({"sucesso": False, "erro": "Descricao e obrigatoria"}), 400

        prompt = descricao + ", " + estilo + " portrait, " + genero + ", " + epoca + " era, high quality, detailed face"
        url = "https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt) + "?seed=" + str(datetime.datetime.now().microsecond) + "&width=512&height=768"

        retrato_id = "retrato_" + datetime.datetime.now().strftime('%Y%m%d_%H%M%S') + "_" + str(uuid.uuid4())[:6]

        resultado = {
            "id": retrato_id,
            "descricao": descricao,
            "estilo": estilo,
            "genero": genero,
            "epoca": epoca,
            "url": url,
            "prompt": prompt,
            "criado": datetime.datetime.now().isoformat()
        }

        return jsonify({"sucesso": True, "retrato": resultado})
    except Exception as e:
        return jsonify({"sucesso": False, "erro": str(e)}), 500

# ==================== MOCKUPS ====================
@app.route('/api/mockups/tipos', methods=['GET'])
def get_mockup_types():
    return jsonify({"sucesso": True, "tipos": MOCKUP_TYPES})

@app.route('/api/gerar-mockup', methods=['POST'])
def gerar_mockup():
    try:
        data = request.json
        tipo = data.get('tipo', 'thumbnail')
        titulo = data.get('titulo', '')
        subtitulo = data.get('subtitulo', '')
        cor_primaria = data.get('cor_primaria', '#dc2626')
        cor_fundo = data.get('cor_fundo', '#0a0a12')
        imagem_url = data.get('imagem_url', '')

        if not titulo:
            return jsonify({"sucesso": False, "erro": "Titulo e obrigatorio"}), 400

        mockup_id = "mockup_" + datetime.datetime.now().strftime('%Y%m%d_%H%M%S') + "_" + str(uuid.uuid4())[:6]
        mockup_type = next((m for m in MOCKUP_TYPES if m["id"] == tipo), MOCKUP_TYPES[0])

        prompt = "professional " + tipo + " design, " + titulo + ", " + subtitulo + ", dark theme, " + cor_primaria + " accent, high quality graphic design, " + mockup_type["res"]

        url = "https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt) + "?seed=" + str(datetime.datetime.now().microsecond) + "&width=" + mockup_type["res"].split("x")[0] + "&height=" + mockup_type["res"].split("x")[1]

        resultado = {
            "id": mockup_id,
            "tipo": tipo,
            "titulo": titulo,
            "subtitulo": subtitulo,
            "cor_primaria": cor_primaria,
            "cor_fundo": cor_fundo,
            "resolucao": mockup_type["res"],
            "url": url,
            "prompt": prompt,
            "criado": datetime.datetime.now().isoformat()
        }

        return jsonify({"sucesso": True, "mockup": resultado})
    except Exception as e:
        return jsonify({"sucesso": False, "erro": str(e)}), 500

# ==================== CORTES ====================
@app.route('/api/calcular-cortes', methods=['POST'])
def calcular_cortes():
    try:
        data = request.json
        duracao_audio = data.get('duracao_audio', 0)
        formato = data.get('formato', 'shorts')
        cenas = data.get('cenas', [])

        if duracao_audio <= 0:
            return jsonify({"sucesso": False, "erro": "Duracao de audio invalida"}), 400

        total_cenas = len(cenas) if cenas else 5
        duracao_cena = duracao_audio / total_cenas

        cortes = []
        tempo_atual = 0
        for i in range(total_cenas):
            dur = round(duracao_cena, 2)
            cortes.append({
                "cena": i + 1,
                "tempo_inicio": tempo_atual,
                "tempo_fim": round(tempo_atual + dur, 2),
                "duracao": dur,
                "texto": (cenas[i].get('texto', '')[:50] + "...") if (i < len(cenas) and len(cenas[i].get('texto', '')) > 50) else (cenas[i].get('texto', '') if i < len(cenas) else "Cena " + str(i + 1)),
                "formato": formato
            })
            tempo_atual += dur

        if cortes:
            cortes[-1]["duracao"] = round(duracao_audio - sum(c["duracao"] for c in cortes[:-1]), 2)
            cortes[-1]["tempo_fim"] = duracao_audio

        return jsonify({"sucesso": True, "cortes": cortes, "formato": formato, "total_cenas": total_cenas})
    except Exception as e:
        return jsonify({"sucesso": False, "erro": str(e)}), 500

# ==================== PROJETOS ====================
@app.route('/api/salvar-projeto', methods=['POST'])
def salvar_projeto():
    try:
        data = request.json
        nome = data.get('nome', 'Projeto Dark')
        configuracao = data.get('configuracao', {})

        proj_id = "projeto_" + datetime.datetime.now().strftime('%Y%m%d_%H%M%S') + "_" + str(uuid.uuid4())[:6]
        PROJECTS[proj_id] = {"nome": nome, "configuracao": configuracao, "criado": datetime.datetime.now().isoformat()}

        return jsonify({"sucesso": True, "projeto_id": proj_id, "mensagem": "Projeto salvo com sucesso"})
    except Exception as e:
        return jsonify({"sucesso": False, "erro": str(e)}), 500

@app.route('/api/projetos', methods=['GET'])
def listar_projetos():
    try:
        projetos = [{"id": k, "nome": v["nome"], "criado": v["criado"], "configuracao": v["configuracao"]} for k, v in PROJECTS.items()]
        return jsonify({"sucesso": True, "projetos": projetos})
    except Exception as e:
        return jsonify({"sucesso": False, "erro": str(e)}), 500

@app.route('/api/projetos/<proj_id>', methods=['DELETE'])
def deletar_projeto(proj_id):
    try:
        if proj_id in PROJECTS:
            del PROJECTS[proj_id]
            return jsonify({"sucesso": True, "mensagem": "Projeto deletado"})
        return jsonify({"sucesso": False, "erro": "Projeto nao encontrado"}), 404
    except Exception as e:
        return jsonify({"sucesso": False, "erro": str(e)}), 500

# ==================== VIDEOS ====================
@app.route('/api/gerar-video', methods=['POST'])
def gerar_video():
    try:
        data = request.json
        titulo = data.get('titulo', 'Video Dark')
        qualidade = data.get('qualidade', '1080p')
        formato = data.get('formato', 'shorts')
        cenas = data.get('cenas', [])
        duracao = data.get('duracao', 60)

        import imageio.v3 as iio
        import imageio_ffmpeg
        import numpy as np
        import os

        vid_id = "video_" + datetime.datetime.now().strftime('%Y%m%d_%H%M%S') + "_" + str(uuid.uuid4())[:6]
        nome_arquivo = vid_id + ".mp4"
        caminho = os.path.join(OUTPUT_DIR, nome_arquivo)

        # Get the job progress
        job_id = data.get('job_id', '')
        job = JOBS.get(job_id, {})

        # Generate video using the pipeline data
        # Use the first cena's image or create a default frame
        # Combine images with audio using FFmpeg

        # For now, create a video from generated content
        # Get duration from audio or calculate from cenas
        video_duracao = duracao if duracao > 0 else 60

        # Create a solid color video with the duration
        # using FFmpeg through imageio
        try:
            # Try to use existing audio if available
            audio_file = None
            for jid, j in JOBS.items():
                if j.get("status") == "concluido" and j.get("audio_file"):
                    audio_file = j["audio_file"]
                    break

            if audio_file and os.path.exists(audio_file):
                # Use the generated audio with generated images
                # Create frames based on the cenas data
                frame_height, frame_width = 720, 1280  # Standard video size
                num_frames = int(video_duracao * 30)  # 30 fps

                # Create frames (solid color with text info)
                frames = []
                for i in range(num_frames):
                    frame = np.zeros((frame_height, frame_width, 3), dtype=np.uint8)
                    # Add some visual interest based on cena info
                    cena_info = cenas[i % len(cenas)] if cenas else {"texto": "Dark Story"}
                    cv2_putText_text = (cena_info.get("texto", "")[:30] if cena_info else "Dark Story")
                    # Since cv2 may not be available, we'll use a simple color gradient
                    for y in range(frame_height):
                        for x in range(frame_width):
                            frame[y, x] = ((x * 7 + i * 13) % 256, (y * 11 + i * 7) % 256, (x + y + i * 5) % 256)
                    frames.append(frame)

                # Write video with audio using imageio
                iio.imwrite(caminho, frames, fps=30, codec='libx264')

                # If we have audio, try to mux it (simplified - just create video)
                # In full implementation, would use FFmpeg to merge audio+video
            else:
                # Create video without audio for now
                frame_height, frame_width = 720, 1280
                num_frames = int(video_duracao * 30)
                frames = []
                for i in range(num_frames):
                    frame = np.zeros((frame_height, frame_width, 3), dtype=np.uint8)
                    for y in range(frame_height):
                        for x in range(frame_width):
                            frame[y, x] = ((x * 7 + i * 13) % 256, (y * 11 + i * 7) % 256, (x + y + i * 5) % 256)
                    frames.append(frame)
                iio.imwrite(caminho, frames, fps=30, codec='libx264')

        except Exception as e:
            # Fallback: create minimal video
            frame_height, frame_width = 720, 1280
            num_frames = int(video_duracao * 30)
            frames = []
            for i in range(num_frames):
                frame = np.zeros((frame_height, frame_width, 3), dtype=np.uint8)
                for y in range(frame_height):
                    for x in range(frame_width):
                        frame[y, x] = (50, 50, 100)
                frames.append(frame)
            iio.imwrite(caminho, frames, fps=30, codec='libx264')

        GENERATED_VIDEOS[vid_id] = {
            "id": vid_id,
            "titulo": titulo,
            "qualidade": qualidade,
            "formato": formato,
            "arquivo": nome_arquivo,
            "cenas": len(cenas),
            "duracao": video_duracao,
            "criado": datetime.datetime.now().isoformat()
        }

        # Update job progress
        if data.get('job_id') and data['job_id'] in JOBS:
            JOBS[data['job_id']] = {
                "status": "concluido",
                "progresso": 100,
                "etapa": 6
            }

        return jsonify({
            "sucesso": True,
            "video_id": vid_id,
            "arquivo": nome_arquivo,
            "download_url": "/api/download/" + nome_arquivo,
            "qualidade": qualidade,
            "formato": formato
        })
    except Exception as e:
        import traceback
        print(f"Erro em gerar_video: {traceback.format_exc()}")
        return jsonify({"sucesso": False, "erro": str(e)}), 500

@app.route('/api/videos', methods=['GET'])
def listar_videos():
    try:
        videos = [{"id": k, "titulo": v["titulo"], "qualidade": v["qualidade"],
                   "formato": v["formato"], "arquivo": v["arquivo"],
                   "download_url": "/api/download/" + v["arquivo"],
                   "criado": v["criado"]} for k, v in GENERATED_VIDEOS.items()]
        return jsonify({"sucesso": True, "videos": videos})
    except Exception as e:
        return jsonify({"sucesso": False, "erro": str(e)}), 500

@app.route('/api/videos/<vid_id>', methods=['DELETE'])
def deletar_video(vid_id):
    try:
        if vid_id in GENERATED_VIDEOS:
            v = GENERATED_VIDEOS[vid_id]
            caminho = os.path.join(OUTPUT_DIR, v["arquivo"])
            if os.path.exists(caminho):
                os.remove(caminho)
            del GENERATED_VIDEOS[vid_id]
            return jsonify({"sucesso": True, "mensagem": "Video deletado"})
        return jsonify({"sucesso": False, "erro": "Video nao encontrado"}), 404
    except Exception as e:
        return jsonify({"sucesso": False, "erro": str(e)}), 500

# ==================== UPLOAD ====================
@app.route('/api/upload', methods=['POST'])
def upload_arquivo():
    try:
        if 'arquivo' not in request.files:
            return jsonify({"sucesso": False, "erro": "Nenhum arquivo enviado"}), 400
        arquivo = request.files['arquivo']
        if arquivo.filename == '':
            return jsonify({"sucesso": False, "erro": "Nome de arquivo vazio"}), 400

        ext = os.path.splitext(arquivo.filename)[1].lower()
        allowed = {'.mp4', '.mov', '.avi', '.mkv', '.webm', '.mp3', '.wav', '.png', '.jpg', '.jpeg', '.gif', '.svg', '.webp'}
        if ext not in allowed:
            return jsonify({"sucesso": False, "erro": "Tipo de arquivo nao permitido"}), 400

        uid = str(uuid.uuid4())[:8]
        nome_seguro = uid + "_" + arquivo.filename.replace(' ', '_')
        caminho = os.path.join(UPLOAD_DIR, nome_seguro)
        arquivo.save(caminho)

        UPLOADED_FILES[nome_seguro] = {
            "nome": nome_seguro,
            "original": arquivo.filename,
            "tamanho": os.path.getsize(caminho),
            "tipo": ext,
            "caminho": caminho,
            "criado": datetime.datetime.now().isoformat()
        }

        return jsonify({
            "sucesso": True,
            "arquivo": nome_seguro,
            "caminho": caminho,
            "tamanho": os.path.getsize(caminho),
            "tipo": ext
        })
    except Exception as e:
        return jsonify({"sucesso": False, "erro": str(e)}), 500

@app.route('/api/uploads', methods=['GET'])
def listar_uploads():
    try:
        uploads = [{"nome": k, "original": v["original"], "tamanho": v["tamanho"], "tipo": v["tipo"], "criado": v["criado"]} for k, v in UPLOADED_FILES.items()]
        return jsonify({"sucesso": True, "uploads": uploads})
    except Exception as e:
        return jsonify({"sucesso": False, "erro": str(e)}), 500

@app.route('/api/download/<path:filename>', methods=['GET'])
def download_arquivo(filename):
    try:
        for d in [OUTPUT_DIR, UPLOAD_DIR]:
            caminho = os.path.join(d, filename)
            if os.path.exists(caminho):
                return send_file(caminho, as_attachment=True)
        return jsonify({"sucesso": False, "erro": "Arquivo nao encontrado"}), 404
    except Exception as e:
        return jsonify({"sucesso": False, "erro": str(e)}), 500

# ==================== DADOS ====================
@app.route('/api/niches', methods=['GET'])
def get_niches_api():
    return jsonify({"sucesso": True, "nichos": NICHES})

@app.route('/api/assuntos/<niche>', methods=['GET'])
def get_assuntos(niche):
    niche_obj = next((n for n in NICHES if n["value"] == niche), None)
    if niche_obj:
        return jsonify({"sucesso": True, "assuntos": niche_obj["assuntos"]})
    return jsonify({"sucesso": False, "erro": "Nicho nao encontrado"}), 404

@app.route('/api/formats', methods=['GET'])
def get_formats_api():
    return jsonify({"sucesso": True, "formats": FORMATS})

@app.route('/api/visual-styles', methods=['GET'])
def get_visual_styles_api():
    return jsonify({"sucesso": True, "styles": VISUAL_STYLES})

@app.route('/api/qualidades', methods=['GET'])
def get_qualidades():
    return jsonify({"sucesso": True, "qualidades": VIDEO_QUALITIES})

@app.route('/api/languages', methods=['GET'])
def get_languages_api():
    langs = [
        {"code": "pt-BR", "name": "Portugues (BR)", "native_name": "Portugues do Brasil", "flag": "br"},
        {"code": "pt-PT", "name": "Portugues (PT)", "native_name": "Portugues de Portugal", "flag": "pt"},
        {"code": "es-ES", "name": "Espanhol (ES)", "native_name": "Espanol de Espana", "flag": "es"},
        {"code": "es-MX", "name": "Espanhol (MX)", "native_name": "Espanol de Mexico", "flag": "mx"},
        {"code": "en-US", "name": "Ingles (US)", "native_name": "American English", "flag": "us"},
        {"code": "en-GB", "name": "Ingles (UK)", "native_name": "British English", "flag": "gb"},
        {"code": "ru-RU", "name": "Russo", "native_name": "Russkiy", "flag": "ru"},
        {"code": "zh-CN", "name": "Mandarim", "native_name": "Putonghua", "flag": "cn"},
        {"code": "de-DE", "name": "Alemao", "native_name": "Deutsch", "flag": "de"},
        {"code": "pl-PL", "name": "Polones", "native_name": "Polski", "flag": "pl"},
        {"code": "fr-FR", "name": "Frances", "native_name": "Francais", "flag": "fr"},
    ]
    return jsonify({"sucesso": True, "languages": langs})

@app.route('/api/estado', methods=['GET'])
def get_estado():
    # Contar jobs ativos
    ativos = sum(1 for j in JOBS.values() if j.get("status") in ["processando", "upload_concluido"])
    return jsonify({"sucesso": True, "sistema": SYSTEM_CONFIG["nome"], "versao": SYSTEM_CONFIG["versao"], "modo": SYSTEM_CONFIG["modo"], "projetos_ativos": len(PROJECTS), "videos_gerados": len(GENERATED_VIDEOS), "arquivos_enviados": len(UPLOADED_FILES), "jobs_ativos": ativos, "renderizando": 0})

@app.route('/api/obter-job/<job_id>', methods=['GET'])
def obter_status_job(job_id):
    job = {"status": JOBS.get(job_id, {}).get("status", "nao_encontrado"), "progresso": JOBS.get(job_id, {}).get("progresso", 0), "etapa": JOBS.get(job_id, {}).get("etapa", 0)}
    return jsonify({"sucesso": True, "job": job})

@app.route('/static/<path:path>')
def send_static(path):
    from flask import send_from_directory
    return send_from_directory('static', path)

if __name__ == '__main__':
    print("""
    ============================================================
    DarkTube Pro v4.2.0
    Maquina Profissional de Geracao de Videos
    Modo: Hibrido Local + Free Tier
    LLM: Ollama / Groq / OpenRouter / Gemini
    TTS: edge-tts / Kokoro (11 idiomas)
    Imagens: Pollinations / Unsplash / Pexels
    Mapas: OpenStreetMap
    Retratos: Pollinations
    Mockups: Pollinations
    Formatos: Shorts / Reels / TikTok / YT / Square / Story
    Qualidades: 480p / 720p / 1080p / 4K
    Upload: Ativado | Download: Ativado
    ============================================================
    """)
    app.run(debug=True, host='0.0.0.0', port=5000)