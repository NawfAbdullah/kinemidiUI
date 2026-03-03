"""
Background Audio Synthesis Module
Creates ambient/textural background layers at controlled low volume
that enhance and enrich the main music output.
"""

import numpy as np
import logging
from typing import Dict, List, Optional, Tuple
from scipy import signal
from scipy.io import wavfile

logger = logging.getLogger(__name__)


class BackgroundSynthesizer:
    """Synthesizes background/ambient audio layers for enhancement"""
    
    def __init__(self, sample_rate: int = 44100):
        """
        Initialize BackgroundSynthesizer.
        
        Args:
            sample_rate: Audio sample rate in Hz (default: 44100)
        """
        self.sample_rate = sample_rate
    
    def generate_ambient_pad(self,
                            duration: float,
                            style: str = 'warm',
                            volume: float = 0.15) -> np.ndarray:
        """
        Generate ambient pad background layer.
        
        Args:
            duration: Duration in seconds
            style: 'warm', 'bright', 'dark', 'ethereal'
            volume: Output level (0.0-0.5, default 0.15)
            
        Returns:
            Audio array
        """
        num_samples = int(duration * self.sample_rate)
        t = np.arange(num_samples) / self.sample_rate
        
        audio = np.zeros(num_samples)
        
        if style == 'warm':
            # Warm pad: low frequency sine waves with slow modulation
            # Base frequencies
            audio += 0.4 * np.sin(2 * np.pi * 55 * t)    # A1
            audio += 0.3 * np.sin(2 * np.pi * 82 * t)    # E2
            audio += 0.2 * np.sin(2 * np.pi * 110 * t)   # A2
            
            # Slow modulation for movement
            modulation = 0.5 + 0.3 * np.sin(2 * np.pi * 0.1 * t)  # 0.1 Hz modulation
            audio = audio * modulation
            
        elif style == 'bright':
            # Bright pad: mid-range frequencies with harmonic content
            audio += 0.3 * np.sin(2 * np.pi * 110 * t)   # A2
            audio += 0.3 * np.sin(2 * np.pi * 165 * t)   # E3
            audio += 0.2 * np.sin(2 * np.pi * 220 * t)   # A3
            
            # Add harmonics
            audio += 0.15 * np.sin(2 * np.pi * 330 * t)  # E4
            audio += 0.1 * np.sin(2 * np.pi * 440 * t)   # A4
            
            # Slight tremolo
            tremolo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * t)
            audio = audio * tremolo
            
        elif style == 'dark':
            # Dark pad: very low frequencies for depth
            audio += 0.5 * np.sin(2 * np.pi * 27 * t)    # G0
            audio += 0.3 * np.sin(2 * np.pi * 41 * t)    # E1
            audio += 0.2 * np.sin(2 * np.pi * 55 * t)    # A1
            
            # Very slow modulation
            modulation = 0.4 + 0.3 * np.sin(2 * np.pi * 0.05 * t)
            audio = audio * modulation
            
        elif style == 'ethereal':
            # Ethereal pad: high frequencies with spaciousness
            audio += 0.25 * np.sin(2 * np.pi * 262 * t)  # C4
            audio += 0.25 * np.sin(2 * np.pi * 331 * t)  # E4
            audio += 0.2 * np.sin(2 * np.pi * 392 * t)   # G4
            audio += 0.2 * np.sin(2 * np.pi * 523 * t)   # C5
            
            # Floating modulation
            modulation = 0.5 + 0.4 * np.sin(2 * np.pi * 0.15 * t)
            audio = audio * modulation
            
            # Add subtle noise for texture
            audio += 0.05 * np.random.normal(0, 1, num_samples)
        
        # Apply gentle fade in/out
        fade_samples = int(0.5 * self.sample_rate)
        if fade_samples < num_samples:
            fade_in = np.linspace(0, 1, fade_samples)
            audio[:fade_samples] *= fade_in
            audio[-fade_samples:] *= fade_in[::-1]
        
        # Normalize and apply volume
        max_val = np.max(np.abs(audio))
        if max_val > 0:
            audio = audio / max_val * volume
        
        return audio.astype(np.float32)
    
    def generate_drone(self,
                      duration: float,
                      pitch: int = 55,
                      volume: float = 0.1) -> np.ndarray:
        """
        Generate simple drone background layer.
        
        Args:
            duration: Duration in seconds
            pitch: MIDI pitch number (default 55 = A1)
            volume: Output level (0.0-0.3, default 0.1)
            
        Returns:
            Audio array
        """
        frequency = 440 * (2 ** ((pitch - 69) / 12))
        num_samples = int(duration * self.sample_rate)
        t = np.arange(num_samples) / self.sample_rate
        
        # Generate drone with harmonics
        audio = np.sin(2 * np.pi * frequency * t)
        audio += 0.3 * np.sin(2 * np.pi * frequency * 2 * t)
        audio += 0.15 * np.sin(2 * np.pi * frequency * 3 * t)
        
        # Very slow vibrato
        vibrato = 1 + 0.05 * np.sin(2 * np.pi * 0.2 * t)
        audio = audio * vibrato
        
        # Normalize and apply volume
        max_val = np.max(np.abs(audio))
        if max_val > 0:
            audio = audio / max_val * volume
        
        return audio.astype(np.float32)
    
    def generate_texture(self,
                        duration: float,
                        texture_type: str = 'shimmer',
                        volume: float = 0.12) -> np.ndarray:
        """
        Generate textural background layer.
        
        Args:
            duration: Duration in seconds
            texture_type: 'shimmer', 'wind', 'water', 'granular'
            volume: Output level (0.0-0.3, default 0.12)
            
        Returns:
            Audio array
        """
        num_samples = int(duration * self.sample_rate)
        
        if texture_type == 'shimmer':
            # Shimmer: filtered noise with resonances
            noise = np.random.normal(0, 1, num_samples)
            
            # Create shimmer with multiple resonant peaks
            # High-pass filter to remove low frequencies
            b, a = signal.butter(3, 2000 / (self.sample_rate / 2), btype='high')
            shimmer = signal.filtfilt(b, a, noise)
            
            # Add resonant peaks at specific frequencies
            t = np.arange(num_samples) / self.sample_rate
            shimmer += 0.3 * np.sin(2 * np.pi * 8000 * t) * np.random.normal(0.5, 0.1, num_samples)
            shimmer += 0.2 * np.sin(2 * np.pi * 12000 * t) * np.random.normal(0.5, 0.1, num_samples)
            
            audio = shimmer
            
        elif texture_type == 'wind':
            # Wind: filtered noise with modulation
            noise = np.random.normal(0, 1, num_samples)
            t = np.arange(num_samples) / self.sample_rate
            
            # Band-pass filter for wind-like frequencies
            b, a = signal.butter(2, [500, 4000] / (self.sample_rate / 2), btype='band')
            wind = signal.filtfilt(b, a, noise)
            
            # Random amplitude modulation
            modulation = 0.5 + 0.5 * np.sin(2 * np.pi * 0.3 * t + 2 * np.pi * np.random.random(num_samples))
            audio = wind * modulation
            
        elif texture_type == 'water':
            # Water: combination of frequencies with reverb-like effect
            noise = np.random.normal(0, 1, num_samples)
            t = np.arange(num_samples) / self.sample_rate
            
            # Filter to water-like frequencies
            b, a = signal.butter(2, [100, 2000] / (self.sample_rate / 2), btype='band')
            water = signal.filtfilt(b, a, noise)
            
            # Add some low frequency tone
            water += 0.2 * np.sin(2 * np.pi * 60 * t)
            
            # Create echo effect
            delay_samples = int(0.1 * self.sample_rate)
            delayed = np.zeros_like(water)
            delayed[delay_samples:] = water[:-delay_samples] * 0.5
            audio = water + delayed
            
        else:  # granular
            # Granular: short bursts of noise
            audio = np.zeros(num_samples)
            grain_size = int(0.05 * self.sample_rate)  # 50ms grains
            
            for i in range(0, num_samples, grain_size):
                grain = np.random.normal(0, 0.3, min(grain_size, num_samples - i))
                
                # Envelope for grain
                env = np.linspace(0, 1, len(grain) // 2)
                env = np.concatenate([env, env[::-1]])
                if len(env) < len(grain):
                    env = np.pad(env, (0, len(grain) - len(env)))
                else:
                    env = env[:len(grain)]
                
                audio[i:i+len(grain)] += grain * env
        
        # Normalize and apply volume
        max_val = np.max(np.abs(audio))
        if max_val > 0:
            audio = audio / max_val * volume
        
        return audio.astype(np.float32)
    
    def generate_harmonic_bed(self,
                             duration: float,
                             root_pitch: int = 36,
                             volume: float = 0.08) -> np.ndarray:
        """
        Generate harmonic bed (quiet sustained chord).
        
        Args:
            duration: Duration in seconds
            root_pitch: MIDI pitch for chord root (default 36 = C1)
            volume: Output level (0.0-0.2, default 0.08)
            
        Returns:
            Audio array
        """
        num_samples = int(duration * self.sample_rate)
        t = np.arange(num_samples) / self.sample_rate
        audio = np.zeros(num_samples)
        
        # Major chord intervals from root
        intervals = [0, 4, 7]  # Root, Major 3rd, Perfect 5th
        
        for interval in intervals:
            pitch = root_pitch + interval
            frequency = 440 * (2 ** ((pitch - 69) / 12))
            
            # Each note in chord with slight harmonics
            audio += 0.3 * np.sin(2 * np.pi * frequency * t)
            audio += 0.1 * np.sin(2 * np.pi * frequency * 2 * t)
        
        # Very slow swelling
        swell = 0.5 + 0.5 * np.sin(2 * np.pi * 0.08 * t)
        audio = audio * swell
        
        # Normalize and apply volume
        max_val = np.max(np.abs(audio))
        if max_val > 0:
            audio = audio / max_val * volume
        
        return audio.astype(np.float32)
    
    def generate_noise_floor(self,
                            duration: float,
                            color: str = 'pink',
                            volume: float = 0.05) -> np.ndarray:
        """
        Generate noise floor (very low volume background noise).
        
        Args:
            duration: Duration in seconds
            color: 'white', 'pink', 'brown'
            volume: Output level (0.0-0.1, default 0.05)
            
        Returns:
            Audio array
        """
        num_samples = int(duration * self.sample_rate)
        
        if color == 'white':
            noise = np.random.normal(0, 1, num_samples)
            
        elif color == 'pink':
            # Pink noise (1/f spectrum)
            white = np.random.normal(0, 1, num_samples + 100)
            b, a = signal.butter(1, 0.1)
            pink = signal.filtfilt(b, a, white)
            noise = pink[:num_samples]
            
        else:  # brown
            # Brown noise (1/f^2 spectrum)
            white = np.random.normal(0, 1, num_samples + 100)
            b, a = signal.butter(1, 0.01)
            brown = signal.filtfilt(b, a, white)
            noise = brown[:num_samples]
        
        # High-pass filter to remove extremely low frequencies
        b, a = signal.butter(2, 30 / (self.sample_rate / 2), btype='high')
        noise = signal.filtfilt(b, a, noise)
        
        # Normalize and apply volume
        max_val = np.max(np.abs(noise))
        if max_val > 0:
            noise = noise / max_val * volume
        
        return noise.astype(np.float32)


class BackgroundLayerMixer:
    """Combines background layers with main audio"""
    
    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
        self.synthesizer = BackgroundSynthesizer(sample_rate)
    
    def enhance_with_background(self,
                               main_audio: np.ndarray,
                               background_config: Optional[Dict] = None) -> np.ndarray:
        """
        Enhance main audio with background layers.
        
        Args:
            main_audio: Main audio array
            background_config: Configuration dict with layers to add:
                {
                    'ambient_pad': {'style': 'warm', 'volume': 0.15},
                    'drone': {'pitch': 55, 'volume': 0.1},
                    'texture': {'type': 'shimmer', 'volume': 0.12},
                    'harmonic_bed': {'root_pitch': 36, 'volume': 0.08},
                    'noise_floor': {'color': 'pink', 'volume': 0.05}
                }
            
        Returns:
            Enhanced audio array
        """
        if background_config is None:
            background_config = {
                'ambient_pad': {'style': 'warm', 'volume': 0.12},
                'texture': {'type': 'shimmer', 'volume': 0.08},
                'noise_floor': {'color': 'pink', 'volume': 0.03}
            }
        
        duration = len(main_audio) / self.sample_rate
        background_audio = np.zeros_like(main_audio)
        
        # Generate each background layer
        if 'ambient_pad' in background_config:
            config = background_config['ambient_pad']
            logger.info(f"Adding ambient pad ({config.get('style', 'warm')})...")
            pad = self.synthesizer.generate_ambient_pad(
                duration,
                style=config.get('style', 'warm'),
                volume=config.get('volume', 0.12)
            )
            background_audio[:len(pad)] += pad
        
        if 'drone' in background_config:
            config = background_config['drone']
            logger.info(f"Adding drone...")
            drone = self.synthesizer.generate_drone(
                duration,
                pitch=config.get('pitch', 55),
                volume=config.get('volume', 0.1)
            )
            background_audio[:len(drone)] += drone
        
        if 'texture' in background_config:
            config = background_config['texture']
            logger.info(f"Adding texture ({config.get('type', 'shimmer')})...")
            texture = self.synthesizer.generate_texture(
                duration,
                texture_type=config.get('type', 'shimmer'),
                volume=config.get('volume', 0.12)
            )
            background_audio[:len(texture)] += texture
        
        if 'harmonic_bed' in background_config:
            config = background_config['harmonic_bed']
            logger.info(f"Adding harmonic bed...")
            bed = self.synthesizer.generate_harmonic_bed(
                duration,
                root_pitch=config.get('root_pitch', 36),
                volume=config.get('volume', 0.08)
            )
            background_audio[:len(bed)] += bed
        
        if 'noise_floor' in background_config:
            config = background_config['noise_floor']
            logger.info(f"Adding noise floor...")
            noise = self.synthesizer.generate_noise_floor(
                duration,
                color=config.get('color', 'pink'),
                volume=config.get('volume', 0.03)
            )
            background_audio[:len(noise)] += noise
        
        # Normalize background audio
        max_val = np.max(np.abs(background_audio))
        if max_val > 0:
            background_audio = background_audio / max_val * 0.2  # Keep background quiet
        
        # Mix with main audio
        enhanced = main_audio + background_audio
        
        # Final normalization
        max_val = np.max(np.abs(enhanced))
        if max_val > 1.0:
            enhanced = enhanced / max_val * 0.95
        
        logger.info(f"✓ Background layers mixed successfully")
        
        return enhanced.astype(np.float32)
    
    def add_background_to_file(self,
                              input_wav: str,
                              output_wav: str,
                              background_config: Optional[Dict] = None) -> bool:
        """
        Add background layers to existing WAV file.
        
        Args:
            input_wav: Input WAV file path
            output_wav: Output WAV file path
            background_config: Background configuration
            
        Returns:
            True if successful
        """
        try:
            # Load input audio
            sample_rate, audio = wavfile.read(input_wav)
            
            # Convert to float if needed
            if audio.dtype != np.float32:
                audio = audio.astype(np.float32) / 32768.0
            
            # Enhance with background
            enhanced = self.enhance_with_background(audio, background_config)
            
            # Save output
            output_int16 = (enhanced * 32767).astype(np.int16)
            wavfile.write(output_wav, sample_rate, output_int16)
            
            logger.info(f"✓ Enhanced audio saved to {output_wav}")
            return True
            
        except Exception as e:
            logger.error(f"Error adding background: {e}")
            return False


# Convenience functions
def enhance_final_audio(audio_array: np.ndarray,
                       sample_rate: int = 44100,
                       background_style: str = 'default') -> np.ndarray:
    """
    Quickly enhance audio with default background layers.
    
    Args:
        audio_array: Audio data
        sample_rate: Sample rate
        background_style: 'default', 'minimal', 'full', 'cinematic'
        
    Returns:
        Enhanced audio
    """
    mixer = BackgroundLayerMixer(sample_rate)
    
    configs = {
        'default': {
            'ambient_pad': {'style': 'warm', 'volume': 0.12},
            'texture': {'type': 'shimmer', 'volume': 0.08},
            'noise_floor': {'color': 'pink', 'volume': 0.03}
        },
        'minimal': {
            'drone': {'pitch': 55, 'volume': 0.08},
            'noise_floor': {'color': 'pink', 'volume': 0.02}
        },
        'full': {
            'ambient_pad': {'style': 'warm', 'volume': 0.15},
            'drone': {'pitch': 55, 'volume': 0.12},
            'texture': {'type': 'shimmer', 'volume': 0.10},
            'harmonic_bed': {'root_pitch': 36, 'volume': 0.08},
            'noise_floor': {'color': 'pink', 'volume': 0.04}
        },
        'cinematic': {
            'ambient_pad': {'style': 'ethereal', 'volume': 0.15},
            'drone': {'pitch': 41, 'volume': 0.10},
            'harmonic_bed': {'root_pitch': 36, 'volume': 0.10},
            'noise_floor': {'color': 'pink', 'volume': 0.03}
        }
    }
    
    config = configs.get(background_style, configs['default'])
    return mixer.enhance_with_background(audio_array, config)
