#!/usr/bin/env python3
"""Dark YouTube Channel Video Generator - Quick Start Edition"""

import argparse
import sys
import os
import json
import random
from datetime import datetime

MOCK_TOPICS = {
    "true_crime": [
        "The Black Dahlia Murder",
        "D.B. Cooper Hijacking",
        "JonBenet Ramsey Case",
        "Lizzie Borden Axe Murders",
        "Jimmy Hoffa Disappearance"
    ],
    "horror": [
        "The Bell Witch",
        "The Dybbuk Box",
        "Amityville Horror",
        "Enfield Poltergeist",
        "Manila Hostage Situation"
    ],
    "mystery": [
        "Zodiac Killer Ciphers",
        "Somerton Man",
        "Isdal Woman",
        "Gloucester Parkway",
        "Black Dahlia (revisited)"
    ],
    "conspiracy": [
        "MKUltra Mind Control",
        "Philadelphia Experiment",
        "Project Blue Book",
        "Montauk Project",
        "CIA Drug Trafficking"
    ],
    "paranormal": [
        "Tower of London Ghosts",
        "Myrtles Plantation",
        "Winchester Mystery House",
        "Eastern State Penitentiary",
        "Trans-Allegheny Lunatic Asylum"
    ]
}

MOCK_STORIES = {
    "The Black Dahlia Murder": {"key_elements": ["victim", "suspect", "motive", "timeline", "evidence"], "structure": ["introduction", "evidence_presentation", "timeline", "suspicion", "conclusion"]},
    "The Bell Witch": {"key_elements": ["location", "entity", "victim", "supernatural_signs"], "structure": ["setup", "strange_occurrences", "climax", "reveal", "ending"]},
    "Zodiac Killer Ciphers": {"key_elements": ["puzzle", "clues", "red_herrings", "solution"], "structure": ["the_question", "clues_revealed", "suspects_examined", "twist", "resolution"]},
    "MKUltra Mind Control": {"key_elements": ["secret_organization", "covered_up", "pattern", "consequences"], "structure": ["claim_presentation", "evidence_analysis", "connections", "implications", "unknown"]},
    "Tower of London Ghosts": {"key_elements": ["location", "entity_type", "EVP", "witness_testimony"], "structure": ["location_history", "encounters", "evidence_capture", "explanations", "conclusion"]}
}

class ScriptGenerator:
    def generate(self, topic, style="cinematic", duration=8):
        story = None
        for key, value in MOCK_STORIES.items():
            if key.lower() in topic.lower() or topic.lower() in key.lower():
                story = value
                break
        if story is None:
            first_key = list(MOCK_STORIES.keys())[0]
            story = MOCK_STORIES[first_key]
        niche = "true_crime"
        for niche_key in MOCK_STORIES.keys():
            if niche_key.lower() in topic.lower():
                niche = niche_key
                break
        titles = ["The Truth About: " + topic, "What Really Happened: " + topic, "The " + topic + " That Shocked the World"]
        sections = []
        for section_type in story["structure"]:
            if section_type == "introduction":
                content = "Welcome to another exploration of " + topic + ". In this video, we'll delve into the darker aspects of this topic that has captured our collective imagination."
            elif section_type == "evidence_presentation":
                content = "Through careful analysis of the available evidence, we can piece together what happened. The key pieces of evidence include fingerprints, witnesses, timelines, and forensic data."
            elif section_type == "timeline":
                content = "Building a chronological understanding helps us grasp the sequence of events and their significance."
            elif section_type == "suspicion":
                content = "Throughout the investigation, certain individuals or factors emerged as particularly noteworthy."
            elif section_type == "conclusion":
                content = "While many questions remain unanswered, the patterns we've identified offer us a clearer picture of what transpired."
            elif section_type == "setup":
                content = "In a world where " + topic + " remains shrouded in mystery, we begin our journey into the unknown."
            elif section_type == "strange_occurrences":
                content = "From the first unexplained event, a pattern emerged that would change everything."
            elif section_type == "climax":
                content = "The tension reached its peak when the most significant revelation came to light."
            elif section_type == "reveal":
                content = "After careful analysis, the truth behind the mystery finally comes into focus."
            elif section_type == "ending":
                content = "The legacy of this mystery continues to fascinate and intrigue new generations."
            else:
                content = section_type + ": " + topic
            sections.append({"type": section_type, "content": content})
        narration_parts = [s["content"] for s in sections]
        narration = " ".join(narration_parts)
        word_count = len(narration.split())
        target_words = duration * 150
        if word_count < target_words:
            transitions = ["Furthermore", "Moreover", "Additionally", "In conclusion"]
            filler = random.choice(transitions) + " we continue to explore the depths of this mystery."
            narration += " " + filler
        return {"title": random.choice(titles), "topic": topic, "niche": niche, "style": style, "duration": duration, "sections": sections, "narration": narration, "thumbnail_concept": "Dark dramatic scene representing: " + topic[:50], "created_at": datetime.now().isoformat(), "key_elements": story["key_elements"]}

