"""
Quick-Start Examples for Advanced Music Arrangement System
Shows practical ways to use the new music generation and arrangement features
"""

import logging
from pathlib import Path
from src.music_arranger import MusicArranger, create_arrangement, add_drums_to_midi, add_harmony_to_midi
from src.audio_mixer import enhance_arrangement_audio
from generate_complete import CompleteGenerationPipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ============================================================================
# EXAMPLE 1: Simple One-Command Generation
# ============================================================================

def example_1_simple_generation():
    """
    SIMPLEST APPROACH: Generate everything in one command
    Best for: When you just want quick results
    """
    print("\n" + "="*70)
    print("EXAMPLE 1: One-Command Complete Generation")
    print("="*70)
    
    # This is what you should use for simplicity
    import subprocess
    
    # Option A: Command line (simplest)
    print("\nOption A - Command Line (recommended for most users):")
    print("""
    python generate_complete.py path/to/your/dance_video.mp4
    """)
    
    # Option B: Python code
    print("\nOption B - Python Code:")
    print("""
    from generate_complete import CompleteGenerationPipeline
    
    pipeline = CompleteGenerationPipeline()
    results = pipeline.generate_complete_music('dance_video.mp4')
    print(f"Final audio: {results['final_audio']}")
    """)


# ============================================================================
# EXAMPLE 2: Manual Step-by-Step Arrangement
# ============================================================================

def example_2_manual_arrangement(melody_midi_path: str):
    """
    MANUAL APPROACH: Control each step
    Best for: Fine-tuning and customization
    """
    print("\n" + "="*70)
    print("EXAMPLE 2: Manual Multi-Step Arrangement")
    print("="*70)
    
    try:
        # Create output directory
        output_dir = Path('outputs/manual_arrangement')
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Step 1: Create arrangement with specific style
        print("\nStep 1: Creating arrangement...")
        arranger = MusicArranger()
        
        arranged_path = output_dir / 'my_arrangement.mid'
        arranger.arrange_music(
            melody_midi_path,
            str(arranged_path),
            style='balanced',           # Can be: balanced, orchestral, minimal, full
            add_harmony=True,
            add_bass=True,
            add_drums=True,
            drum_pattern='pop_4_4',    # Can be: pop_4_4, rock, jazz, funk, minimal
            tempo=120,
            verbosity=True
        )
        
        # Step 2: Convert to high-quality audio
        print("\nStep 2: Converting to audio with effects...")
        audio_path = output_dir / 'my_music.wav'
        enhance_arrangement_audio(str(arranged_path), str(audio_path), verbosity=True)
        
        print(f"\n✓ Complete! Your music is in: {audio_path}")
        
    except Exception as e:
        print(f"✗ Error: {e}")


# ============================================================================
# EXAMPLE 3: Adding Drums to Existing MIDI
# ============================================================================

def example_3_add_drums(midi_path: str):
    """
    ADDING DRUMS: Take any MIDI and add drum patterns
    Best for: Enhancing existing music files
    """
    print("\n" + "="*70)
    print("EXAMPLE 3: Adding Drums to Existing MIDI")
    print("="*70)
    
    try:
        output_dir = Path('outputs/drums_added')
        output_dir.mkdir(parents=True, exist_ok=True)
        
        output_path = output_dir / 'with_drums.mid'
        
        print("\nAdding drums to your MIDI...")
        success = add_drums_to_midi(midi_path, str(output_path), tempo=120)
        
        if success:
            print(f"✓ Drums added! Output: {output_path}")
        else:
            print("✗ Failed to add drums")
            
    except Exception as e:
        print(f"✗ Error: {e}")


# ============================================================================
# EXAMPLE 4: Adding Harmony to Existing MIDI
# ============================================================================

