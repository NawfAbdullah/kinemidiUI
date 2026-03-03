"""
Advanced Audio Mixing and Effects Processing
Combines and refines multi-instrument audio synthesis
"""

import numpy as np
from typing import Optional, List, Tuple
import logging
from scipy import signal
from scipy.io import wavfile

logger = logging.getLogger(__name__)


class AudioMixer:
    """Mix multiple audio tracks with proper levels and effects"""
    
    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
    
    def mix_tracks(self,
                   audio_tracks: List[np.ndarray],
                   mix_levels: Optional[List[float]] = None,
                   normalize: bool = True) -> np.ndarray:
        """
        Mix multiple audio tracks.
        
        Args:
            audio_tracks: List of audio arrays (mono or stereo)
            mix_levels: Gain for each track (default: equal)
            normalize: Normalize output to prevent clipping
            
        Returns:
            Mixed audio array
        """
        if not audio_tracks:
            return np.array([], dtype=np.float32)
        
        # Normalize track lengths
        max_length = max(len(track) for track in audio_tracks)
        normalized_tracks = []
        
        for track in audio_tracks:
            if len(track) < max_length:
                # Pad with zeros
                padded = np.zeros(max_length, dtype=np.float32)
                padded[:len(track)] = track
                normalized_tracks.append(padded)
            else:
                normalized_tracks.append(track[:max_length].astype(np.float32))
        
        # Apply mix levels
        if mix_levels is None:
            mix_levels = [1.0 / len(normalized_tracks)] * len(normalized_tracks)
        
        # Sum all tracks
        mixed = np.zeros(max_length, dtype=np.float32)
        for track, level in zip(normalized_tracks, mix_levels):
            mixed += track * level
        
        # Normalize if needed
        if normalize:
            max_val = np.max(np.abs(mixed))
            if max_val > 0.01:
                mixed = mixed / max_val * 0.95
        
        return mixed
    
    def apply_effects(self, audio: np.ndarray,
                     reverb: bool = True,
                     reverb_level: float = 0.2,
                     compression: bool = True,
                     eq: bool = True) -> np.ndarray:
        """
        Apply audio effects for a more polished sound.
        
        Args:
            audio: Input audio
            reverb: Add reverb effect
            reverb_level: Reverb intensity (0.0-1.0)
            compression: Apply dynamic range compression
            eq: Apply equalization
            
        Returns:
            Processed audio
        """
        processed = audio.copy()
        
        # Apply compression
        if compression:
            processed = self._apply_compression(processed, threshold=-20, ratio=4)
        
        # Apply EQ
        if eq:
            processed = self._apply_eq(processed)
        
        # Apply reverb
        if reverb:
            processed = self._apply_reverb(processed, reverb_level)
        
        # Final normalization
        max_val = np.max(np.abs(processed))
        if max_val > 1.0:
            processed = processed / max_val * 0.95
        
        return processed
    
    def _apply_compression(self, audio: np.ndarray,
                          threshold: float = -20,
                          ratio: float = 4,
                          attack_ms: float = 10,
                          release_ms: float = 100) -> np.ndarray:
        """Apply dynamic range compression"""
        # Convert to dB
        eps = 1e-6
        audio_db = 20 * np.log10(np.abs(audio) + eps)
        
        # Identify samples above threshold
        mask = audio_db > threshold
        
        # Calculate attack and release times in samples
        attack_samples = int(attack_ms * self.sample_rate / 1000)
        release_samples = int(release_ms * self.sample_rate / 1000)
        
        # Apply compression
        compressed = audio.copy()
        
        for i in range(len(audio)):
            if mask[i]:
                # Gain reduction
                gain_reduction = (audio_db[i] - threshold) * (1 - 1/ratio)
                gain_linear = 10 ** (-gain_reduction / 20)
                compressed[i] *= gain_linear
        
        # Smooth transitions
        compressed = signal.medfilt(compressed, kernel_size=5)
        
        return compressed
    
    def _apply_eq(self, audio: np.ndarray) -> np.ndarray:
        """Apply subtle EQ for clarity"""
        # Simple 3-band EQ: low, mid, high
        
        # High-pass filter (reduce rumble below 80Hz)
        b, a = signal.butter(2, 80 / (self.sample_rate / 2), btype='high')
        audio = signal.filtfilt(b, a, audio)
        
        # Low-shelf boost (add bass around 100Hz)
        b, a = signal.butter(2, 150 / (self.sample_rate / 2), btype='low')
        low_band = signal.filtfilt(b, a, audio)
        audio = audio + 0.15 * low_band
        
        # High-shelf boost (add presence around 4kHz)
        b, a = signal.butter(2, 4000 / (self.sample_rate / 2), btype='high')
        high_band = signal.filtfilt(b, a, audio)
        audio = audio + 0.1 * high_band
        
        return audio
    
    def _apply_reverb(self, audio: np.ndarray, level: float = 0.2) -> np.ndarray:
        """Apply simple reverb using delay lines"""
        # Multiple delayed copies with decreasing amplitude
        delays = [0.05, 0.1, 0.15, 0.2]  # seconds
        damping = [0.6, 0.4, 0.25, 0.15]
        
        reverb = np.zeros_like(audio)
        
        for delay, damp in zip(delays, damping):
            delay_samples = int(delay * self.sample_rate)
            
            if delay_samples < len(audio):
                # Create delayed version
                delayed = np.zeros_like(audio)
                delayed[delay_samples:] = audio[:-delay_samples]
                
                # Add with damping
                reverb += delayed * damp
        
        # Mix with original
        processed = audio + reverb * level
        
        # Normalize
        max_val = np.max(np.abs(processed))
        if max_val > 1.0:
            processed = processed / max_val
        
        return processed