class AudioProducer:
    def generate(self, narration_text, voice="male"):
        import tempfile
        tmp_file = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False, prefix="dark_channel_")
        tmp_path = tmp_file.name
        tmp_file.close()
        import json
        metadata = {"text": narration_text[:80] + ("..." if len(narration_text) > 80 else ""), "voice": voice, "provider": "mock", "generated": True}
        with open(tmp_path + ".meta", "w") as f:
            json.dump(metadata, f, indent=2)
        return tmp_path

class VisualGenerator:
    def __init__(self):
        self.styles = {"cinematic": {"color_palette": ["deep_black", "midnight_blue", "blood_red", "ghost_white"], "lighting": "low_key, high_contrast", "mood": "cinematic and dramatic", "effects": ["grain", "vignette"]}, "noir": {"color_palette": ["black", "charcoal", "white", "amber"], "lighting": "chiaroscuro, Venetian blinds", "mood": "mysterious and gritty", "effects": ["film_grain"]}, "gothic": {"color_palette": ["black", "dark_purple", "bone_white", "oxidized_green"], "lighting": "moody, shafts_of_light", "mood": "ancient and foreboding", "effects": ["steam", "fog"]}, "atmospheric": {"color_palette": ["midnight_blue", "deep_purple", "electric_blue", "soft_white"], "lighting": "soft moonlight, ambient glow", "mood": "evocative and moody", "effects": ["bokeh", "light_leaks"]}}

    def generate(self, scenes, style="cinematic"):
        style_config = self.styles.get(style, self.styles["cinematic"])
        generated = []
        for i, scene_desc in enumerate(scenes):
            content = scene_desc.get("content", "Dark scene")
            visual_prompt = "cinematic dark channel YouTube video scene, " + style_config['mood'] + ", " + style_config['color_palette'][0] + ", " + style_config['lighting'] + ", moody lighting, high contrast, atmospheric, 8k resolution, video still"
            generated.append({"index": i, "description": content, "visual_prompt": visual_prompt, "assets": ["atmospheric_background"], "duration": 3 + (i % 3), "style": style, "color_palette": style_config["color_palette"], "lighting": style_config["lighting"], "effects": style_config.get("effects", []), "status": "generated"})
        return generated

class VideoAssembler:
    def assemble(self, visuals, audio_path, script):
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)
        title_slug = script["title"].lower().replace(" ", "_").replace(":", "")
        filename = "output/dark_video_" + title_slug + "_" + os.path.basename(audio_path) + ".mp4"
        doc = {"video_filename": filename, "script_title": script.get("title", "Untitled"), "script_niche": script.get("niche", "unknown"), "duration_minutes": script.get("duration", 8), "audio_file": audio_path, "scene_count": len(visuals), "visual_style": script.get("style", "cinematic"), "scenes": []}
        for viz in visuals:
            scene_doc = {"scene_index": viz.get("index", 0), "description": viz.get("description", ""), "duration_seconds": viz.get("duration", 5), "visual_prompt": viz.get("visual_prompt", ""), "assets": viz.get("assets", []), "status": viz.get("status", "pending")}
            doc["scenes"].append(scene_doc)
        doc_path = os.path.splitext(filename)[0] + "_assembly.json"
        with open(doc_path, "w") as f:
            json.dump(doc, f, indent=2)
        return filename

    def add_subtitles(self, video_path, audio_path, narration_text):
        subtitled_path = video_path.replace(".mp4", "_subtitled.mp4")
        return subtitled_path