def example_4_add_harmony(midi_path: str):
    """
    ADDING HARMONY: Add harmonic accompaniment
    Best for: Creating fuller sound from simple melody
    """
    print("\n" + "="*70)
    print("EXAMPLE 4: Adding Harmony to Existing MIDI")
    print("="*70)
    
    try:
        output_dir = Path('outputs/harmony_added')
        output_dir.mkdir(parents=True, exist_ok=True)
        
        output_path = output_dir / 'with_harmony.mid'
        
        print("\nAdding harmony to your MIDI...")
        success = add_harmony_to_midi(midi_path, str(output_path), density=0.7)
        
        if success:
            print(f"✓ Harmony added! Output: {output_path}")
        else:
            print("✗ Failed to add harmony")
            
    except Exception as e:
        print(f"✗ Error: {e}")


# ============================================================================
# EXAMPLE 5: Style Comparison
# ============================================================================

def example_5_compare_styles(melody_midi_path: str):
    """
    STYLE COMPARISON: Generate multiple styles to compare
    Best for: Finding the style that works best for your content
    """
    print("\n" + "="*70)
    print("EXAMPLE 5: Comparing Different Arrangement Styles")
    print("="*70)
    
    try:
        output_dir = Path('outputs/style_comparison')
        output_dir.mkdir(parents=True, exist_ok=True)
        
        arranger = MusicArranger()
        styles = ['balanced', 'orchestral', 'minimal', 'full']
        
        for style in styles:
            print(f"\nGenerating {style} arrangement...")
            
            arranged_path = output_dir / f'{style}_arranged.mid'
            arranger.arrange_music(
                melody_midi_path,
                str(arranged_path),
                style=style,
                tempo=120
            )
            
            # Also convert to audio
            audio_path = output_dir / f'{style}_arranged.wav'
            enhance_arrangement_audio(str(arranged_path), str(audio_path), verbosity=False)
            
            print(f"  ✓ {style}: {audio_path}")
        
        print(f"\n✓ All styles generated in: {output_dir}")
        print("Compare the different WAV files to find your preferred style!")
        
    except Exception as e:
        print(f"✗ Error: {e}")


# ============================================================================
# EXAMPLE 6: Drum Pattern Comparison
# ============================================================================

def example_6_compare_drum_patterns(melody_midi_path: str):
    """
    DRUM PATTERNS: Try different drum patterns
    Best for: Finding the right rhythm for your music
    """
    print("\n" + "="*70)
    print("EXAMPLE 6: Comparing Different Drum Patterns")
    print("="*70)
    
    try:
        output_dir = Path('outputs/drum_comparison')
        output_dir.mkdir(parents=True, exist_ok=True)
        
        arranger = MusicArranger()
        patterns = ['pop_4_4', 'rock', 'jazz', 'funk', 'minimal']
        
        for pattern in patterns:
            print(f"\nGenerating {pattern} drum pattern...")
            
            arranged_path = output_dir / f'{pattern}_arranged.mid'
            arranger.arrange_music(
                melody_midi_path,
                str(arranged_path),
                style='balanced',
                drum_pattern=pattern,
                tempo=120
            )
            
            # Also convert to audio
            audio_path = output_dir / f'{pattern}_arranged.wav'
            enhance_arrangement_audio(str(arranged_path), str(audio_path), verbosity=False)
            
            print(f"  ✓ {pattern}: {audio_path}")
        
        print(f"\n✓ All drum patterns generated in: {output_dir}")
        print("Listen to each to find the best groove!")
        
    except Exception as e:
        print(f"✗ Error: {e}")


# ============================================================================
# EXAMPLE 7: High-Quality Audio Production
# ============================================================================