class SynthesisEnhancer:
    """Enhance MIDI synthesis with richer timbres"""
    
    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
    
    def synthesize_note_enhanced(self,
                                pitch: int,
                                start: float,
                                end: float,
                                velocity: int = 100,
                                instrument_type: str = 'piano') -> Tuple[np.ndarray, Tuple[int, int]]:
        """
        Synthesize a single note with enhanced timbre.
        
        Args:
            pitch: MIDI pitch number
            start: Start time in seconds
            end: End time in seconds
            velocity: MIDI velocity (0-127)
            instrument_type: Type of instrument ('piano', 'string', 'brass', 'pad', 'synth')
            
        Returns:
            Tuple of (audio_samples, (start_sample, end_sample))
        """
        start_sample = int(start * self.sample_rate)
        end_sample = int(end * self.sample_rate)
        duration_samples = end_sample - start_sample
        
        if duration_samples <= 0:
            return np.array([], dtype=np.float32), (start_sample, end_sample)
        
        # Frequency
        frequency = 440 * (2 ** ((pitch - 69) / 12))
        
        # Amplitude from velocity
        amplitude = velocity / 127.0
        
        # Time array
        t = np.arange(duration_samples) / self.sample_rate
        
        # Get synthesis function based on instrument type
        synthesis_funcs = {
            'piano': self._synth_piano,
            'string': self._synth_string,
            'brass': self._synth_brass,
            'pad': self._synth_pad,
            'synth': self._synth_synth,
            'bell': self._synth_bell,
        }
        
        synth_func = synthesis_funcs.get(instrument_type, self._synth_piano)
        wave = synth_func(frequency, t, amplitude)
        
        # Apply envelope
        envelope = self._create_envelope(duration_samples, instrument_type)
        wave = wave * envelope
        
        return wave.astype(np.float32), (start_sample, end_sample)
    
    def _synth_piano(self, freq: float, t: np.ndarray, amp: float) -> np.ndarray:
        """Piano-like synthesis"""
        # Rich harmonic content
        wave = np.sin(2 * np.pi * freq * t) * amp
        wave += 0.4 * np.sin(2 * np.pi * freq * 2 * t) * amp
        wave += 0.2 * np.sin(2 * np.pi * freq * 3 * t) * amp
        wave += 0.1 * np.sin(2 * np.pi * freq * 4 * t) * amp
        
        # Slight randomness for naturalism
        wave += np.random.normal(0, 0.02 * amp, len(wave))
        
        return wave / 1.7  # Normalize
    
    def _synth_string(self, freq: float, t: np.ndarray, amp: float) -> np.ndarray:
        """String instrument synthesis"""
        # Bowed string with slow attack
        wave = np.sin(2 * np.pi * freq * t) * amp
        wave += 0.3 * np.sin(2 * np.pi * freq * 2 * t) * amp
        wave += 0.15 * np.sin(2 * np.pi * freq * 3 * t) * amp
        wave += 0.1 * np.sin(2 * np.pi * freq * 4 * t) * amp
        
        # Add subtle vibrato
        vibrato_depth = 0.03
        vibrato_rate = 5
        vibrato = np.sin(2 * np.pi * vibrato_rate * t) * vibrato_depth
        modulated_freq = freq * (1 + vibrato)
        vibrato_wave = 0.1 * amp * np.sin(2 * np.pi * modulated_freq * t)
        wave += vibrato_wave
        
        return wave / 1.65
    
    def _synth_brass(self, freq: float, t: np.ndarray, amp: float) -> np.ndarray:
        """Brass instrument synthesis"""
        # Brighter with strong harmonics
        wave = np.sin(2 * np.pi * freq * t) * amp
        wave += 0.7 * np.sin(2 * np.pi * freq * 2 * t) * amp
        wave += 0.5 * np.sin(2 * np.pi * freq * 3 * t) * amp
        wave += 0.3 * np.sin(2 * np.pi * freq * 4 * t) * amp
        wave += 0.15 * np.sin(2 * np.pi * freq * 5 * t) * amp
        
        # Add edge with square wave
        square = signal.square(2 * np.pi * freq * t)
        wave = 0.8 * wave + 0.2 * square * amp
        
        return wave / 2.25
    
    def _synth_pad(self, freq: float, t: np.ndarray, amp: float) -> np.ndarray:
        """Pad/ambient synthesis"""
        # Smooth, sustained tone
        wave = np.sin(2 * np.pi * freq * t) * amp
        wave += 0.5 * np.sin(2 * np.pi * freq * 2 * t) * amp
        wave += 0.3 * np.sin(2 * np.pi * freq * 3 * t) * amp
        
        # Slow modulation
        mod_rate = 0.5  # Very slow
        modulation = np.sin(2 * np.pi * mod_rate * t) * 0.05
        wave = wave * (1 + modulation)
        
        return wave / 1.8
    
    def _synth_synth(self, freq: float, t: np.ndarray, amp: float) -> np.ndarray:
        """Synth/electronic sound"""
        # Sawtooth wave approximation (bright)
        saw = signal.sawtooth(2 * np.pi * freq * t) * amp
        
        # Mix with sine for smoothness
        sine = np.sin(2 * np.pi * freq * t) * amp
        wave = 0.6 * saw + 0.4 * sine
        
        # Add harmonics
        wave += 0.2 * np.sin(2 * np.pi * freq * 3 * t) * amp
        
        return wave / 1.6
    
    def _synth_bell(self, freq: float, t: np.ndarray, amp: float) -> np.ndarray:
        """Bell/metallic synthesis"""
        # Inharmonic partials (characteristic of bells)
        wave = np.sin(2 * np.pi * freq * t) * amp
        wave += 0.5 * np.sin(2 * np.pi * freq * 1.56 * t) * amp  # Inharmonic
        wave += 0.3 * np.sin(2 * np.pi * freq * 2.1 * t) * amp   # Inharmonic
        wave += 0.2 * np.sin(2 * np.pi * freq * 3.2 * t) * amp   # Inharmonic
        
        return wave / 2.0
    
    def _create_envelope(self, duration_samples: int, instrument_type: str) -> np.ndarray:
        """Create ADSR envelope based on instrument"""
        if instrument_type == 'piano':
            # Piano: quick attack, long decay
            attack = int(0.05 * self.sample_rate)
            decay = int(0.2 * self.sample_rate)
        elif instrument_type == 'string':
            # String: slow attack, sustained
            attack = int(0.15 * self.sample_rate)
            decay = int(0.3 * self.sample_rate)
        elif instrument_type == 'brass':
            # Brass: medium attack, slower decay
            attack = int(0.1 * self.sample_rate)
            decay = int(0.25 * self.sample_rate)
        elif instrument_type == 'pad':
            # Pad: very slow attack and decay
            attack = int(0.3 * self.sample_rate)
            decay = int(0.4 * self.sample_rate)
        elif instrument_type in ['synth', 'bell']:
            # Synth/Bell: moderate attack
            attack = int(0.08 * self.sample_rate)
            decay = int(0.2 * self.sample_rate)
        else:
            attack = int(0.05 * self.sample_rate)
            decay = int(0.2 * self.sample_rate)
        
        envelope = np.ones(duration_samples, dtype=np.float32)
        
        # Attack
        if attack > 0:
            envelope[:attack] = np.linspace(0, 1, attack) ** 0.8
        
        # Decay/release
        release_start = max(attack, duration_samples - decay)
        if release_start < duration_samples:
            release_length = duration_samples - release_start
            envelope[release_start:] = np.exp(-3 * np.linspace(0, 1, release_length))
        
        return envelope


