"""Utilities for audio and video processing"""

import logging
from pathlib import Path
from typing import Tuple
import numpy as np
import subprocess
import os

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


def remove_video_audio(video_path: str, output_path: str) -> bool:
    """
    Remove audio from video file using ffmpeg.
    
    Args:
        video_path: Path to input video file
        output_path: Path to save video without audio
        
    Returns:
        True if successful, False otherwise
    """
    try:
        logger.info(f"Removing audio from video: {video_path}")
        
        # FFmpeg command to remove audio stream
        cmd = [
            'ffmpeg',
            '-i', video_path,
            '-c:v', 'copy',  # Copy video codec (no re-encoding)
            '-an',  # Remove audio
            '-y',  # Overwrite output file
            output_path
        ]
        
        # Run ffmpeg with minimal output
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            logger.error(f"FFmpeg error: {result.stderr}")
            return False
        
        logger.info(f"✓ Audio removed from video: {output_path}")
        return True
        
    except Exception as e:
        logger.error(f"Error removing video audio: {e}")
        return False


def merge_audio_video(video_path: str, audio_path: str, output_path: str) -> bool:
    """
    Merge audio with video file using ffmpeg.
    
    Args:
        video_path: Path to video file (with or without audio)
        audio_path: Path to audio file (WAV)
        output_path: Path to save merged video
        
    Returns:
        True if successful, False otherwise
    """
    try:
        logger.info(f"Merging audio with video: {video_path}")
        logger.info(f"Audio source: {audio_path}")
        
        # FFmpeg command to merge audio with video
        cmd = [
            'ffmpeg',
            '-i', video_path,
            '-i', audio_path,
            '-c:v', 'copy',  # Copy video codec (no re-encoding)
            '-c:a', 'aac',   # Audio codec
            '-map', '0:v:0',  # Use video from first input
            '-map', '1:a:0',  # Use audio from second input
            '-shortest',  # Use shortest stream
            '-y',  # Overwrite output file
            output_path
        ]
        
        # Run ffmpeg with minimal output
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            logger.error(f"FFmpeg error: {result.stderr}")
            return False
        
        logger.info(f"✓ Audio merged with video: {output_path}")
        return True
        
    except Exception as e:
        logger.error(f"Error merging audio with video: {e}")
        return False


def process_video_with_generated_audio(video_path: str, audio_path: str, output_path: str) -> bool:
    """
    Remove original video audio and merge with generated audio.
    
    Args:
        video_path: Path to input video file
        audio_path: Path to generated audio file (WAV)
        output_path: Path to save final video
        
    Returns:
        True if successful, False otherwise
    """
    try:
        logger.info("Starting video/audio processing...")
        
        # Step 1: Remove existing audio
        temp_no_audio = str(Path(output_path).parent / f"temp_no_audio_{Path(video_path).stem}.mp4")
        
        logger.info("Removing original audio...")
        if not remove_video_audio(video_path, temp_no_audio):
            logger.warning("Failed to remove audio, will try merging directly")
            temp_no_audio = video_path
        
        # Step 2: Merge new audio
        logger.info("Merging generated audio...")
        if not merge_audio_video(temp_no_audio, audio_path, output_path):
            logger.error("Failed to merge audio with video")
            return False
        
        # Clean up temp file
        try:
            if temp_no_audio != video_path and os.path.exists(temp_no_audio):
                os.remove(temp_no_audio)
                logger.info("Cleaned up temporary files")
        except:
            pass
        
        logger.info(f"✓ Video processing complete: {output_path}")
        return True
        
    except Exception as e:
        logger.error(f"Error processing video: {e}")
        return False
