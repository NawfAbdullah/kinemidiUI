**ADVANCED MUSIC ARRANGEMENT SYSTEM**
=====================================

This system extends XMusic with professional-grade music composition and audio production capabilities.

## NEW FEATURES

### 1. **Music Arrangement System** (`src/music_arranger.py`)

Automatically generates complementary musical layers from your generated melody:

- **Harmony Generator**: Creates harmonic accompaniment with various chord types
- **Bass Line Generator**: Generates bass lines in multiple styles (walking, chromatic, root, pulse)
- **Drum Pattern Generator**: Produces authentic drum patterns (pop, rock, jazz, funk, minimal)
- **Sustained Chord Pads**: Adds orchestral string/pad textures

#### Available Arrangement Styles:

- `balanced`: Melody with harmony, simple bass, and pop drums (default)
- `orchestral`: Full arrangement with string pads and complex accompaniment
- `minimal`: Sparse arrangement for ambient/experimental styles
- `full`: Maximum complexity with all layers and effects

#### Example Usage:

```python
from src.music_arranger import MusicArranger

arranger = MusicArranger()

# Create arrangement
arranger.arrange_music(
    melody_midi_path='melody.mid',
    output_path='arranged.mid',
    style='balanced',
    add_harmony=True,
    add_bass=True,
    add_drums=True,
    drum_pattern='pop_4_4',
    tempo=120
)
```

### 2. **Advanced Audio Mixing & Effects** (`src/audio_mixer.py`)

Professional-grade audio synthesis and effects processing:

- **Audio Mixer**: Combines multiple tracks with precise level control
- **Dynamic Range Compression**: Adds punch and consistency
- **Equalization**: 3-band EQ for frequency shaping
- **Reverb**: Spatial effects for depth and ambience
- **Polyphony Renderer**: High-quality multi-instrument synthesis

#### Instrument Types Supported:

- Piano: Rich harmonics with natural decay
- String: Violin/cello with vibrato and slow attack
- Brass: Bright with strong harmonics
- Pad: Smooth, sustained ambient sound
- Synth: Electronic sawtooth-based tone
- Bell: Metallic, inharmonic character

#### Enhanced Percussion:

- Kick drums: Frequency sweep synthesis
- Snare: Filtered noise with quick decay
- Hi-hats: Bright noise with fast envelope

#### Example Usage:

```python
from src.audio_mixer import enhance_arrangement_audio

# Convert arrangement MIDI to high-quality audio
enhance_arrangement_audio(
    midi_path='arranged.mid',
    output_path='final_music.wav',
    verbosity=True
)
```

### 3. **Complete Generation Pipeline** (`generate_complete.py`)

One-command solution that handles everything:

1. Generates melody MIDI from dance video
2. Creates full musical arrangement
3. Converts to high-quality audio with professional effects
4. Synchronizes audio with video length
5. Outputs production-ready WAV file

#### Usage:

```bash
# Basic usage
python generate_complete.py path/to/dance_video.mp4

# Advanced options
python generate_complete.py path/to/dance_video.mp4 \
    --arrangement-style orchestral \
    --drum-pattern funk \
    --tempo 128 \
    --temperature 1.5 \
    --advanced-audio \
    --sync-video
```

## COMMAND-LINE OPTIONS

### Video Input
- `video_path` (required): Path to dance video file

### Model Configuration
- `--model`: Checkpoint path (default: checkpoints/best_model.pt)
- `--config`: Config file (default: configs/default.yaml)
- `--output`: Output directory (default: outputs)

### Melody Generation
- `--temperature` (0.1-2.0): Randomness of generation (default: 1.2)
  - Lower = more consistent/conservative
  - Higher = more creative but potentially chaotic
- `--top-k`: Top-k filtering for diversity (default: 100)
- `--no-post-process`: Skip melody smoothing

### Arrangement
- `--arrangement-style`: {balanced, orchestral, minimal, full} (default: balanced)
- `--drum-pattern`: {pop_4_4, rock, jazz, funk, minimal} (default: pop_4_4)
- `--tempo`: BPM (default: 120)

### Audio Processing
- `--advanced-audio`: Use advanced synthesis (default: enabled)
- `--no-advanced-audio`: Use simple synthesis
- `--sync-video`: Match audio to video length (default: enabled)
- `--no-sync-video`: Don't sync to video

## OUTPUT FILES

Generated files in output directory:

```
outputs/
├── {timestamp}_melody.mid          # Generated melody only
├── {timestamp}_arranged.mid        # Full arrangement with harmony/bass/drums
├── {timestamp}_arranged.wav        # High-quality audio before sync
└── {timestamp}_final_synced.wav    # Final production-ready audio (if video-synced)
```

## STEP-BY-STEP WORKFLOW

### Quick Start (Automated Pipeline)

```bash
# Generate complete music in one command
python generate_complete.py dance_video.mp4 --arrangement-style balanced
```

### Manual Multi-Step Workflow

**Step 1: Generate Melody**
```bash
python generate.py dance_video.mp4 --export-audio melody.wav --no-listen
```

**Step 2: Create Arrangement**
```python
from src.music_arranger import MusicArranger
arranger = MusicArranger()
arranger.arrange_music('generated_music.mid', 'arranged.mid', style='balanced')
```

**Step 3: Convert to Audio**
```python
from src.audio_mixer import enhance_arrangement_audio
enhance_arrangement_audio('arranged.mid', 'final_music.wav')
```

## ARRANGEMENT STYLES EXPLAINED

### Balanced (Default)
- **Best for**: Most genres, general purpose
- **Components**: Melody + harmony + bass + pop drums
- **Character**: Clean, modern, radio-friendly
- **Use case**: Default choice for dance music accompaniment

### Orchestral
- **Best for**: Cinematic, epic, dramatic content
- **Components**: Full harmony, string pads, complex bass, detailed drums
- **Character**: Rich, textured, dramatic
- **Use case**: Dance videos with emotional narrative

### Minimal
- **Best for**: Ambient, experimental, intimate
- **Components**: Melody + sparse harmony + minimal drums
- **Character**: Spacious, atmospheric
- **Use case**: Contemporary, art-focused dance

### Full
- **Best for**: Maximum richness, production-heavy
- **Components**: All layers at maximum complexity and density
- **Character**: Dense, layered, professional
- **Use case**: High-energy dance, pop music

## DRUM PATTERNS EXPLAINED

#### Pop 4/4 (Default)
- Kicks: On beats 1, 3, and syncopated hits
- Snare: On beats 2, 4 (backbeat)
- Hi-hat: Steady sixteenth notes
- **Feel**: Modern pop/dance, groovy

#### Rock
- Kicks: Heavy emphasis, some syncopation
- Snare: Strong backbeat with occasional fills
- Hi-hat: Mix of closed and open hits
- **Feel**: Energetic, powerful, classic rock

#### Jazz
- Kicks: Syncopated, swing feel
- Snare: Relaxed, on and off-beat
- Hi-hat: Open hat swings
- **Feel**: Sophisticated, relaxed, swinging

#### Funk
- Kicks: Complex syncopation, frequent hits
- Snare: Coordinated with kick for pocket
- Hi-hat: Tight, percussive
- **Feel**: Groovy, rhythmic, danceable

#### Minimal
- Kicks: One per measure
- Snare: One per measure
- Hi-hat: Non-constant, atmospheric
- **Feel**: Sparse, experimental, ambient

## ADVANCED PARAMETERS

### Temperature (Melody Generation)

Controls randomness in melody generation:

```
0.1-0.3   → Very conservative, repetitive
0.5-1.0   → Balanced, coherent
1.0-1.5   → Creative, expressive
1.5-2.0   → Very random, chaotic
```

**Recommendation**: Start with 1.2 (default), adjust based on results

### Top-K Filtering

Limits vocabulary diversity:

```
10-30    → Consistent patterns, less variety
50-100   → Balanced diversity (default: 100)
150+     → Maximum vocabulary usage
```

**Recommendation**: Keep between 50-150 for best results

### Tempo (BPM)

Standard tempos for different genres:

```
80-100   → Slow, relaxed, ambient
100-120  → Standard pop/dance (default: 120)
120-140  → Upbeat dance, house
140+     → Fast, energetic, funky
```

## MAKING OUTPUT SOUND MORE REAL

The system includes multiple techniques to make synthesized music sound professional:

### 1. **Harmonic Layering**
- Generates complementary harmony notes
- Creates chord progression structure
- Improves coherence

### 2. **Bass Foundation**
- Grounding bass line in multiple patterns
- Adds low-end energy
- Provides rhythmic anchor

### 3. **Percussion Rhythm**
- Authentic drum patterns
- Improves groove and feel
- Defines tempo and style

