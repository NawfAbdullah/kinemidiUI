BACKGROUND SYNTHESIS SYSTEM
===========================

## OVERVIEW

The background synthesis system automatically generates complementary audio layers at low volume that blend with your main arrangement to create richer, more professional-sounding music output.

It creates multiple subtle background layers that add:
- Atmospheric depth
- Harmonic richness  
- Texture and movement
- Professional shimmer/ambience
- Subtle noise floor for naturalness

All at controlled low volume levels that enhance without overpowering the main mix.

---

## HOW IT WORKS

### Background Layers

The system can generate multiple complementary layers:

1. **Ambient Pad**
   - Creates sustained background texture
   - Styles: warm, bright, dark, ethereal
   - Volume: 8-15% of mix
   - Purpose: Atmospheric foundation

2. **Drone**
   - Simple sustained tone at low frequencies
   - Customizable pitch
   - Volume: 8-12% of mix
   - Purpose: Harmonic grounding

3. **Textural Layer**
   - Various textures: shimmer, wind, water, granular
   - Volume: 10-12% of mix
   - Purpose: Movement and interest

4. **Harmonic Bed**
   - Sustaining chord underneath
   - Customizable root, quality
   - Volume: 6-10% of mix
   - Purpose: Harmonic support

5. **Noise Floor**
   - Very subtle background noise: white, pink, brown
   - Volume: 2-5% of mix  
   - Purpose: Natural ambience, hides digital artifacts

### Volume Balance

All background layers are mixed at **very low volume** (3-20% of main) so they:
- Support and enhance without overwhelming
- Add richness without muddiness
- Create professional production value
- Blend naturally with the main arrangement

---

## USAGE

### Automatic (Recommended)

The background synthesis is **enabled by default** in the complete pipeline:

```bash
# Automatically uses 'default' background style
python generate_complete.py your_video.mp4
```

### With Custom Background Style

Choose from 4 preset styles:

```bash
# Default: warm pad + shimmer texture + pink noise
python generate_complete.py your_video.mp4 --background-style default

# Minimal: just drone and subtle noise
python generate_complete.py your_video.mp4 --background-style minimal

# Full: all available layers at various levels
python generate_complete.py your_video.mp4 --background-style full

# Cinematic: ethereal pad, drone, harmonic bed for epic sound
python generate_complete.py your_video.mp4 --background-style cinematic
```

### Disable Background Synthesis

If you want the output without background layers:

```bash
python generate_complete.py your_video.mp4 --no-background
```

### Programmatic Use

In Python:

```python
from src.background_synthesis import BackgroundLayerMixer, enhance_final_audio
import numpy as np

# Method 1: Quick enhancement
audio_array = np.array([...])  # Your audio
enhanced = enhance_final_audio(audio_array, background_style='default')

# Method 2: Custom configuration
mixer = BackgroundLayerMixer()
config = {
    'ambient_pad': {'style': 'warm', 'volume': 0.12},
    'texture': {'type': 'shimmer', 'volume': 0.08},
    'noise_floor': {'color': 'pink', 'volume': 0.03}
}
enhanced = mixer.enhance_with_background(audio_array, config)

# Method 3: Add to existing WAV file
mixer.add_background_to_file('input.wav', 'output.wav')
```

---

## BACKGROUND STYLES

### 1. Default (Recommended)

**Mixing Formula**:
- Warm ambient pad (12% volume)
- Shimmer texture (8% volume)
- Pink noise floor (3% volume)

**Use Case**: Most general purposes, pop, dance, contemporary

**Sound Character**: Warm, clear, professional, with atmospheric depth

**Example**:
```bash
python generate_complete.py video.mp4 --background-style default
```

### 2. Minimal

**Mixing Formula**:
- Drone pad (8% volume)
- Pink noise floor (2% volume)

**Use Case**: Ambient, experimental, minimal styles, intimate content

**Sound Character**: Spacious, clean, understated, supportive

**Example**:
```bash
python generate_complete.py video.mp4 --background-style minimal
```

### 3. Full

**Mixing Formula**:
- Warm ambient pad (15% volume)
- Drone tone (12% volume)
- Shimmer texture (10% volume)
- Harmonic bed/chord pad (8% volume)
- Pink noise floor (4% volume)

**Use Case**: Full production sound, orchestral, cinematic, dense

**Sound Character**: Lush, rich, complex, professional, enveloping

**Example**:
```bash
python generate_complete.py video.mp4 --background-style full
```

### 4. Cinematic

**Mixing Formula**:
- Ethereal ambient pad (15% volume)
- Deep drone (10% volume)
- Harmonic bed (10% volume)
- Pink noise floor (3% volume)

**Use Case**: Cinematic, epic, dramatic, orchestral, emotional

**Sound Character**: Ethereal, grand, emotional, deeply atmospheric