class MetadataGenerator:
    def generate(self, script, style="cinematic"):
        niche = script.get("niche", "true_crime")
        title_templates = {"true_crime": ["The True Story of: " + script['topic'], "What Really Happened: " + script['topic'], "The " + script['topic'] + " Case That Shocked Everyone"], "horror": ["Chilling Tales From: " + script['topic'], "You Won't Believe: " + script['topic'], "The Most Haunting: " + script['topic']], "mystery": ["The Unsolved Mystery of: " + script['topic'], "Can You Solve: " + script['topic'], "The Hidden Secret of: " + script['topic']], "conspiracy": ["The Hidden Truth About: " + script['topic'], "What They Don't Want You to Know: " + script['topic'], "The Secret Agenda Behind: " + script['topic']], "paranormal": ["Paranormal Encounters: " + script['topic'], "Ghostly Stories From: " + script['topic'], "The Other Side of: " + script['topic']]}
        tags_base = ["dark", "mystery", "true crime", "horror", "unsolved", niche, "storytelling", "faceless", "youtube"]
        topic_words = [w for w in script["topic"].lower().split() if len(w) > 3]
        style_tags = {"cinematic": ["cinematic", "visual_storytelling", "8k"], "noir": ["noir", "chiaroscuro", "black_and_white"], "gothic": ["gothic", "atmospheric", "supernatural"], "atmospheric": ["atmospheric", "moody", "evocative"]}
        return {"title": random.choice(title_templates.get(niche, title_templates["true_crime"])), "description": "In this video, we explore " + script['topic'] + ". If you enjoyed this content, make sure to hit the like button, subscribe for more dark channel videos, and ring the bell so you never miss an upload. #dark #mystery #truecrime #horror #unsolved #" + niche, "tags": tags_base + topic_words + style_tags.get(style, style_tags["cinematic"]), "thumbnail_text": "The Truth About: " + (script['topic'][:30] + "..." if len(script['topic']) > 30 else script['topic']), "category": "27" if niche in ["true_crime", "mystery", "conspiracy"] else "28", "visibility": "public"}

def cmd_generate(args):
    print("🎬 Generating dark YouTube video: " + args.topic)
    print("   [1/5] Generating script...")
    script_gen = ScriptGenerator()
    script = script_gen.generate(args.topic, args.style, args.duration)
    print("   Title: " + script['title'])
    print("   [2/5] Generating voiceover...")
    audio_prod = AudioProducer()
    audio_file = audio_prod.generate(script['narration'], args.voice)
    print("   Audio saved to: " + audio_file)
    print("   [3/5] Generating visual scenes...")
    visual_gen = VisualGenerator()
    visuals = visual_gen.generate(script['sections'], args.style)
    print("   Generated " + str(len(visuals)) + " visual scenes")
    print("   [4/5] Assembling video...")
    video_assembler = VideoAssembler()
    video_file = video_assembler.assemble(visuals, audio_file, script)
    print("   Video saved to: " + video_file)
    print("   [5/5] Generating metadata...")
    meta_gen = MetadataGenerator()
    metadata = meta_gen.generate(script, args.style)
    print("\n✅ Video generation complete!")
    print("   Title: " + metadata['title'])
    print("   Description: " + metadata['description'][:80] + "...")
    print("   Video: " + video_file)
    print("   Audio: " + audio_file)

def cmd_templates(args):
    print("Available dark channel templates:")
    for niche, topics in MOCK_TOPICS.items():
        print("  • " + niche + "        - " + topics[0] + ", " + topics[1] + "...")

def cmd_batch(args):
    print("🔢 Batch generating " + str(args.count) + " videos for " + args.niche + "...")
    from scripts.batch_generator import BatchGenerator
    batch = BatchGenerator()
    batch.generate(args.niche, args.count, args.duration)

def main():
    parser = argparse.ArgumentParser(description="Dark YouTube Channel Video Generator")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    generate_parser = subparsers.add_parser("generate", help="Generate a single video")
    generate_parser.add_argument("topic", help="Topic for the video")
    generate_parser.add_argument("--style", choices=["cinematic", "noir", "gothic", "atmospheric"], default="cinematic", help="Visual style")
    generate_parser.add_argument("--duration", type=int, default=8, help="Video duration in minutes")
    generate_parser.add_argument("--voice", choices=["male", "female", "neutral"], default="male", help="Voiceover gender")
    generate_parser.set_defaults(func=cmd_generate)
    templates_parser = subparsers.add_parser("templates", help="List available templates")
    templates_parser.set_defaults(func=cmd_templates)
    batch_parser = subparsers.add_parser("batch", help="Batch generate videos")
    batch_parser.add_argument("niche", choices=["true_crime", "horror", "mystery", "conspiracy", "paranormal"], help="Niche/topic niche")
    batch_parser.add_argument("--count", type=int, default=3, help="Number of videos to generate")
    batch_parser.add_argument("--duration", type=int, default=8, help="Video duration in minutes")
    batch_parser.set_defaults(func=cmd_batch)
    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(1)
    args.func(args)

if __name__ == "__main__":
    main()