def example_7_professional_audio(melody_midi_path: str):
    """
    PROFESSIONAL AUDIO: Maximum quality with all effects
    Best for: Finalizing music for production/release
    """
    print("\n" + "="*70)
    print("EXAMPLE 7: Professional Audio Production")
    print("="*70)
    
    try:
        output_dir = Path('outputs/professional')
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Create rich orchestral arrangement
        print("\nStep 1: Creating orchestral arrangement...")
        arranger = MusicArranger()
        arranged_path = output_dir / 'orchestral_arrangement.mid'
        
        arranger.arrange_music(
            melody_midi_path,
            str(arranged_path),
            style='orchestral',        # Full, rich sound
            drum_pattern='rock',       # Powerful drums
            tempo=120
        )
        
        # Convert with advanced effects
        print("\nStep 2: Professional audio synthesis with effects...")
        audio_path = output_dir / 'professional_production.wav'
        enhance_arrangement_audio(str(arranged_path), str(audio_path), verbosity=True)
        
        print(f"\n✓ Professional production complete: {audio_path}")
        print("This file has:")
        print("  - Full orchestral arrangement")
        print("  - Advanced synthesis (piano, strings, brass, pads)")
        print("  - Dynamic compression for consistent levels")
        print("  - EQ for frequency shaping and clarity")
        print("  - Reverb for spaciousness and professionalism")
        print("  - Proper mastering and normalization")
        
    except Exception as e:
        print(f"✗ Error: {e}")


# ============================================================================
# EXAMPLE 8: Real-Time Video Integration
# ============================================================================

def example_8_video_integration(video_path: str):
    """
    VIDEO INTEGRATION: Complete pipeline with video sync
    Best for: Final output ready for video editing software
    """
    print("\n" + "="*70)
    print("EXAMPLE 8: Complete Video Integration")
    print("="*70)
    
    try:
        pipeline = CompleteGenerationPipeline()
        
        print(f"\nGenerating music for: {video_path}")
        
        results = pipeline.generate_complete_music(
            video_path=video_path,
            output_dir='outputs/video_integration',
            arrangement_style='balanced',
            drum_pattern='pop_4_4',
            tempo=120,
            temperature=1.2,
            top_k=100,
            post_process=True,
            apply_advanced_audio=True,
            sync_with_video=True          # ← Syncs audio length to video!
        )
        
        print("\n✓ Generation complete!")
        print(f"  Melody: {results['melody_midi']}")
        print(f"  Arrangement: {results['arranged_midi']}")
        print(f"  Final Audio (synced to video): {results['final_audio']}")
        print("\nThe audio length now matches your video perfectly!")
        
    except Exception as e:
        print(f"✗ Error: {e}")


# ============================================================================
# EXAMPLE 9: Batch Processing Multiple Videos
# ============================================================================

def example_9_batch_processing(video_dir: str):
    """
    BATCH PROCESSING: Process multiple videos
    Best for: Creating music for video collections
    """
    print("\n" + "="*70)
    print("EXAMPLE 9: Batch Processing Multiple Videos")
    print("="*70)
    
    try:
        from pathlib import Path
        
        pipeline = CompleteGenerationPipeline()
        video_dir = Path(video_dir)
        
        # Find all video files
        video_patterns = ['*.mp4', '*.avi', '*.mov', '*.mkv']
        video_files = []
        for pattern in video_patterns:
            video_files.extend(video_dir.glob(pattern))
        
        if not video_files:
            print(f"No video files found in {video_dir}")
            return
        
        print(f"\nFound {len(video_files)} videos")
        
        # Process each video
        for i, video_path in enumerate(video_files, 1):
            print(f"\n[{i}/{len(video_files)}] Processing: {video_path.name}")
            
            try:
                results = pipeline.generate_complete_music(
                    video_path=str(video_path),
                    output_dir='outputs/batch_processed',
                    arrangement_style='balanced'
                )
                
                if results['final_audio']:
                    print(f"  ✓ Success: {results['final_audio']}")
                else:
                    print(f"  ✗ Failed")
                    
            except Exception as e:
                print(f"  ✗ Error: {e}")
        
        print("\n✓ Batch processing complete!")
        
    except Exception as e:
        print(f"✗ Error: {e}")


# ============================================================================
# EXAMPLE 10: Custom Arrangement Workflow
# ============================================================================

