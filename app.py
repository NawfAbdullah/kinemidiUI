"""Flask web UI for Dance-to-Music Generation"""

import os
import logging
from pathlib import Path
from datetime import datetime
import json
from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
import threading

from src.audio_video_utils import sync_audio_video_lengths, process_video_with_generated_audio
# Heavy imports deferred to avoid startup issues with PyTorch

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
    """Background task for music generation using complete pipeline"""
    try:
        # Import here to avoid startup issues
        from generate_complete import CompleteGenerationPipeline
        
        generation_jobs[job_id]['status'] = 'processing'
        generation_jobs[job_id]['progress'] = 0
        
        logger.info(f"Starting generation for job {job_id}")
        
        # Create pipeline (with background synthesis)
        pipeline = CompleteGenerationPipeline(model_path, config_path)
        
        logger.info(f"Generating music from video: {video_path}")
        generation_jobs[job_id]['progress'] = 10
        
        # Generate complete music (melody + arrangement + synthesis + background)
        results = pipeline.generate_complete_music(
            video_path=str(video_path),
            output_dir=str(OUTPUT_FOLDER),
            arrangement_style='balanced',
            drum_pattern='pop_4_4',
            tempo=120,
            temperature=params['temperature'],
            top_k=params['top_k'],
            post_process=params.get('post_process', True),
            apply_advanced_audio=True,
            sync_with_video=True,
            add_background=True,
            background_style='default'
        )
        
        generation_jobs[job_id]['progress'] = 85
        
        # Get the final audio file
        final_audio = results.get('final_audio')
        if not final_audio or not Path(final_audio).exists():
            raise Exception("Audio generation failed")
        
        logger.info(f"✓ Audio generated: {final_audio}")
        generation_jobs[job_id]['wav_path'] = final_audio
        generation_jobs[job_id]['wav_filename'] = Path(final_audio).name
        
        # ========== MERGE AUDIO WITH VIDEO ==========
        logger.info("Merging generated audio with video...")
        generation_jobs[job_id]['progress'] = 90
        
        try:
            final_video_path = OUTPUT_FOLDER / f"{job_id}_with_music.mp4"
            
            if process_video_with_generated_audio(str(video_path), final_audio, str(final_video_path)):
                logger.info(f"✓ Video with audio created: {final_video_path}")
                generation_jobs[job_id]['video_path'] = str(final_video_path)
                generation_jobs[job_id]['video_filename'] = final_video_path.name
            else:
                logger.warning("Failed to merge audio with video, but WAV is available")
                generation_jobs[job_id]['error'] = "Video merge failed, WAV available"
        except Exception as video_error:
            logger.warning(f"Video merge error: {video_error}")
            generation_jobs[job_id]['error'] = f"Video merge failed: {video_error}"
        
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
        'wav_filename': job.get('wav_filename'),
        'video_filename': job.get('video_filename')
    })


@app.route('/api/download/<job_id>')
def download_audio(job_id):
    """Download generated audio or video"""
    if job_id not in generation_jobs:
        return jsonify({'error': 'Job not found'}), 404
    
    job = generation_jobs[job_id]
    if job['status'] != 'completed':
        return jsonify({'error': 'Generation not completed'}), 400
    
    # Try to download video first (if merged successfully)
    video_path = job.get('video_path')
    if video_path and Path(video_path).exists():
        return send_file(
            video_path,
            as_attachment=True,
            download_name=job.get('video_filename', f"{job_id}_with_music.mp4"),
            mimetype='video/mp4'
        )
    
    # Fall back to WAV if video not available
    wav_path = job.get('wav_path')
    if not wav_path or not Path(wav_path).exists():
        return jsonify({'error': 'Audio/video file not found'}), 404
    
    return send_file(
        wav_path,
        as_attachment=True,
        download_name=f"{job_id}_music.wav",
        mimetype='audio/wav'
    )


@app.route('/api/download-video/<job_id>')
def download_video(job_id):
    """Download video with new audio"""
    if job_id not in generation_jobs:
        return jsonify({'error': 'Job not found'}), 404
    
    job = generation_jobs[job_id]
    if job['status'] != 'completed':
        return jsonify({'error': 'Generation not completed'}), 400
    
    video_path = job.get('video_path')
    if not video_path or not Path(video_path).exists():
        return jsonify({'error': 'Video file not found'}), 404
    
    return send_file(
        video_path,
        as_attachment=True,
        download_name=job.get('video_filename', f"{job_id}_with_music.mp4"),
        mimetype='video/mp4'
    )


@app.route('/api/download-audio/<job_id>')
def download_wav(job_id):
    """Download audio only"""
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
