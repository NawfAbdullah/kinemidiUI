"""Utilities for audio and video processing"""

import logging
from pathlib import Path
from typing import Tuple
import numpy as np

logger = logging.getLogger(__name__)


def get_video_duration(video_path: str) -> float:
    """
    Get video duration in seconds.
    
    Args:
        video_path: Path to video file
        
    Returns:
        Duration in seconds
        
    Raises:
        Exception: If video cannot be read or duration cannot be determined
    """
    try:
        import cv2
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise Exception(f"Cannot open video file: {video_path}")
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = cap.get(cv2.CAP_PROP_FRAME_COUNT)
        cap.release()
        
        if fps <= 0 or frame_count <= 0:
            raise Exception("Cannot determine video duration")
        
        duration = frame_count / fps
        logger.info(f"Video duration: {duration:.2f}s ({frame_count} frames at {fps} fps)")
        return duration
    except Exception as e:
        logger.error(f"Error getting video duration: {e}")
        raise


def get_audio_duration(audio_path: str) -> float:
    """
    Get audio duration in seconds.
    
    Args:
        audio_path: Path to audio file (WAV)
        
    Returns:
        Duration in seconds
        
    Raises:
        Exception: If audio cannot be read or duration cannot be determined
    """
    try:
        from scipy.io import wavfile
        
        sample_rate, audio_data = wavfile.read(audio_path)
        
        if sample_rate <= 0:
            raise Exception("Invalid audio sample rate")
        
        # Handle both mono and stereo
        if len(audio_data.shape) == 2:
            num_samples = audio_data.shape[0]
        else:
            num_samples = len(audio_data)
        
        duration = num_samples / sample_rate
        logger.info(f"Audio duration: {duration:.2f}s ({num_samples} samples at {sample_rate} Hz)")
        return duration
    except Exception as e:
        logger.error(f"Error getting audio duration: {e}")
        raise


def trim_audio_to_duration(audio_path: str, target_duration: float, output_path: str) -> bool:
    """
    Trim audio to a target duration.
    
    Args:
        audio_path: Path to input audio file (WAV)
        target_duration: Target duration in seconds
        output_path: Path to save trimmed audio
        
    Returns:
        True if successful, False otherwise
    """
    try:
        from scipy.io import wavfile
        
        # Read audio
        sample_rate, audio_data = wavfile.read(audio_path)
        
        # Calculate number of samples to keep
        num_samples = int(target_duration * sample_rate)
        
        # Handle both mono and stereo
        if len(audio_data.shape) == 2:
            # Stereo - trim along first dimension
            trimmed_audio = audio_data[:num_samples, :]
        else:
            # Mono - simple slicing
            trimmed_audio = audio_data[:num_samples]
        
        # Write trimmed audio
        wavfile.write(output_path, sample_rate, trimmed_audio.astype(audio_data.dtype))
        
        original_duration = len(audio_data) / sample_rate if len(audio_data.shape) == 1 else audio_data.shape[0] / sample_rate
        logger.info(f"Trimmed audio from {original_duration:.2f}s to {target_duration:.2f}s")
        logger.info(f"Trimmed audio saved to: {output_path}")
        return True
        
    except Exception as e:
        logger.error(f"Error trimming audio: {e}")
        return False


def sync_audio_video_lengths(video_path: str, audio_path: str, output_audio_path: str) -> bool:
    """
    Trim audio or report video duration to match the smaller length.
    
    Args:
        video_path: Path to video file
        audio_path: Path to audio file (WAV)
        output_audio_path: Path to save synchronized audio
        
    Returns:
        True if successful, False otherwise
    """
    try:
        # Get durations
        video_duration = get_video_duration(video_path)
        audio_duration = get_audio_duration(audio_path)
        
        logger.info(f"Video length: {video_duration:.2f}s, Audio length: {audio_duration:.2f}s")
        
        # Use the smaller duration
        target_duration = min(video_duration, audio_duration)
        
        if abs(video_duration - audio_duration) < 0.1:
            # Already synchronized (within 100ms)
            logger.info("Audio and video are already synchronized")
            return True
        
        # Trim audio to match
        if audio_duration > target_duration:
            logger.info(f"Trimming audio from {audio_duration:.2f}s to {target_duration:.2f}s")
            return trim_audio_to_duration(audio_path, target_duration, output_audio_path)
        else:
            logger.info(f"Audio is shorter than video. No trimming needed. Using {audio_duration:.2f}s")
            # Copy audio as-is (or keep the original)
            import shutil
            shutil.copy(audio_path, output_audio_path)
            return True
        
    except Exception as e:
        logger.error(f"Error synchronizing audio and video: {e}")
        return False