def example_10_custom_workflow(melody_midi_path: str):
    """
    CUSTOM WORKFLOW: Fine-grained control over arrangement
    Best for: Advanced users who want complete control
    """
    print("\n" + "="*70)
    print("EXAMPLE 10: Custom Arrangement Workflow")
    print("="*70)
    
    try:
        import pretty_midi
        
        output_dir = Path('outputs/custom')
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Load melody
        print("\nLoading melody...")
        melody_midi = pretty_midi.PrettyMIDI(melody_midi_path)
        
        # Create custom arrangement
        arranger = MusicArranger()
        
        print("Generating custom layer 1: Jazz harmonies...")
        harmony1 = arranger.harmony_gen.generate_harmony_from_melody(
            melody_midi,
            chord_type='major7',
            density=0.8
        )
        
        print("Generating custom layer 2: Walking bass...")
        bass = arranger.bass_gen.generate_bass_line(
            melody_midi,
            style='walking',
            note_duration=0.5
        )
        
        print("Generating custom layer 3: Funk drums...")
        drums = arranger.drum_gen.generate_drum_pattern(
            melody_midi,
            pattern_style='funk',
            tempo=120
        )
        
        # Combine all layers
        print("Combining all layers...")
        custom_midi = pretty_midi.PrettyMIDI(initial_tempo=120)
        
        # Add original melody
        for instrument in melody_midi.instruments:
            custom_midi.instruments.append(instrument)
        
        # Add custom layers
        custom_midi.instruments.extend([harmony1, bass, drums])
        
        # Save and convert
        arranged_path = output_dir / 'custom_arrangement.mid'
        custom_midi.write(str(arranged_path))
        
        audio_path = output_dir / 'custom_arrangement.wav'
        enhance_arrangement_audio(str(arranged_path), str(audio_path))
        
        print(f"\n✓ Custom arrangement complete: {audio_path}")
        
    except Exception as e:
        print(f"✗ Error: {e}")


# ============================================================================
# MAIN MENU
# ============================================================================

def main():
    print("\n")
    print("╔" + "="*68 + "╗")
    print("║" + " "*15 + "MUSIC ARRANGEMENT SYSTEM - QUICK START" + " "*15 + "║")
    print("╚" + "="*68 + "╝")
    
    print("""
This script demonstrates 10 different ways to use the music arrangement system.

Choose an example to run:

  1. Simple One-Command Generation (RECOMMENDED FOR FIRST-TIME USERS)
  2. Manual Multi-Step Arrangement
  3. Add Drums to Existing MIDI
  4. Add Harmony to Existing MIDI
  5. Compare Different Arrangement Styles
  6. Compare Different Drum Patterns
  7. Professional Audio Production
  8. Complete Video Integration
  9. Batch Process Multiple Videos
  10. Custom Arrangement Workflow

Note: Examples 2-10 require a MIDI file input.
Use example 1 or generate_complete.py for complete video-to-music pipeline.
    """)
    
    # For demonstration, show example code
    print("\n" + "="*70)
    print("QUICK START - Copy and Run This:")
    print("="*70)
    
    print("""
# Generate complete music from a dance video in ONE command:
python generate_complete.py your_dance_video.mp4

# For maximum quality:
python generate_complete.py your_dance_video.mp4 \\
    --arrangement-style orchestral \\
    --drum-pattern rock \\
    --advanced-audio \\
    --sync-video
    """)
    
    print("\n" + "="*70)
    print("COMMON USE CASES")
    print("="*70)
    
    print("""
🎵 Pop Dance Video:
  python generate_complete.py video.mp4 --arrangement-style balanced --tempo 125

🎬 Cinematic Performance:
  python generate_complete.py video.mp4 --arrangement-style orchestral --tempo 100

🔊 Electronic/Experimental:
  python generate_complete.py video.mp4 --arrangement-style full --drum-pattern funk

🌙 Ambient/Contemporary:
  python generate_complete.py video.mp4 --arrangement-style minimal --tempo 90

For more examples, see ARRANGEMENT_README.md
    """)


if __name__ == '__main__':
    main()
    
    # Uncomment to run specific examples:
    # example_1_simple_generation()
    # example_2_manual_arrangement('melody.mid')
    # example_5_compare_styles('melody.mid')
    # example_7_professional_audio('melody.mid')
    # example_8_video_integration('video.mp4')
