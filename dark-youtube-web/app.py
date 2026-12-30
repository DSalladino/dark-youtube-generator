#!/usr/bin/env python3
"""Dark YouTube Video Generator - Web Platform (Standalone Mode)"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os
import json
import datetime
import tempfile

app = Flask(__name__)
app.static_folder = 'static'
CORS(app)

# Dados mock para demonstração da web interface
MOCK_SCRIPTS = {
    "true_crime": {
        "title": "The Truth About: The Black Dahlia Murder",
        "topic": "The Black Dahlia Murder",
        "niche": "true_crime",
        "style": "cinematic",
        "duration": 8,
        "sections": [
            {"type": "introduction", "content": "Welcome to another exploration of The Black Dahlia Murder. In this video, we'll delve into the darker aspects of this topic that has captured our collective imagination."},
            {"type": "evidence_presentation", "content": "Through careful analysis of the available evidence, we can piece together what happened. The key pieces of evidence include fingerprints, witnesses, timelines, and forensic data."},
            {"type": "timeline", "content": "Building a chronological understanding helps us grasp the sequence of events and their significance."},
            {"type": "suspicion", "content": "Throughout the investigation, certain individuals or factors emerged as particularly noteworthy."},
            {"type": "conclusion", "content": "While many questions remain unanswered, the patterns we've identified offer us a clearer picture of what transpired."}
        ],
        "narration": "Welcome to another exploration of The Black Dahlia Murder. In this video, we'll delve into the darker aspects of this topic that has captured our collective imagination. Through careful analysis of the available evidence, we can piece together what happened. The key pieces of evidence include fingerprints, witnesses, timelines, and forensic data. Building a chronological understanding helps us grasp the sequence of events and their significance. Throughout the investigation, certain individuals or factors emerged as particularly noteworthy. While many questions remain unanswered, the patterns we've identified offer us a clearer picture of what transpired.",
        "thumbnail_concept": "Dark dramatic scene representing: The Black Dahlia Murder",
        "key_elements": ["victim", "suspect", "motive", "timeline", "evidence"]
    },
    "horror": {
        "title": "Chilling Tales From: The Bell Witch",
        "topic": "The Bell Witch",
        "niche": "horror",
        "style": "noir",
        "duration": 6,
        "sections": [
            {"type": "setup", "content": "In a world where The Bell Witch remains shrouded in mystery, we begin our journey into the unknown."},
            {"type": "strange_occurrences", "content": "From the first unexplained event, a pattern emerged that would change everything."},
            {"type": "climax", "content": "The tension reached its peak when the most significant revelation came to light."},
            {"type": "reveal", "content": "After careful analysis, the truth behind the mystery finally comes into focus."},
            {"type": "ending", "content": "The legacy of this mystery continues to fascinate and intrigue new generations."}
        ],
        "narration": "In a world where The Bell Witch remains shrouded in mystery, we begin our journey into the unknown. From the first unexplained event, a pattern emerged that would change everything. The tension reached its peak when the most significant revelation came to light. After careful analysis, the truth behind the mystery finally comes into focus. The legacy of this mystery continues to fascinate and intrigue new generations.",
        "thumbnail_concept": "Dark silhouette with haunted mansion silhouette and red accent: The Bell Witch",
        "key_elements": ["location", "entity", "victim", "supernatural_signs"]
    },
    "mystery": {
        "title": "The Unsolved Mystery of: Zodiac Killer Ciphers",
        "topic": "Zodiac Killer Ciphers",
        "niche": "mystery",
        "style": "gothic",
        "duration": 7,
        "sections": [
            {"type": "the_question", "content": "The question remains: Who was the Zodiac Killer?"},
            {"type": "clues_revealed", "content": "Clues revealed through the cipher codes and witness statements."},
            {"type": "suspects_examined", "content": "Suspects examined through police records and connections."},
            {"type": "twist", "content": "A surprising twist changes everything we thought we knew."},
            {"type": "resolution", "content": "The case remains officially unsolved to this day."}
        ],
        "narration": "The question remains: Who was the Zodiac Killer? Clues revealed through the cipher codes and witness statements. Suspects examined through police records and connections. A surprising twist changes everything we thought we knew. The case remains officially unsolved to this day.",
        "thumbnail_concept": "Question mark icon with foggy background and title: Zodiac Killer Ciphers",
        "key_elements": ["puzzle", "clues", "red_herrings", "solution"]
    },
    "conspiracy": {
        "title": "The Hidden Truth About: MKUltra Mind Control",
        "topic": "MKUltra Mind Control",
        "niche": "conspiracy",
        "style": "atmospheric",
        "duration": 8,
        "sections": [
            {"type": "claim_presentation", "content": "The claim that MKUltra was a mind control program conducted by the CIA."},
            {"type": "evidence_analysis", "content": "Analysis of declassified documents and testimony from former participants."},
            {"type": "connections", "content": "Connections drawn between MKUltra and other covert operations."},
            {"type": "implications", "content": "The implications of mind control programs on modern society."},
            {"type": "unknown", "content": "What we still don't know about the full extent of the program."}
        ],
        "narration": "The claim that MKUltra was a mind control program conducted by the CIA. Analysis of declassified documents and testimony from former participants. Connections drawn between MKUltra and other covert operations. The implications of mind control programs on modern society. What we still don't know about the full extent of the program.",
        "thumbnail_concept": "Secret documents with red X markings and warning symbols: MKUltra Mind Control",
        "key_elements": ["secret_organization", "covered_up", "pattern", "consequences"]
    },
    "paranormal": {
        "title": "Paranormal Encounters: Tower of London Ghosts",
        "topic": "Tower of London Ghosts",
        "niche": "paranormal",
        "style": "atmospheric",
        "duration": 5,
        "sections": [
            {"type": "location_history", "content": "The Tower of London has stood for nearly a millennium, witnessing history's darkest moments."},
            {"type": "encounters", "content": "Ghostly encounters reported by guards and visitors throughout the centuries."},
            {"type": "evidence_capture", "content": "EVP recordings and photographic evidence of paranormal activity."},
            {"type": "explanations", "content": "Rational explanations offered by historians and psychologists."},
            {"type": "conclusion", "content": "Whether you believe in ghosts or not, the Tower's dark history is undeniable."}
        ],
        "narration": "The Tower of London has stood for nearly a millennium, witnessing history's darkest moments. Ghostly encounters reported by guards and visitors throughout the centuries. EVP recordings and photographic evidence of paranormal activity. Rational explanations offered by historians and psychologists. Whether you believe in ghosts or not, the Tower's dark history is undeniable.",
        "thumbnail_concept": "Ethereal ghost image with glowing eyes and mist: Tower of London Ghosts",
        "key_elements": ["location", "entity_type", "EVP", "witness_testimony"]
    }
}

MOCK_VISUAL_STYLES = [
    {
        "name": "Cinematic",
        "description": "Estilo cinematográfico com iluminação baixa e alto contraste",
        "color_palette": ["deep_black", "midnight_blue", "blood_red", "ghost_white"],
        "lighting": "low_key, high_contrast",
        "mood": "cinematic and dramatic",
        "effects": ["grain", "vignette"]
    },
    {
        "name": "Noir",
        "description": "Estilo noir com chiaroscuro e paleta preto/branco",
        "color_palette": ["black", "charcoal", "white", "amber"],
        "lighting": "chiaroscuro, Venetian blinds",
        "mood": "mysterious and gritty",
        "effects": ["film_grain"]
    },
    {
        "name": "Gothic",
        "description": "Estilo gótico com tons escuros e atmosfericos",
        "color_palette": ["black", "dark_purple", "bone_white", "oxidized_green"],
        "lighting": "moody, shafts_of_light",
        "mood": "ancient and foreboding",
        "effects": ["steam", "fog"]
    },
    {
        "name": "Atmospheric",
        "description": "Estilo atmosferico com luz da lua e glow suave",
        "color_palette": ["midnight_blue", "deep_purple", "electric_blue", "soft_white"],
        "lighting": "soft moonlight, ambient glow",
        "mood": "evocative and moody",
        "effects": ["bokeh", "light_leaks"]
    }
]

MOCK_FORMATS = [
    {"name": "YouTube Vertical", "aspect_ratio": "9:16", "resolution": "1080x1920", "platform": "YouTube Shorts"},
    {"name": "Instagram Reels", "aspect_ratio": "9:16", "resolution": "1080x1920", "platform": "Instagram"},
    {"name": "TikTok", "aspect_ratio": "9:16", "resolution": "1080x1920", "platform": "TikTok"},
    {"name": "YouTube Horizontal", "aspect_ratio": "16:9", "resolution": "1920x1080", "platform": "YouTube Traditional"}
]

MOCK_NICHES = [
    {"value": "true_crime", "label": "True Crime", "keywords": ["murder", "killer", "investigation"]},
    {"value": "horror", "label": "Horror", "keywords": ["ghost", "haunted", "supernatural"]},
    {"value": "mystery", "label": "Mystery", "keywords": ["unsolved", "puzzle", "enigma"]},
    {"value": "conspiracy", "label": "Conspiracy", "keywords": ["secret", "covered_up", "agenda"]},
    {"value": "paranormal", "label": "Paranormal", "keywords": ["ghost", "spirit", "afterlife"]}
]

MOCK_LANGUAGES = [
    {"code": "pt", "name": "Português", "native_name": "Português"},
    {"code": "en", "name": "English", "native_name": "English"},
    {"code": "es", "name": "Español", "native_name": "Español"},
    {"code": "fr", "name": "Français", "native_name": "Français"},
    {"code": "de", "name": "Deutsch", "native_name": "Deutsch"}
]


@app.route('/')
def index():
    return render_template('index.html',
        scripts=MOCK_SCRIPTS,
        visual_styles=MOCK_VISUAL_STYLES,
        formats=MOCK_FORMATS,
        niches=MOCK_NICHES,
        languages=MOCK_LANGUAGES
    )


@app.route('/api/generate-script', methods=['POST'])
def generate_script():
    try:
        data = request.json
        niche = data.get('niche', 'true_crime')
        style = data.get('style', 'cinematic')
        duration = data.get('duration', 8)
        language = data.get('language', 'portuguese')
        
        # Usar dados mock
        script = MOCK_SCRIPTS.get(niche, MOCK_SCRIPTS["true_crime"])
        
        # Ajustar duração se necessário (usar o da script mock)
        effective_duration = duration if duration <= 30 else script["duration"]
        
        return jsonify({
            'success': True,
            'script': {
                'title': script['title'],
                'topic': script['topic'],
                'niche': script['niche'],
                'style': script['style'],
                'duration': effective_duration,
                'sections': script['sections'],
                'narration': script['narration'],
                'thumbnail_concept': script['thumbnail_concept'],
                'key_elements': script['key_elements']
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/generate-audio', methods=['POST'])
def generate_audio():
    try:
        data = request.json
        text = data.get('text', '')
        voice = data.get('voice', 'male')
        language = data.get('language', 'portuguese')
        
        # Gerar arquivo de áudio mock
        tmp_file = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False, prefix="dark_channel_")
        tmp_path = tmp_file.name
        tmp_file.close()
        
        import json
        metadata = {
            "text": text[:80] + ("..." if len(text) > 80 else ""),
            "voice": voice,
            "provider": "mock",
            "generated": True,
            "language": language
        }
        with open(tmp_path + ".meta", "w") as f:
            json.dump(metadata, f, indent=2)
        
        return jsonify({'success': True, 'audio_file': tmp_path})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/generate-visual', methods=['POST'])
def generate_visual():
    try:
        data = request.json
        style = data.get('style', 'cinematic')
        
        # Configurações de estilo
        style_configs = {
            "cinematic": {"color_palette": ["deep_black", "midnight_blue", "blood_red", "ghost_white"], "lighting": "low_key, high_contrast", "mood": "cinematic and dramatic", "effects": ["grain", "vignette"]},
            "noir": {"color_palette": ["black", "charcoal", "white", "amber"], "lighting": "chiaroscuro, Venetian blinds", "mood": "mysterious and gritty", "effects": ["film_grain"]},
            "gothic": {"color_palette": ["black", "dark_purple", "bone_white", "oxidized_green"], "lighting": "moody, shafts_of_light", "mood": "ancient and foreboding", "effects": ["steam", "fog"]},
            "atmospheric": {"color_palette": ["midnight_blue", "deep_purple", "electric_blue", "soft_white"], "lighting": "soft moonlight, ambient glow", "mood": "evocative and moody", "effects": ["bokeh", "light_leaks"]}
        }
        style_config = style_configs.get(style, style_configs["cinematic"])
        
        # Retornar visuals mock baseados no estilo
        visuals = []
        for i in range(5):  # 5 scenes
            visuals.append({
                "index": i,
                "description": "Cena " + str(i+1) + ": elemento misterioso do estilo " + style,
                "visual_prompt": "cinematic dark channel YouTube video scene, " + style_config['mood'] + ", " + style_config['color_palette'][0] + ", " + style_config['lighting'] + ", moody lighting, high contrast, atmospheric, 8k resolution, video still",
                "assets": ["atmospheric_background"],
                "duration": 3 + (i % 3),
                "style": style,
                "color_palette": style_config['color_palette'],
                "lighting": style_config['lighting'],
                "effects": style_config['effects'],
                "status": "generated"
            })
        
        return jsonify({'success': True, 'visuals': visuals})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/assemble-video', methods=['POST'])
def assemble_video():
    try:
        data = request.json
        video_file = "output/dark_video_" + datetime.datetime.now().strftime('%Y%m%d_%H%M%S') + ".mp4"
        
        # Criar documento de montagem
        doc = {
            "video_filename": video_file,
            "script_title": data.get('script', {}).get('title', 'Unknown'),
            "script_niche": data.get('script', {}).get('niche', 'unknown'),
            "duration_minutes": data.get('script', {}).get('duration', 8),
            "audio_file": data.get('audio_file', ''),
            "scene_count": len(data.get('visuals', [])),
            "visual_style": data.get('script', {}).get('style', 'cinematic'),
            "scenes": data.get('visuals', [])
        }
        
        os.makedirs("output", exist_ok=True)
        doc_path = video_file.replace(".mp4", "_assembly.json")
        with open(doc_path, "w") as f:
            json.dump(doc, f, indent=2)
        
        return jsonify({
            'success': True,
            'video_file': video_file
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/generate-metadata', methods=['POST'])
def generate_metadata():
    try:
        data = request.json
        script = data.get('script', {})
        niche = data.get('niche', 'true_crime')
        
        # Gerar metadados baseados no nicho
        title_templates = {
            "true_crime": ["The True Story of: " + script['topic'], "What Really Happened: " + script['topic'], "The " + script['topic'] + " Case That Shocked Everyone"],
            "horror": ["Chilling Tales From: " + script['topic'], "You Won't Believe: " + script['topic'], "The Most Haunting: " + script['topic']],
            "mystery": ["The Unsolved Mystery of: " + script['topic'], "Can You Solve: " + script['topic'], "The Hidden Secret of: " + script['topic']],
            "conspiracy": ["The Hidden Truth About: " + script['topic'], "What They Don't Want You to Know: " + script['topic'], "The Secret Agenda Behind: " + script['topic']],
            "paranormal": ["Paranormal Encounters: " + script['topic'], "Ghostly Stories From: " + script['topic'], "The Other Side of: " + script['topic']]
        }
        
        tags_base = ["dark", "mystery", "true crime", "horror", "unsolved", niche, "storytelling", "faceless", "youtube"]
        topic_words = [w for w in script['topic'].lower().split() if len(w) > 3]
        style_tags = {
            "cinematic": ["cinematic", "visual_storytelling", "8k"],
            "noir": ["noir", "chiaroscuro", "black_and_white"],
            "gothic": ["gothic", "atmospheric", "supernatural"],
            "atmospheric": ["atmospheric", "moody", "evocative"]
        }
        
        metadata = {
            "title": title_templates.get(niche, title_templates["true_crime"])[0],
            "description": "In this video, we explore " + script['topic'] + ". If you enjoyed this content, make sure to hit the like button, subscribe for more dark channel videos, and ring the bell so you never miss an upload. #dark #mystery #truecrime #horror #unsolved #" + niche,
            "tags": tags_base + topic_words + style_tags.get(script.get('style', 'cinematic'), style_tags["cinematic"]),
            "thumbnail_text": "The Truth About: " + (script['topic'][:30] + "..." if len(script['topic']) > 30 else script['topic']),
            "category": "27" if niche in ["true_crime", "mystery", "conspiracy"] else "28",
            "visibility": "public"
        }
        
        return jsonify({'success': True, 'metadata': metadata})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/formats', methods=['GET'])
def get_formats_api():
    return jsonify({'success': True, 'formats': MOCK_FORMATS})


@app.route('/api/visual-styles', methods=['GET'])
def get_visual_styles_api():
    return jsonify({'success': True, 'styles': MOCK_VISUAL_STYLES})


@app.route('/api/niches', methods=['GET'])
def get_niches_api():
    return jsonify({'success': True, 'nichos': MOCK_NICHES})


@app.route('/api/languages', methods=['GET'])
def get_languages_api():
    return jsonify({'success': True, 'languages': MOCK_LANGUAGES})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)