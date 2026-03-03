"""
Advanced Music Arrangement System
Combines generated melody with harmonies, bass, drums, and effects for professional-sounding output
"""

import pretty_midi
import numpy as np
from typing import List, Tuple, Optional
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class HarmonyGenerator:
    """Generate harmonic accompaniment from melody"""
    
    # Common chord progressions (in semitones relative to root)
    CHORD_PATTERNS = {
        'major': [0, 4, 7],           # Major triad
        'minor': [0, 3, 7],           # Minor triad
        'major7': [0, 4, 7, 11],      # Major 7
        'minor7': [0, 3, 7, 10],      # Minor 7
        'dominant7': [0, 4, 7, 10],   # Dominant 7
        'sus2': [0, 2, 7],            # Suspended 2
        'sus4': [0, 5, 7],            # Suspended 4
    }
    
    # Common progressions in major key (I-IV-V-I style)
    PROGRESSIONS = {
        'pop': [0, 5, 7, 0],           # I-IV-V-I (normalized to semitones)
        'jazz': [0, 5, 7, 10],         # I-IV-V-ii
        'blues': [0, 0, 5, 7],         # I-I-IV-V
        'classic': [0, 7, 5, 0],       # I-V-IV-I
    }
    
    def __init__(self, base_octave: int = 3):
        """
        Args:
            base_octave: MIDI octave for harmonic voicing (3-5 recommended)
        """
        self.base_octave = base_octave
    
    def generate_harmony_from_melody(self, 
                                     melody_midi: pretty_midi.PrettyMIDI,
                                     chord_type: str = 'major',
                                     progression_style: str = 'pop',
                                     density: float = 0.7) -> pretty_midi.Instrument:
        """
        Generate harmonic accompaniment.
        
        Args:
            melody_midi: Source MIDI with melody
            chord_type: Type of chords ('major', 'minor', 'major7', etc.)
            progression_style: Chord progression pattern
            density: How often harmonies appear (0.0-1.0)
            
        Returns:
            Harmonic instrument
        """
        harmony = pretty_midi.Instrument(program=0, is_drum=False, name='Harmony')
        
        # Extract melody notes
        melody_notes = []
        for instrument in melody_midi.instruments:
            if not instrument.is_drum:
                melody_notes.extend(instrument.notes)
        
        if not melody_notes:
            logger.warning("No melody notes found for harmony generation")
            return harmony
        
        # Sort by start time
        melody_notes = sorted(melody_notes, key=lambda n: n.start)
        
        # Get chord pattern
        chord_intervals = self.CHORD_PATTERNS.get(chord_type, self.CHORD_PATTERNS['major'])
        
        # Generate harmonies
        for note in melody_notes:
            # Skip some notes based on density
            if np.random.random() > density:
                continue
            
            # Create harmony notes around the melody note
            root_pitch = note.pitch % 12
            
            # Generate chord
            for interval_idx, interval in enumerate(chord_intervals[1:], 1):  # Skip root
                # Vary octaves for richer voicing
                octave_offset = 12 * (self.base_octave + interval_idx // 2)
                harmony_pitch = root_pitch + interval + octave_offset
                
                # Slight timing variation for naturalism
                harmony_start = note.start + np.random.uniform(-0.01, 0.01)
                harmony_end = note.end + np.random.uniform(-0.02, 0.02)
                
                # Velocity slightly lower than melody
                harmony_velocity = max(40, int(note.velocity * 0.75))
                
                harmony_note = pretty_midi.Note(
                    velocity=harmony_velocity,
                    pitch=int(harmony_pitch),
                    start=harmony_start,
                    end=harmony_end
                )
                harmony.notes.append(harmony_note)
        
        return harmony
    
    def generate_sustained_chords(self,
                                 melody_midi: pretty_midi.PrettyMIDI,
                                 chord_duration: float = 1.0,
                                 progression_style: str = 'pop',
                                 program: int = 33) -> pretty_midi.Instrument:
        """
        Generate sustained chord pads for background texture.
        
        Args:
            melody_midi: Source MIDI
            chord_duration: Duration of each chord (seconds)
            progression_style: Chord progression pattern
            program: MIDI program number (33=Acoustic Bass, 48=String Ensemble)
            
        Returns:
            Chord pad instrument
        """
        pads = pretty_midi.Instrument(program=program, is_drum=False, name='Pads')
        
        melody_duration = melody_midi.get_end_time()
        
        # Create sustained chords throughout the piece
        current_time = 0
        chord_idx = 0
        progression = self.PROGRESSIONS.get(progression_style, self.PROGRESSIONS['pop'])
        
        while current_time < melody_duration:
            # Get chord root (cycle through progression)
            root_offset = progression[chord_idx % len(progression)]
            chord_pitch = 48 + root_offset  # C3 as base
            
            # Generate chord notes at three octaves
            for octave in range(3):
                note = pretty_midi.Note(
                    velocity=50,
                    pitch=chord_pitch + 12 * octave,
                    start=current_time,
                    end=min(current_time + chord_duration, melody_duration)
                )
                pads.notes.append(note)
            
            current_time += chord_duration
            chord_idx += 1
        
        return pads


class BassLineGenerator:
    """Generate complementary bass lines"""
    
    def __init__(self, base_octave: int = 1):
        """
        Args:
            base_octave: MIDI octave for bass (0-2 recommended)
        """
        self.base_octave = base_octave
    
    def generate_bass_line(self,
                          melody_midi: pretty_midi.PrettyMIDI,
                          style: str = 'walking',
                          note_duration: float = 0.5) -> pretty_midi.Instrument:
        """
        Generate bass line following chord progression.
        
        Args:
            melody_midi: Source MIDI
            style: Bass pattern ('walking', 'root', 'pulse', 'chromatic')
            note_duration: Duration of each bass note (seconds)
            
        Returns:
            Bass instrument
        """
        bass = pretty_midi.Instrument(program=33, is_drum=False, name='Bass')
        
        melody_duration = melody_midi.get_end_time()
        
        # Simple bass progression (root notes with variation)
        current_time = 0
        bass_pitches = [36, 41, 43, 36]  # C1, F1, G1, C1 progression
        pitch_idx = 0
        
        while current_time < melody_duration:
            base_pitch = bass_pitches[pitch_idx % len(bass_pitches)]
            
            if style == 'walking':
                # Varying bass notes
                pitches = [base_pitch, base_pitch + 2, base_pitch + 4, base_pitch + 3]
                sub_duration = note_duration / len(pitches)
                
                for pitch in pitches:
                    if current_time < melody_duration:
                        note = pretty_midi.Note(
                            velocity=70,
                            pitch=pitch,
                            start=current_time,
                            end=min(current_time + sub_duration, melody_duration)
                        )
                        bass.notes.append(note)
                        current_time += sub_duration
                        
            elif style == 'chromatic':
                # Chromatic approach notes
                for chromatic_offset in [0, -1, 0]:
                    if current_time < melody_duration:
                        note = pretty_midi.Note(
                            velocity=70,
                            pitch=base_pitch + chromatic_offset,
                            start=current_time,
                            end=min(current_time + note_duration / 3, melody_duration)
                        )
                        bass.notes.append(note)
                        current_time += note_duration / 3
            else:  # root or pulse
                note = pretty_midi.Note(
                    velocity=70,
                    pitch=base_pitch,
                    start=current_time,
                    end=min(current_time + note_duration, melody_duration)
                )
                bass.notes.append(note)
                current_time += note_duration
            
            pitch_idx += 1
        
        return bass


class DrumPatternGenerator:
    """Generate drum and percussion patterns"""
    
    # MIDI drum note numbers
    DRUMS = {
        'kick': 36,        # Acoustic Bass Drum
        'snare': 38,       # Acoustic Snare
        'hihat_closed': 42,  # Closed Hi-Hat
        'hihat_open': 46,  # Open Hi-Hat
        'tom_high': 50,    # High Tom
        'tom_mid': 47,     # Mid Tom
        'tom_low': 45,     # Low Tom
        'clap': 39,        # Hand Clap
        'cowbell': 56,     # Cowbell
        'cymbal': 49,      # Crash Cymbal 1
    }
    
    def generate_drum_pattern(self,
                             melody_midi: pretty_midi.PrettyMIDI,
                             pattern_style: str = 'pop_4_4',
                             tempo: float = 120) -> pretty_midi.Instrument:
        """
        Generate drum pattern.
        
        Args:
            melody_midi: Source MIDI for timing reference
            pattern_style: Drum pattern ('pop_4_4', 'rock', 'jazz', 'funk', 'minimal')
            tempo: BPM for beat calculation
            
        Returns:
            Drum instrument
        """
        drums = pretty_midi.Instrument(program=0, is_drum=True, name='Drums')
        
        melody_duration = melody_midi.get_end_time()
        beat_duration = 60.0 / tempo  # Duration of one beat in seconds
        bar_duration = beat_duration * 4  # 4/4 time signature
        
        # Define drum patterns
        patterns = {
            'pop_4_4': self._pattern_pop_4_4,
            'rock': self._pattern_rock,
            'jazz': self._pattern_jazz,
            'funk': self._pattern_funk,
            'minimal': self._pattern_minimal,
        }
        
        pattern_func = patterns.get(pattern_style, self._pattern_pop_4_4)
        
        # Generate drums for entire duration
        bar_idx = 0
        current_time = 0
        
        while current_time < melody_duration:
            # Get pattern for this bar
            events = pattern_func(current_time, beat_duration)
            
            for drum_type, timing, velocity in events:
                event_time = current_time + timing
                if event_time < melody_duration:
                    drum_note = pretty_midi.Note(
                        velocity=velocity,
                        pitch=self.DRUMS[drum_type],
                        start=event_time,
                        end=event_time + 0.1  # Short drum notes
                    )
                    drums.notes.append(drum_note)
            
            current_time += bar_duration
            bar_idx += 1
        
        return drums
    
    def _pattern_pop_4_4(self, bar_start: float, beat_duration: float) -> List[Tuple[str, float, int]]:
        """Standard pop 4/4 pattern: kick on 1,3 and off; snare on 2,4"""
        return [
            ('kick', 0 * beat_duration, 100),
            ('hihat_closed', 0.5 * beat_duration, 60),
            ('snare', 1 * beat_duration, 85),
            ('hihat_closed', 1.5 * beat_duration, 60),
            ('kick', 2 * beat_duration, 85),
            ('kick', 2.5 * beat_duration, 80),
            ('hihat_closed', 2.5 * beat_duration, 60),
            ('snare', 3 * beat_duration, 85),
            ('kick', 3.5 * beat_duration, 90),
            ('hihat_closed', 3.5 * beat_duration, 70),
        ]
    
    def _pattern_rock(self, bar_start: float, beat_duration: float) -> List[Tuple[str, float, int]]:
        """Rock pattern with emphasis"""
        return [
            ('kick', 0 * beat_duration, 100),
            ('hihat_closed', 0.5 * beat_duration, 70),
            ('snare', 1 * beat_duration, 90),
            ('hihat_closed', 1.5 * beat_duration, 70),
            ('kick', 2 * beat_duration, 100),
            ('hihat_closed', 2.5 * beat_duration, 70),
            ('snare', 3 * beat_duration, 90),
            ('kick', 3.5 * beat_duration, 95),
            ('cymbals', 3.75 * beat_duration, 80),
        ]
    
    def _pattern_jazz(self, bar_start: float, beat_duration: float) -> List[Tuple[str, float, int]]:
        """Jazz swing pattern"""
        return [
            ('kick', 0.2 * beat_duration, 70),
            ('hihat_open', 0.5 * beat_duration, 50),
            ('snare', 1.3 * beat_duration, 75),
            ('hihat_closed', 1.8 * beat_duration, 55),
            ('kick', 2.2 * beat_duration, 70),
            ('hihat_open', 2.5 * beat_duration, 50),
            ('snare', 3.3 * beat_duration, 75),
        ]
    
    def _pattern_funk(self, bar_start: float, beat_duration: float) -> List[Tuple[str, float, int]]:
        """Funk pattern with syncopation"""
        return [
            ('kick', 0 * beat_duration, 100),
            ('kick', 0.5 * beat_duration, 70),
            ('snare', 1 * beat_duration, 90),
            ('kick', 1.5 * beat_duration, 80),
            ('hihat_closed', 1.75 * beat_duration, 75),
            ('kick', 2 * beat_duration, 100),
            ('snare', 2.5 * beat_duration, 90),
            ('kick', 3 * beat_duration, 85),
            ('hihat_closed', 3.5 * beat_duration, 75),
        ]
    
    def _pattern_minimal(self, bar_start: float, beat_duration: float) -> List[Tuple[str, float, int]]:
        """Minimal pattern for ambient styles"""
        return [
            ('kick', 0 * beat_duration, 80),
            ('snare', 2 * beat_duration, 70),
            ('hihat_closed', 1.5 * beat_duration, 45),
            ('hihat_closed', 3.5 * beat_duration, 45),
        ]


class MusicArranger:
    """Main orchestrator for creating full arrangements"""
    
    def __init__(self):
        self.harmony_gen = HarmonyGenerator()
        self.bass_gen = BassLineGenerator()
        self.drum_gen = DrumPatternGenerator()
    
    def arrange_music(self,
                     melody_midi_path: str,
                     output_path: str,
                     style: str = 'balanced',
                     add_harmony: bool = True,
                     add_bass: bool = True,
                     add_drums: bool = True,
                     drum_pattern: str = 'pop_4_4',
                     tempo: float = 120,
                     verbosity: bool = True) -> bool:
        """
        Create full arrangement from melody.
        
        Args:
            melody_midi_path: Path to source melody MIDI
            output_path: Path to save arranged MIDI
            style: Arrangement style ('balanced', 'orchestral', 'minimal', 'full')
            add_harmony: Include harmonic accompaniment
            add_bass: Include bass line
            add_drums: Include drum pattern
            drum_pattern: Style of drum pattern
            tempo: BPM (used for drum patterns)
            verbosity: Print detailed information
            
        Returns:
            True if successful
        """
        try:
            # Load source melody
            melody_midi = pretty_midi.PrettyMIDI(melody_midi_path)
            
            if verbosity:
                logger.info(f"Loading melody from {melody_midi_path}")
                logger.info(f"Melody duration: {melody_midi.get_end_time():.2f}s")
            
            # Create output MIDI
            arranged = pretty_midi.PrettyMIDI(initial_tempo=tempo)
            
            # Add original melody
            for instrument in melody_midi.instruments:
                arranged.instruments.append(instrument)
                if verbosity:
                    logger.info(f"  Added melody: {instrument.name or 'Melody'}")
            
            # Add harmony
            if add_harmony:
                harmony_density = {'balanced': 0.7, 'orchestral': 0.9, 'minimal': 0.3, 'full': 1.0}.get(style, 0.7)
                harmony = self.harmony_gen.generate_harmony_from_melody(
                    melody_midi,
                    chord_type='major',
                    density=harmony_density
                )
                if harmony.notes:
                    arranged.instruments.append(harmony)
                    if verbosity:
                        logger.info(f"  Added harmony: {len(harmony.notes)} notes")
            
            # Add sustained chords
            if style in ['orchestral', 'full']:
                pads = self.harmony_gen.generate_sustained_chords(
                    melody_midi,
                    chord_duration=1.0,
                    program=48  # String Ensemble
                )
                if pads.notes:
                    arranged.instruments.append(pads)
                    if verbosity:
                        logger.info(f"  Added pads: {len(pads.notes)} notes")
            
            # Add bass
            if add_bass:
                bass_style = {'balanced': 'walking', 'orchestral': 'walking', 
                             'minimal': 'root', 'full': 'chromatic'}.get(style, 'walking')
                bass = self.bass_gen.generate_bass_line(
                    melody_midi,
                    style=bass_style,
                    note_duration=0.5
                )
                if bass.notes:
                    arranged.instruments.append(bass)
                    if verbosity:
                        logger.info(f"  Added bass: {len(bass.notes)} notes")
            
            # Add drums
            if add_drums:
                drums = self.drum_gen.generate_drum_pattern(
                    melody_midi,
                    pattern_style=drum_pattern,
                    tempo=tempo
                )
                if drums.notes:
                    arranged.instruments.append(drums)
                    if verbosity:
                        logger.info(f"  Added drums: {len(drums.notes)} notes")
            
            # Save arranged MIDI
            arranged.write(output_path)
            
            if verbosity:
                logger.info(f"✓ Arranged music saved to {output_path}")
                logger.info(f"  Total instruments: {len(arranged.instruments)}")
                logger.info(f"  Total notes: {sum(len(i.notes) for i in arranged.instruments)}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error arranging music: {e}")
            return False
    
    def layer_arrangements(self,
                          arrangement_paths: List[str],
                          output_path: str,
                          mix_ratios: Optional[List[float]] = None) -> bool:
        """
        Combine multiple arrangements with mixing.
        
        Args:
            arrangement_paths: List of MIDI file paths to combine
            output_path: Output MIDI path
            mix_ratios: Velocity ratios for each arrangement (will normalize if sum != 1.0)
            
        Returns:
            True if successful
        """
        try:
            if not arrangement_paths:
                logger.error("No arrangements to combine")
                return False
            
            # Normalize mix ratios
            if mix_ratios is None:
                mix_ratios = [1.0 / len(arrangement_paths)] * len(arrangement_paths)
            else:
                total = sum(mix_ratios)
                mix_ratios = [r / total for r in mix_ratios]
            
            # Load all arrangements
            combined = pretty_midi.PrettyMIDI()
            
            for path, ratio in zip(arrangement_paths, mix_ratios):
                midi = pretty_midi.PrettyMIDI(path)
                
                for instrument in midi.instruments:
                    # Apply mix ratio to velocities
                    for note in instrument.notes:
                        note.velocity = int(note.velocity * ratio)
                    combined.instruments.append(instrument)
            
            combined.write(output_path)
            logger.info(f"✓ Combined {len(arrangement_paths)} arrangements to {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error layering arrangements: {e}")
            return False


# Convenience functions
def create_arrangement(melody_path: str, output_path: str, style: str = 'balanced') -> bool:
    """Quick arrangement creation"""
    arranger = MusicArranger()
    return arranger.arrange_music(melody_path, output_path, style=style)


def add_drums_to_midi(midi_path: str, output_path: str, tempo: float = 120) -> bool:
    """Add drums to existing MIDI"""
    arranger = MusicArranger()
    midi = pretty_midi.PrettyMIDI(midi_path)
    drums = arranger.drum_gen.generate_drum_pattern(midi, tempo=tempo)
    
    if drums.notes:
        midi.instruments.append(drums)
        midi.write(output_path)
        logger.info(f"✓ Drums added and saved to {output_path}")
        return True
    return False


def add_harmony_to_midi(midi_path: str, output_path: str, density: float = 0.7) -> bool:
    """Add harmony to existing MIDI"""
    arranger = MusicArranger()
    midi = pretty_midi.PrettyMIDI(midi_path)
    harmony = arranger.harmony_gen.generate_harmony_from_melody(midi, density=density)
    
    if harmony.notes:
        midi.instruments.append(harmony)
        midi.write(output_path)
        logger.info(f"✓ Harmony added and saved to {output_path}")
        return True
    return False
