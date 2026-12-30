"""Batch generator for creating multiple dark YouTube videos."""

from main import ScriptGenerator, AudioProducer, VisualGenerator, VideoAssembler, MetadataGenerator


class BatchGenerator:
    """Generates multiple videos in batch for channel scaling."""
    
    def __init__(self):
        self.script_gen = ScriptGenerator()
        self.audio_prod = AudioProducer()
        self.visual_gen = VisualGenerator()
        self.video_assembler = VideoAssembler()
        self.meta_gen = MetadataGenerator()
    
    def generate(self, niche: str, count: int, duration: int = 8):
        """Generate multiple videos for the specified niche."""
        import os
        import time
        
        os.makedirs("output", exist_ok=True)
        
        print(f"🔢 Generating {count} videos for niche: {niche}")
        print("=" * 50)
        
        # Get topics for this niche
        from main import MOCK_TOPICS
        topics = MOCK_TOPICS.get(niche, MOCK_TOPICS["true_crime"])
        
        for i in range(min(count, len(topics))):
            topic = topics[i]
            print(f"[{i+1}/{min(count, len(topics))}] Generating video: {topic}")
            
            try:
                # Step 1: Generate script
                print("   [1/5] Generating script...")
                script = self.script_gen.generate(topic, "cinematic", duration)
                
                # Step 2: Generate voiceover
                print("   [2/5] Generating voiceover...")
                audio_file = self.audio_prod.generate(script['narration'], "male")
                
                # Step 3: Generate visuals
                print("   [3/5] Generating visual scenes...")
                visuals = self.visual_gen.generate(script['sections'], "cinematic")
                
                # Step 4: Assemble video
                print("   [4/5] Assembling video...")
                video_file = self.video_assembler.assemble(visuals, audio_file, script)
                
                # Step 5: Generate metadata
                print("   [5/5] Generating metadata...")
                metadata = self.meta_gen.generate(script, "cinematic")
                
                print("   ✅ Video #" + str(i+1) + " complete: " + metadata['title'])
                
                # Small delay
                time.sleep(0.5)
                
            except Exception as e:
                print("   ❌ Error: " + str(e))
                continue
        
        print("\n" + "=" * 50)
        print("✅ Batch generation complete!")