class PolyphonyRenderer:
    """Render complete polyphonic music from MIDI with rich synthesis"""
    
    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
        self.mixer = AudioMixer(sample_rate)
        self.enhancer = SynthesisEnhancer(sample_rate)
    
    def render_midi_with_arrangement(self,
                                    midi,
                                    apply_effects: bool = True,
                                    verbosity: bool = True) -> np.ndarray:
        """
        Render complete arranged MIDI to high-quality audio.
        
        Args:
            midi: pretty_midi.PrettyMIDI object
            apply_effects: Apply mixing and effects processing
            verbosity: Print detailed information
            
        Returns:
            Audio array
        """
        total_duration = midi.get_end_time()
        total_samples = int(total_duration * self.sample_rate)
        
        # Map MIDI programs to instrument types
        program_to_type = {
            0: 'piano',      # Acoustic Piano
            33: 'bass',      # Bass  
            40: 'violin',    # Violin
            48: 'string',    # String Ensemble
            50: 'synth',     # Synth Strings
            73: 'bell',      # Flute (use bell)
        }
        
        if verbosity:
            logger.info(f"Rendering {len(midi.instruments)} instruments, {total_duration:.2f}s")
        
        # Render each instrument
        instrument_tracks = []
        
        for instrument in midi.instruments:
            if instrument.is_drum:
                # Simple drum synthesis
                track = self._render_drums(instrument, total_samples)
            else:
                # Get instrument type
                inst_type = program_to_type.get(instrument.program, 'piano')
                track = self._render_instrument(instrument, inst_type, total_samples)
            
            if np.any(track):  # Only add non-silent tracks
                instrument_tracks.append(track)
                if verbosity:
                    logger.info(f"  Rendered {instrument.name or 'Instrument'} ({len(instrument.notes)} notes)")
        
        if not instrument_tracks:
            logger.warning("No instruments to render")
            return np.zeros(total_samples, dtype=np.float32)
        
        # Mix all tracks
        mixed = self.mixer.mix_tracks(instrument_tracks, normalize=False)
        
        # Apply effects
        if apply_effects:
            mixed = self.mixer.apply_effects(mixed, reverb=True, compression=True, eq=True)
        
        # Final normalization
        max_val = np.max(np.abs(mixed))
        if max_val > 1.0:
            mixed = mixed / max_val * 0.95
        
        if verbosity:
            logger.info(f"✓ Rendered complete arrangement ({len(instrument_tracks)} instruments, {len(mixed)} samples)")
        
        return mixed.astype(np.float32)
    
    def _render_instrument(self, instrument, inst_type: str, total_samples: int) -> np.ndarray:
        """Render single instrument"""
        audio = np.zeros(total_samples, dtype=np.float32)
        
        for note in instrument.notes:
            wave, (start, end) = self.enhancer.synthesize_note_enhanced(
                note.pitch, note.start, note.end,
                note.velocity, inst_type
            )
            
            if len(wave) > 0:
                end = min(end, total_samples)
                start = max(0, start)
                audio_len = min(len(wave), end - start)
                if audio_len > 0:
                    audio[start:start+audio_len] += wave[:audio_len]
        
        return audio
    
    def _render_drums(self, drum_instrument, total_samples: int) -> np.ndarray:
        """Render drum track with percussive synthesis"""
        audio = np.zeros(total_samples, dtype=np.float32)
        
        drum_sounds = {
            36: ('kick', 0.08),      # Bass drum
            38: ('snare', 0.05),     # Snare
            42: ('hihat', 0.03),     # Hi-hat
            46: ('hihat', 0.04),     # Open hi-hat
        }
        
        for note in drum_instrument.notes:
            drum_type, dur = drum_sounds.get(note.pitch, ('kick', 0.1))
            
            start_sample = int(note.start * self.sample_rate)
            duration_samples = int(dur * self.sample_rate)
            end_sample = min(start_sample + duration_samples, total_samples)
            
            if start_sample >= total_samples:
                continue
            
            # Generate drum sound
            actual_duration = end_sample - start_sample
            t = np.arange(actual_duration) / self.sample_rate
            
            if drum_type == 'kick':
                # Kick drum: pitch slidedown
                env = np.exp(-5 * t)
                freq_start, freq_end = 150, 50
                freq_sweep = freq_start + (freq_end - freq_start) * t / max(t[-1], 0.001)
                sound = env * np.sin(2 * np.pi * freq_sweep * t) * (note.velocity / 127)
            
            elif drum_type == 'snare':
                # Snare: noise with attack
                sound = np.random.normal(0, 0.3, actual_duration)
                env = np.exp(-8 * t)
                sound = sound * env * (note.velocity / 127)
            
            else:  # hihat
                # Hi-hat: bright noise
                sound = np.random.normal(0, 0.2, actual_duration)
                env = np.exp(-15 * t)  # Very quick decay
                sound = sound * env * (note.velocity / 127)
                # Filter to high frequencies
                if len(sound) > 10:
                    b, a = signal.butter(2, 7000 / (self.sample_rate / 2), btype='high')
                    sound = signal.filtfilt(b, a, sound)
            
            if actual_duration > 0:
                audio[start_sample:end_sample] += sound[:actual_duration]
        
        return audio