**Example**:
```bash
python generate_complete.py video.mp4 --background-style cinematic
```

---

## AUDIO LAYER TYPES EXPLAINED

### Ambient Pads

Four different pad styles:

**Warm Pad**
- Low frequencies (55Hz, 82Hz, 110Hz)
- Slow 0.1Hz modulation
- Perfect for: General use, warmth, grounding

**Bright Pad**
- Mid-range frequencies (110-440Hz)
- Multiple harmonics
- 0.3Hz tremolo
- Perfect for: Clarity, presence, uplift

**Dark Pad**
- Very low frequencies (27Hz, 41Hz, 55Hz)
- Slow 0.05Hz modulation
- Perfect for: Depth, power, weight

**Ethereal Pad**
- High frequencies (262-523Hz)
- Floating modulation
- Added subtle noise
- Perfect for: Spaciousness, dreams, floating

### Textures

**Shimmer**
- High-frequency filtered noise
- Multiple resonant peaks
- Fast, sparkly character
- Perfect for: Magic, light, energy

**Wind**
- Band-passed noise (500-4000Hz)
- Amplitude modulation
- Breathy, flowing quality
- Perfect for: Movement, flow, journey

**Water**
- Low band-pass (100-2000Hz)
- With low-frequency tone
- Echo-like delay
- Perfect for: Fluidity, clarity, cleansing

**Granular**
- Bursts of short noise
- Envelope-shaped grains
- Textured, crystalline
- Perfect for: Texture, interest, uniqueness

### Noise Floors

**White Noise**
- Equal energy across spectrum
- Bright, hissy
- Perfect for: Digital clarity

**Pink Noise**
- 1/f spectrum (treble roll-off)
- Natural, smooth
- Perfect for: Professional sound

**Brown Noise**
- 1/f² spectrum (heavy treble roll-off)
- Deep, rumbly
- Perfect for: Warmth, depth

---

## SOUND CHARACTERISTICS

### Without Background Synthesis
```
Pure arrangement output:
- Melody, harmony, bass, drums only
- Clean and focused
- Can sound thin or synthetic
- Less professional/polished
- Quieter overall
```

### With Default Background Synthesis
```
Enhanced with layers:
- Main mix + subtle pads + texture + noise
- Warm, rich, full
- Professional and polished
- More depth and movement
- Fuller, better balanced volume
```

---

## CUSTOMIZATION

### Create Custom Configuration

```python
from src.background_synthesis import BackgroundLayerMixer

mixer = BackgroundLayerMixer(sample_rate=44100)

# Define custom layers
custom_config = {
    'ambient_pad': {
        'style': 'ethereal',      # warm, bright, dark, ethereal
        'volume': 0.15            # 0.0-0.3
    },
    'drone': {
        'pitch': 41,              # MIDI note (27-110)
        'volume': 0.12            # 0.0-0.3
    },
    'texture': {
        'type': 'shimmer',        # shimmer, wind, water, granular
        'volume': 0.10            # 0.0-0.3
    },
    'harmonic_bed': {
        'root_pitch': 36,         # MIDI note (24-60)
        'volume': 0.08            # 0.0-0.2
    },
    'noise_floor': {
        'color': 'pink',          # white, pink, brown
        'volume': 0.03            # 0.0-0.1
    }
}

# Apply to audio
enhanced = mixer.enhance_with_background(audio, custom_config)
```

### Layer Removal

Remove unwanted layers by omitting them:

```python
# Only add ambient pad and noise
config = {
    'ambient_pad': {'style': 'warm', 'volume': 0.15},
    'noise_floor': {'color': 'pink', 'volume': 0.03}
}

enhanced = mixer.enhance_with_background(audio, config)
```

---

## BEST PRACTICES

### Volume Levels

Keep background layers subtle:

```
Main mix:          100% (reference level)
Ambient pad:       8-15% (depends on style)
Drone:             8-12%
Texture:           8-12%
Harmonic bed:      6-10%
Noise floor:       2-5% (very subtle)
```

Guidelines:
- Don't let backgrounds overpower main mix
- You should hear the arrangement clearly
- Backgrounds should enhance, not dominate
- Lower volumes = subtler, more professional
- Higher volumes = more obvious, more atmospheric

### Choosing Styles

**For Pop/Dance/Contemporary**:
→ Use: `default` style
→ Rationale: Balanced blend of warmth and shimmer

**For Cinematic/Epic/Orchestral**:
→ Use: `cinematic` style
→ Rationale: Ethereal pad + harmonic support creates grandeur

**For Ambient/Minimalist**:
→ Use: `minimal` style
→ Rationale: Sparse, doesn't compete with simplicity

**For Maximum Richness**:
→ Use: `full` style
→ Rationale: All layers create lush, dense sound

**For Clean, Minimal Background**:
→ Use: `--no-background` flag
→ Rationale: Pure arrangement without additions

