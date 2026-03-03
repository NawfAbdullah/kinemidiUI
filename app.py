"""Flask web UI for Dance-to-Music Generation"""

import os
import logging
from pathlib import Path
from datetime import datetime
import json
from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
import threading

from src.inference import DanceToMusicInference, MusicPostprocessor
from src.audio_video_utils import sync_audio_video_lengths

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Configuration
UPLOAD_FOLDER = Path('./uploads')
OUTPUT_FOLDER = Path('./outputs')
ALLOWED_VIDEO_EXT = {'mp4', 'avi', 'mov', 'mkv', 'flv', 'wmv'}
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500MB

UPLOAD_FOLDER.mkdir(exist_ok=True)
OUTPUT_FOLDER.mkdir(exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Store generation jobs
generation_jobs = {}


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_VIDEO_EXT


def generate_music_task(job_id, video_path, model_path, config_path, params):
    """Background task for music generation"""
    try:
        generation_jobs[job_id]['status'] = 'processing'
        generation_jobs[job_id]['progress'] = 0
        
        logger.info(f"Starting generation for job {job_id}")
        generation_jobs[job_id]['progress'] = 10
        
        # Initialize inference
        generator = DanceToMusicInference(model_path, config_path)
        
        logger.info(f"Generating music from video: {video_path}")
        generation_jobs[job_id]['progress'] = 30
        
        # Generate music (MIDI first)
        midi = generator.generate_from_video(
            str(video_path),
            save_path=None,
            temperature=params['temperature'],
            top_k=params['top_k']
        )
        
        generation_jobs[job_id]['progress'] = 60
        
        # Post-process
        if params.get('post_process', True):
            logger.info("Applying post-processing")
            midi = MusicPostprocessor.apply_all(midi)
        
        generation_jobs[job_id]['progress'] = 80
        
        # Save MIDI
        midi_path = OUTPUT_FOLDER / f"{job_id}_music.mid"
        midi.write(str(midi_path))
        logger.info(f"Saved MIDI to {midi_path}")
        
        # Convert to WAV
        wav_path = OUTPUT_FOLDER / f"{job_id}_music.wav"
        logger.info(f"Converting to audio: {wav_path}")
        
        try:
            from midi_player import MIDIAudioConverter
            converter = MIDIAudioConverter()
            if converter.midi_to_audio_synthetic(str(midi_path), str(wav_path)):
                logger.info(f"✓ Audio file saved: {wav_path}")
                generation_jobs[job_id]['wav_path'] = str(wav_path)
                generation_jobs[job_id]['wav_filename'] = f"{job_id}_music.wav"
                
                # Sync audio and video lengths
                logger.info("Synchronizing audio and video lengths...")
                try:
                    sync_wav_path = OUTPUT_FOLDER / f"{job_id}_music_synced.wav"
                    if sync_audio_video_lengths(str(video_path), str(wav_path), str(sync_wav_path)):
                        # Replace the original wav with the synced one
                        import shutil
                        shutil.move(str(sync_wav_path), str(wav_path))
                        logger.info(f"✓ Audio synchronized with video length")
                    else:
                        logger.warning("Failed to synchronize audio and video, using original audio")
                except Exception as sync_error:
                    logger.warning(f"Audio/video sync failed: {sync_error}, using original audio")
                
            else:
                raise Exception("Audio conversion failed")
        except Exception as e:
            logger.warning(f"Audio export failed: {e}")
            generation_jobs[job_id]['error'] = f"Audio conversion failed: {e}"
            generation_jobs[job_id]['status'] = 'error'
            return
        
        generation_jobs[job_id]['progress'] = 100
        generation_jobs[job_id]['status'] = 'completed'
        generation_jobs[job_id]['completed_at'] = datetime.now().isoformat()
        logger.info(f"Job {job_id} completed successfully")
        
    except Exception as e:
        logger.error(f"Error in job {job_id}: {e}", exc_info=True)
        generation_jobs[job_id]['status'] = 'error'
        generation_jobs[job_id]['error'] = str(e)


@app.route('/')
def index():
    """Serve the main UI"""
    return render_template('index.html')


@app.route('/api/upload', methods=['POST'])
def upload_video():
    """Handle video upload"""
    try:
        if 'video' not in request.files:
            return jsonify({'error': 'No video file provided'}), 400
        
        file = request.files['video']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': f'File type not allowed. Allowed: {", ".join(ALLOWED_VIDEO_EXT)}'}), 400
        
        if file.content_length > MAX_FILE_SIZE:
            return jsonify({'error': 'File too large (max 500MB)'}), 400
        
        filename = secure_filename(file.filename)
        filepath = UPLOAD_FOLDER / filename
        file.save(str(filepath))
        
        logger.info(f"Video uploaded: {filepath}")
        return jsonify({
            'success': True,
            'filename': filename,
            'path': str(filepath)
        })
    
    except Exception as e:
        logger.error(f"Upload error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/generate', methods=['POST'])
def generate():
    """Start music generation"""
    try:
        data = request.get_json()
        video_path = data.get('video_path')
        
        if not video_path or not Path(video_path).exists():
            return jsonify({'error': 'Invalid video path'}), 400
        
        # Generate job ID
        job_id = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{Path(video_path).stem}"
        
        # Get parameters
        params = {
            'temperature': float(data.get('temperature', 1.2)),
            'top_k': int(data.get('top_k', 100)),
            'post_process': data.get('post_process', True)
        }
        
        # Validate parameters
        if not (0.1 <= params['temperature'] <= 2.0):
            return jsonify({'error': 'Temperature must be between 0.1 and 2.0'}), 400
        if not (10 <= params['top_k'] <= 150):
            return jsonify({'error': 'Top-k must be between 10 and 150'}), 400
        
        # Create job
        generation_jobs[job_id] = {
            'status': 'queued',
            'progress': 0,
            'video_path': video_path,
            'params': params,
            'created_at': datetime.now().isoformat(),
            'error': None
        }
        
        # Start generation in background thread
        thread = threading.Thread(
            target=generate_music_task,
            args=(job_id, video_path, 'checkpoints/best_model.pt', 'configs/default.yaml', params),
            daemon=True
        )
        thread.start()
        
        logger.info(f"Started generation job: {job_id}")
        return jsonify({'job_id': job_id, 'success': True})
    
    except Exception as e:
        logger.error(f"Generation error: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@app.route('/api/status/<job_id>')
def get_status(job_id):
    """Get job status"""
    if job_id not in generation_jobs:
        return jsonify({'error': 'Job not found'}), 404
    
    job = generation_jobs[job_id]
    return jsonify({
        'job_id': job_id,
        'status': job['status'],
        'progress': job['progress'],
        'error': job.get('error'),
        'created_at': job.get('created_at'),
        'completed_at': job.get('completed_at'),
        'wav_filename': job.get('wav_filename')
    })


@app.route('/api/download/<job_id>')
def download_audio(job_id):
    """Download generated audio"""
    if job_id not in generation_jobs:
        return jsonify({'error': 'Job not found'}), 404
    
    job = generation_jobs[job_id]
    if job['status'] != 'completed':
        return jsonify({'error': 'Generation not completed'}), 400
    
    wav_path = job.get('wav_path')
    if not wav_path or not Path(wav_path).exists():
        return jsonify({'error': 'Audio file not found'}), 404
    
    return send_file(
        wav_path,
        as_attachment=True,
        download_name=f"{job_id}_music.wav",
        mimetype='audio/wav'
    )


@app.route('/api/history')
def get_history():
    """Get generation history"""
    history = [
        {
            'job_id': job_id,
            'status': job['status'],
            'created_at': job.get('created_at'),
            'completed_at': job.get('completed_at'),
            'progress': job['progress'],
            'error': job.get('error')
        }
        for job_id, job in sorted(generation_jobs.items(), reverse=True)
    ]
    return jsonify({'history': history})


if __name__ == '__main__':
    logger.info("Starting XMusic UI Server")
    app.run(debug=True, host='0.0.0.0', port=5000)