# Convenience functions
def enhance_arrangement_audio(midi_path: str, output_path: str, verbosity: bool = True,
                             add_background: bool = True, background_style: str = 'default') -> bool:
    """
    Convert arranged MIDI to high-quality audio with optional background layers.
    
    Args:
        midi_path: Path to arranged MIDI
        output_path: Path to save audio
        verbosity: Print detailed information
        add_background: Add background synthesis layers
        background_style: 'default', 'minimal', 'full', 'cinematic'
    """
    try:
        import pretty_midi
        from src.background_synthesis import enhance_final_audio
        
        midi = pretty_midi.PrettyMIDI(midi_path)
        renderer = PolyphonyRenderer()
        audio = renderer.render_midi_with_arrangement(midi, apply_effects=True, verbosity=verbosity)
        
        # Add background layers
        if add_background:
            if verbosity:
                logger.info(f"Adding background layers ({background_style})...")
            audio = enhance_final_audio(audio, sample_rate=44100, background_style=background_style)
        
        # Save to WAV
        wavfile.write(output_path, 44100, (audio * 32767).astype(np.int16))
        
        logger.info(f"✓ Enhanced audio saved to {output_path}")
        return True
        
    except Exception as e:
        logger.error(f"Error enhancing arrangement: {e}")
        return False
