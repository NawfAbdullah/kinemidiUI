"""
Complete Music Generation Pipeline
Generates melody from dance, arranges it with harmony/bass/drums, 
and converts to high-quality audio with effects
"""

import argparse
import logging
from pathlib import Path
import sys
from src.inference import DanceToMusicInference, MusicPostprocessor
from src.music_arranger import MusicArranger
from src.audio_mixer import PolyphonyRenderer, enhance_arrangement_audio
from src.audio_video_utils import sync_audio_video_lengths
from midi_player import MIDIAudioConverter

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class CompleteGenerationPipeline:
    """
    Complete pipeline: Dance Video -> MIDI Melody -> Arranged MIDI -> High-Quality Audio
    """
    
    def __init__(self, model_path: str = 'checkpoints/best_model.pt',
                 config_path: str = 'configs/default.yaml'):
        self.model_path = model_path
        self.config_path = config_path
        self.inference_model = None
        self.arranger = MusicArranger()
        self.renderer = PolyphonyRenderer()
    
    def load_model(self):
        """Load inference model"""
        if self.inference_model is None:
            logger.info(f"Loading model from {self.model_path}")
            self.inference_model = DanceToMusicInference(
                self.model_path, self.config_path
            )
        return self.inference_model
    
    def generate_complete_music(self,
                               video_path: str,
                               output_dir: str = 'outputs',
                               arrangement_style: str = 'balanced',
                               drum_pattern: str = 'pop_4_4',
                               tempo: float = 120,
                               temperature: float = 1.2,
                               top_k: int = 100,
                               post_process: bool = True,
                               apply_advanced_audio: bool = True,
                               sync_with_video: bool = True,
                               add_background: bool = True,
                               background_style: str = 'default') -> dict:
        """
        Generate complete music from dance video.
        
        Args:
            video_path: Path to dance video
            output_dir: Directory for outputs
            arrangement_style: 'balanced', 'orchestral', 'minimal', 'full'
            drum_pattern: Drum pattern style
            tempo: BPM
            temperature: Sampling temperature (higher = more random)
            top_k: Top-k filtering
            post_process: Apply music post-processing
            apply_advanced_audio: Use advanced synthesis and effects
            sync_with_video: Synchronize audio with video length
            add_background: Add background synthesis layers
            background_style: 'default', 'minimal', 'full', 'cinematic'
            
        Returns:
            Dictionary with paths to generated files
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate unique output names
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        results = {
            'melody_midi': None,
            'arranged_midi': None,
            'arranged_audio': None,
            'final_audio': None,
            'video_synced': False
        }
        
        try:
            # Step 1: Generate melody MIDI from dance video
            logger.info("=" * 60)
            logger.info("STEP 1: Generating melody MIDI from dance video")
            logger.info("=" * 60)
            
            model = self.load_model()
            
            melody_midi_path = output_dir / f"{timestamp}_melody.mid"
            midi = model.generate_from_video(
                video_path,
                save_path=None,
                temperature=temperature,
                top_k=top_k
            )
            
            # Post-process melody
            if post_process:
                logger.info("Applying melody post-processing...")
                midi = MusicPostprocessor.apply_all(midi)
            
            midi.write(str(melody_midi_path))
            results['melody_midi'] = str(melody_midi_path)
            logger.info(f"✓ Melody MIDI saved: {melody_midi_path}")
            logger.info(f"  Duration: {midi.get_end_time():.2f}s")
            
            # Step 2: Create arrangement (melody + harmony + bass + drums)
            logger.info("\n" + "=" * 60)
            logger.info("STEP 2: Creating musical arrangement")
            logger.info("=" * 60)
            
            arranged_midi_path = output_dir / f"{timestamp}_arranged.mid"
            logger.info(f"Arrangement style: {arrangement_style}")
            logger.info(f"Drum pattern: {drum_pattern}")
            logger.info(f"Tempo: {tempo} BPM")
            
            success = self.arranger.arrange_music(
                str(melody_midi_path),
                str(arranged_midi_path),
                style=arrangement_style,
                add_harmony=True,
                add_bass=True,
                add_drums=True,
                drum_pattern=drum_pattern,
                tempo=tempo,
                verbosity=True
            )
            
            if not success:
                logger.error("Failed to create arrangement")
                return results
            
            results['arranged_midi'] = str(arranged_midi_path)
            
            # Step 3: Convert arranged MIDI to high-quality audio
            logger.info("\n" + "=" * 60)
            logger.info("STEP 3: Converting to high-quality audio")
            logger.info("=" * 60)
            
            if apply_advanced_audio:
                # Use advanced synthesis and effects
                logger.info("Using advanced synthesis with effects...")
                
                arranged_audio_path = output_dir / f"{timestamp}_arranged.wav"
                success = enhance_arrangement_audio(
                    str(arranged_midi_path),
                    str(arranged_audio_path),
                    verbosity=True,
                    add_background=add_background,
                    background_style=background_style
                )
                
                if not success:
                    logger.warning("Advanced audio conversion failed, trying alternative...")
                    apply_advanced_audio = False
            
            # Fallback: Simple synthetic conversion
            if not apply_advanced_audio:
                logger.info("Using standard WAV synthesis...")
                
                arranged_audio_path = output_dir / f"{timestamp}_arranged.wav"
                converter = MIDIAudioConverter()
                success = converter.midi_to_audio_synthetic(
                    str(arranged_midi_path),
                    str(arranged_audio_path)
                )
                
                if not success:
                    logger.error("Failed to convert MIDI to audio")
                    return results
            
            results['arranged_audio'] = str(arranged_audio_path)
            logger.info(f"✓ Audio converted: {arranged_audio_path}")
            
            # Step 4: Synchronize with video (if requested)
            if sync_with_video:
                logger.info("\n" + "=" * 60)
                logger.info("STEP 4: Synchronizing audio with video")
                logger.info("=" * 60)
                
                final_audio_path = output_dir / f"{timestamp}_final_synced.wav"
                
                try:
                    success = sync_audio_video_lengths(
                        video_path,
                        str(arranged_audio_path),
                        str(final_audio_path)
                    )
                    
                    if success:
                        results['final_audio'] = str(final_audio_path)
                        results['video_synced'] = True
                        logger.info(f"✓ Audio synchronized with video: {final_audio_path}")
                    else:
                        logger.warning("Sync failed, using arranged audio as final output")
                        results['final_audio'] = str(arranged_audio_path)
                        
                except Exception as e:
                    logger.warning(f"Sync failed: {e}, using arranged audio")
                    results['final_audio'] = str(arranged_audio_path)
            else:
                results['final_audio'] = str(arranged_audio_path)
            
            # Summary
            logger.info("\n" + "=" * 60)
            logger.info("GENERATION COMPLETE")
            logger.info("=" * 60)
            logger.info(f"✓ Melody: {results['melody_midi']}")
            logger.info(f"✓ Arrangement: {results['arranged_midi']}")
            logger.info(f"✓ Final Audio: {results['final_audio']}")
            
            return results
            
        except Exception as e:
            logger.error(f"Pipeline failed: {e}", exc_info=True)
            return results


def main():
    parser = argparse.ArgumentParser(
        description="Complete music generation pipeline: Dance -> MIDI -> Arrangement -> Audio"
    )
    
    parser.add_argument('video_path', type=str,
                       help='Path to dance video')
    parser.add_argument('--model', type=str, default='checkpoints/best_model.pt',
                       help='Path to model checkpoint')
    parser.add_argument('--config', type=str, default='configs/default.yaml',
                       help='Path to config file')
    parser.add_argument('--output', type=str, default='outputs',
                       help='Output directory')
    
    # Generation parameters
    parser.add_argument('--temperature', type=float, default=1.2,
                       help='Sampling temperature (0.1-2.0)')
    parser.add_argument('--top-k', type=int, default=100,
                       help='Top-k filtering')
    parser.add_argument('--no-post-process', action='store_true',
                       help='Skip melody post-processing')
    
    # Arrangement parameters
    parser.add_argument('--arrangement-style', type=str, default='balanced',
                       choices=['balanced', 'orchestral', 'minimal', 'full'],
                       help='Musical arrangement style')
    parser.add_argument('--drum-pattern', type=str, default='pop_4_4',
                       choices=['pop_4_4', 'rock', 'jazz', 'funk', 'minimal'],
                       help='Drum pattern style')
    parser.add_argument('--tempo', type=float, default=120,
                       help='Tempo in BPM')
    
    # Audio parameters
    parser.add_argument('--advanced-audio', action='store_true', default=True,
                       help='Use advanced synthesis and effects')
    parser.add_argument('--no-advanced-audio', dest='advanced_audio', action='store_false',
                       help='Use simple audio synthesis')
    parser.add_argument('--sync-video', action='store_true', default=True,
                       help='Sync audio length with video')
    parser.add_argument('--no-sync-video', dest='sync_video', action='store_false',
                       help='Do not sync with video')
    
    # Background synthesis parameters
    parser.add_argument('--background', action='store_true', default=True,
                       help='Add background synthesis layers')
    parser.add_argument('--no-background', dest='add_background', action='store_false',
                       help='Skip background synthesis')
    parser.add_argument('--background-style', type=str, default='default',
                       choices=['default', 'minimal', 'full', 'cinematic'],
                       help='Background synthesis style')
    
    args = parser.parse_args()
    
    # Create pipeline
    pipeline = CompleteGenerationPipeline(args.model, args.config)
    
    # Generate complete music
    results = pipeline.generate_complete_music(
        video_path=args.video_path,
        output_dir=args.output,
        arrangement_style=args.arrangement_style,
        drum_pattern=args.drum_pattern,
        tempo=args.tempo,
        temperature=args.temperature,
        top_k=args.top_k,
        post_process=not args.no_post_process,
        apply_advanced_audio=args.advanced_audio,
        sync_with_video=args.sync_video,
        add_background=args.add_background,
        background_style=args.background_style
    )
    
    # Print results
    if results['final_audio']:
        logger.info(f"\n✓ SUCCESS: Music generated to {results['final_audio']}")
        sys.exit(0)
    else:
        logger.error("\n✗ FAILED: Could not generate music")
        sys.exit(1)


if __name__ == '__main__':
    main()