### 4. **Advanced Synthesis**
- Multiple instrument types (piano, strings, brass, etc.)
- Harmonic content (overtones, partials)
- Natural envelopes (ADSR)
- Vibrato and modulation
- Pitch variation for naturalism

### 5. **Effects Processing**
- **Compression**: Balances levels, adds punch
- **EQ**: Shapes tone, adds clarity
- **Reverb**: Creates space and ambience
- **Filtering**: Removes artifacts, polishes tone

### 6. **Polyphonic Rendering**
- Multiple voices playing simultaneously
- Independent instrument characteristics
- Proper level mixing

## TIPS FOR BEST RESULTS

### Melody Generation
1. Use `--temperature 1.2-1.5` for interesting but coherent melodies
2. Try `--top-k 80-120` for balanced variety
3. Post-processing helps smooth artifacts

### Arrangement
1. Start with `balanced` style, adjust based on content
2. Match `--tempo` to your dance video's energy
3. Try different `--drum-pattern` values to fit mood

### Audio Quality
1. Always use `--advanced-audio` for better results
2. Enable `--sync-video` to match video length perfectly
3. Check final WAV file - should sound full and layered

### Iteration
1. Generate multiple versions with different parameters
2. Compare arrangement styles
3. Find best combination for your content

## TROUBLESHOOTING

### Audio sounds metallic/synth-like
- Use advanced synthesis: `--advanced-audio`
- Increase reverb in effects
- Try different arrangement style

### Drums sound unnatural
- Try different `--drum-pattern`
- Ensure tempo matches video speed
- Use orchestral style for subtler drums

### Audio too quiet
- Check volume in synthesizer
- Verify effects aren't over-compressing
- Check final WAV normalization

### Audio out of sync with video
- Use `--sync-video` option (default)
- Check if video has variable frame rate
- Verify source video file integrity

## INTEGRATION WITH EXISTING CODE

The new modules integrate seamlessly with existing XMusic code:

```python
# Old way (still works)
from midi_player import MIDIAudioConverter
converter = MIDIAudioConverter()
converter.midi_to_audio_synthetic('input.mid', 'output.wav')

# New way (better quality)
from src.audio_mixer import enhance_arrangement_audio
enhance_arrangement_audio('input.mid', 'output.wav')

# Complete pipeline (all-in-one)
from generate_complete import CompleteGenerationPipeline
pipeline = CompleteGenerationPipeline()
results = pipeline.generate_complete_music('video.mp4')
```

## PERFORMANCE CONSIDERATIONS

### Generation Time
- Melody generation: 1-5 seconds (depends on video length)
- Arrangement creation: < 1 second
- Audio synthesis: 5-30 seconds (depends on output length and complexity)
- **Total**: ~10-40 seconds per video

### System Requirements
- CPU: Multi-core recommended for effects processing
- RAM: 2-4 GB (arrangement creation)
- Disk: ~100 MB per output

### Optimization Tips
1. Use `--no-advanced-audio` for faster processing (lower quality)
2. Use `minimal` arrangement style for faster audio generation
3. Disable `--sync-video` if not needed

## NEXT STEPS

1. **Try the complete pipeline**:
   ```bash
   python generate_complete.py your_video.mp4
   ```

2. **Experiment with different styles**:
   ```bash
   python generate_complete.py your_video.mp4 --arrangement-style orchestral
   python generate_complete.py your_video.mp4 --arrangement-style minimal
   ```

3. **Fine-tune parameters**:
   ```bash
   python generate_complete.py your_video.mp4 --temperature 1.5 --drum-pattern funk
   ```

4. **Use advanced audio**:
   ```bash
   python generate_complete.py your_video.mp4 --advanced-audio --sync-video
   ```

## EXAMPLES

### Electronic Dance Music
```bash
python generate_complete.py dance.mp4 \
    --arrangement-style balanced \
    --drum-pattern funk \
    --tempo 130 \
    --temperature 1.3
```

### Cinematic Performance
```bash
python generate_complete.py performance.mp4 \
    --arrangement-style orchestral \
    --drum-pattern minimal \
    --tempo 100 \
    --temperature 1.0
```

### Ambient/Contemporary
```bash
python generate_complete.py contemporary.mp4 \
    --arrangement-style minimal \
    --drum-pattern minimal \
    --tempo 90 \
    --temperature 0.8
```

---

**Created for XMusic Project**
Advanced Music Generation and Production System