### Genre-Specific Tips

**Electronic/EDM**:
```bash
python generate_complete.py video.mp4 \
    --background-style full \
    --arrangement-style full
# Creates dense, professional electronic sound
```

**Classical/Orchestral**:
```bash
python generate_complete.py video.mp4 \
    --background-style cinematic \
    --arrangement-style orchestral
# Creates grand, epic orchestral feel
```

**Jazz/Sophisticated**:
```bash
python generate_complete.py video.mp4 \
    --background-style default \
    --arrangement-style orchestral
# Creates warm, smooth, classy sound
```

**Ambient/Experimental**:
```bash
python generate_complete.py video.mp4 \
    --background-style minimal \
    --arrangement-style minimal
# Creates spacious, subtle, artistic feel
```

---

## TECHNICAL DETAILS

### Signal Processing

**Pad Generation**:
- Multiple sine waves at harmonic frequencies
- Slow LFO (Low Frequency Oscillation) modulation
- Fade in/out at boundaries
- Normalize to prevent clipping

**Texture Generation**:
- White noise as base
- Frequency filtering (high-pass, band-pass, etc.)
- Amplitude modulation for movement
- Envelope shaping for musicality

**Mixing**:
- Normalize each layer independently
- Mix layers at specified volumes
- Final normalization to prevent clipping
- Preserve dynamics

### Frequency Content

**Warm Pad**: 55-110Hz (sub-bass to low midrange)
**Bright Pad**: 110-440Hz (midrange)
**Dark Pad**: 27-55Hz (deep sub-bass)
**Ethereal Pad**: 262-523Hz (mid to high midrange)
**Shimmer**: 2000-12000Hz (high frequencies)
**Wind**: 500-4000Hz (midrange)
**Water**: 100-2000Hz (low-mid to mid)

---

## PERFORMANCE IMPACT

**Time Added**:
- Default style: +2-3 seconds
- Minimal style: +1-2 seconds
- Full style: +3-5 seconds
- Cinematic style: +3-4 seconds

**Recommendation**:
- Use default in most cases (fast enough)
- Use minimal for speed-critical scenarios
- Background computation is parallel-friendly

---

## EXAMPLES

### Example 1: Professional Pop Production

```bash
python generate_complete.py dance_pop.mp4 \
    --arrangement-style balanced \
    --background-style default \
    --drum-pattern pop_4_4 \
    --tempo 125
```

**Result**:
- Clean arrangement (melody, harmony, bass, drums)
- Warm atmospheric pad
- Shimmer texture for brightness
- Subtle pink noise for naturalness
- Professional, radio-friendly sound

### Example 2: Cinematic/Epic

```bash
python generate_complete.py epic_performance.mp4 \
    --arrangement-style orchestral \
    --background-style cinematic \
    --drum-pattern minimal \
    --tempo 95
```

**Result**:
- Full orchestral arrangement
- Ethereal ambient pad for grandeur
- Deep drone for foundation
- Harmonic bed for support
- Cinematic, emotional, epic sound

### Example 3: Minimal/Ambient

```bash
python generate_complete.py contemporary.mp4 \
    --arrangement-style minimal \
    --background-style minimal \
    --drum-pattern minimal \
    --no-background
```

**Result**:
- Sparse arrangement (melody + minimal drums)
- No background synthesis
- Clean, spacious, artistic
- Contemporary, experimental feel

### Example 4: Electronic Dance

```bash
python generate_complete.py edm_video.mp4 \
    --arrangement-style full \
    --background-style full \
    --drum-pattern funk \
    --tempo 135
```

**Result**:
- Dense full arrangement
- Multiple background layers
- All layers at high density
- Rich, professional, dance music feel

---

## TROUBLESHOOTING

**Issue**: Background sounds too loud
→ Solution: Use `minimal` style instead of `full`
→ Solution: Use `--no-background` if you want silence

**Issue**: Background sounds too quiet/not noticeable
→ Solution: Use `full` or `cinematic` style
→ Solution: This is intentional - they enhance subtly

**Issue**: Output sounds hollow/thin
→(Likely main mix issue, not background)
→ Solution: Check arrangement-style, ensure features are generating

**Issue**: Processing is slow
→ Solution: Use `minimal` background style
→ Solution: Use `--no-background` to skip entirely

**Issue**: Background doesn't match music style
→ Solution: Match background-style to arrangement-style

---

## FURTHER READING

For more on the overall system:
→ See: ARRANGEMENT_README.md
→ See: IMPLEMENTATION_SUMMARY.md

For audio processing details:
→ See: src/audio_mixer.py (main effects)
→ See: src/background_synthesis.py (layer generation)

---

**Part of XMusic Advanced Music Arrangement System**
Makes synthesized music sound rich, warm, and professional.
