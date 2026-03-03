// Global state
let currentVideoPath = null;
let currentJobId = null;
let statusPollInterval = null;

// DOM elements
const uploadArea = document.getElementById('uploadArea');
const videoInput = document.getElementById('videoInput');
const uploadedFile = document.getElementById('uploadedFile');
const filename = document.getElementById('filename');
const changeVideoBtn = document.getElementById('changeVideo');
const temperatureSlider = document.getElementById('temperature');
const topKSlider = document.getElementById('topK');
const tempValue = document.getElementById('tempValue');
const topKValue = document.getElementById('topKValue');
const generateBtn = document.getElementById('generateBtn');
const progressSection = document.getElementById('progressSection');
const progressFill = document.getElementById('progressFill');
const progressText = document.getElementById('progressText');
const statusInfo = document.getElementById('statusInfo');
const resultsSection = document.getElementById('resultsSection');
const historySection = document.getElementById('historySection');
const errorSection = document.getElementById('errorSection');
const videoPlayer = document.getElementById('videoPlayer');
const videoSource = document.getElementById('videoSource');
const audioPlayer = document.getElementById('audioPlayer');
const audioSource = document.getElementById('audioSource');
const finalVideoPlayer = document.getElementById('finalVideoPlayer');
const finalVideoSource = document.getElementById('finalVideoSource');
const downloadVideoBtn = document.getElementById('downloadVideoBtn');
const downloadAudioBtn = document.getElementById('downloadAudioBtn');
const syncPlayBtn = document.getElementById('syncPlayBtn');
const generateAnotherBtn = document.getElementById('generateAnotherBtn');
const errorMessage = document.getElementById('errorMessage');
const dismissErrorBtn = document.getElementById('dismissErrorBtn');

// Event listeners
uploadArea.addEventListener('click', () => videoInput.click());
uploadArea.addEventListener('dragover', handleDragOver);
uploadArea.addEventListener('dragleave', handleDragLeave);
uploadArea.addEventListener('drop', handleDrop);

videoInput.addEventListener('change', handleVideoSelect);
changeVideoBtn.addEventListener('click', () => videoInput.click());

temperatureSlider.addEventListener('input', (e) => {
    tempValue.textContent = parseFloat(e.target.value).toFixed(1);
});

topKSlider.addEventListener('input', (e) => {
    topKValue.textContent = e.target.value;
});

generateBtn.addEventListener('click', handleGenerate);
downloadVideoBtn.addEventListener('click', handleDownloadVideo);
downloadAudioBtn.addEventListener('click', handleDownloadAudio);
syncPlayBtn.addEventListener('click', handleSyncPlay);
generateAnotherBtn.addEventListener('click', handleGenerateAnother);
dismissErrorBtn.addEventListener('click', hideError);

// File upload handlers
function handleDragOver(e) {
    e.preventDefault();
    e.stopPropagation();
    uploadArea.classList.add('drag-over');
}

function handleDragLeave(e) {
    e.preventDefault();
    e.stopPropagation();
    uploadArea.classList.remove('drag-over');
}

function handleDrop(e) {
    e.preventDefault();
    e.stopPropagation();
    uploadArea.classList.remove('drag-over');
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        videoInput.files = files;
        handleVideoSelect();
    }
}

async function handleVideoSelect() {
    const file = videoInput.files[0];
    if (!file) return;

    // Validate file
    const allowedExts = ['mp4', 'avi', 'mov', 'mkv', 'flv', 'wmv'];
    const fileExt = file.name.split('.').pop().toLowerCase();
    if (!allowedExts.includes(fileExt)) {
        showError(`Invalid file type. Allowed: ${allowedExts.join(', ')}`);
        return;
    }

    if (file.size > 500 * 1024 * 1024) {
        showError('File too large (max 500MB)');
        return;
    }

    // Upload file
    const formData = new FormData();
    formData.append('video', file);

    try {
        filename.textContent = file.name;
        uploadedFile.classList.remove('hidden');
        uploadArea.classList.add('hidden');

        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        if (response.ok) {
            currentVideoPath = data.path;
            generateBtn.disabled = false;
            videoSource.src = URL.createObjectURL(file);
            videoPlayer.load();
        } else {
            showError(data.error || 'Upload failed');
            resetUpload();
        }
    } catch (error) {
        showError(`Upload failed: ${error.message}`);
        resetUpload();
    }
}

function resetUpload() {
    currentVideoPath = null;
    videoInput.value = '';
    uploadArea.classList.remove('hidden');
    uploadedFile.classList.add('hidden');
    generateBtn.disabled = true;
}

// Generation handler
async function handleGenerate() {
    if (!currentVideoPath) {
        showError('Please upload a video first');
        return;
    }

    const temperature = parseFloat(temperatureSlider.value);
    const topK = parseInt(topKSlider.value);
    const postProcess = document.getElementById('postProcess').checked;

    try {
        generateBtn.disabled = true;
        hideError();
        showProgressSection();

        const response = await fetch('/api/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                video_path: currentVideoPath,
                temperature,
                top_k: topK,
                post_process: postProcess
            })
        });

        const data = await response.json();
        if (response.ok) {
            currentJobId = data.job_id;
            pollStatus();
        } else {
            showError(data.error || 'Generation failed');
            generateBtn.disabled = false;
            hideProgressSection();
        }
    } catch (error) {
        showError(`Generation request failed: ${error.message}`);
        generateBtn.disabled = false;
        hideProgressSection();
    }
}

// Poll for job status
function pollStatus() {
    if (statusPollInterval) clearInterval(statusPollInterval);

    statusPollInterval = setInterval(async () => {
        try {
            const response = await fetch(`/api/status/${currentJobId}`);
            const data = await response.json();

            if (response.ok) {
                updateProgress(data.progress, data.status);
                statusInfo.textContent = getStatusMessage(data.status);

                if (data.status === 'completed') {
                    clearInterval(statusPollInterval);
                    showResults(data);
                    generateBtn.disabled = false;
                } else if (data.status === 'error') {
                    clearInterval(statusPollInterval);
                    showError(data.error || 'Generation failed');
                    generateBtn.disabled = false;
                    hideProgressSection();
                }
            }
        } catch (error) {
            console.error('Status poll error:', error);
        }
    }, 1000);
}

function updateProgress(progress, status) {
    progressFill.style.width = progress + '%';
    progressText.textContent = `${progress}% - ${status}`;
}

function getStatusMessage(status) {
    const messages = {
        queued: '⏳ Queued - waiting to start...',
        processing: '🎬 Processing video and extracting dance features...',
        completed: '✓ Generation completed!',
        error: '✗ Generation failed'
    };
    return messages[status] || status;
}

// Show results
async function showResults(jobData) {
    hideProgressSection();

    // Populate results
    document.getElementById('infoTemp').textContent = temperatureSlider.value;
    document.getElementById('infoTopK').textContent = topKSlider.value;
    document.getElementById('infoTime').textContent = new Date(jobData.completed_at).toLocaleString();
    document.getElementById('infoJobId').textContent = jobData.job_id;

    // Set audio source
    if (jobData.wav_filename) {
        audioSource.src = `/api/download-audio/${currentJobId}`;
        audioPlayer.load();
    }

    // Set final video source (video with merged audio)
    if (jobData.video_filename) {
        finalVideoSource.src = `/api/download-video/${currentJobId}`;
        finalVideoPlayer.load();
        document.getElementById('finalVideoStatus').textContent = '✓ Video with music ready to download!';
    } else {
        document.getElementById('finalVideoStatus').textContent = '⚠️ Video merge not available, but audio file is ready';
    }

    resultsSection.classList.remove('hidden');
    loadHistory();
}

// Sync playback
function handleSyncPlay() {
    const videoTime = videoPlayer.currentTime;
    audioPlayer.currentTime = videoTime;
    
    videoPlayer.play();
    audioPlayer.play();

    syncPlayBtn.textContent = '⏸️ Stop Sync';
    const stopSync = () => {
        syncPlayBtn.textContent = '🔄 Play Together (Sync)';
        videoPlayer.removeEventListener('play', preventAudioStop);
        audioPlayer.removeEventListener('play', preventVideoStop);
    };

    const preventAudioStop = () => {
        if (!audioPlayer.paused && videoPlayer.paused) audioPlayer.pause();
    };
    const preventVideoStop = () => {
        if (!videoPlayer.paused && audioPlayer.paused) videoPlayer.pause();
    };

    videoPlayer.addEventListener('play', preventAudioStop);
    audioPlayer.addEventListener('play', preventVideoStop);

    syncPlayBtn.onclick = () => {
        videoPlayer.pause();
        audioPlayer.pause();
        stopSync();
        syncPlayBtn.onclick = null;
        syncPlayBtn.addEventListener('click', handleSyncPlay);
    };
}

// Download video with new audio
function handleDownloadVideo() {
    if (!currentJobId) return;
    const link = document.createElement('a');
    link.href = `/api/download-video/${currentJobId}`;
    link.download = `generated_music_${currentJobId}.mp4`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

// Download audio only
function handleDownloadAudio() {
    if (!currentJobId) return;
    const link = document.createElement('a');
    link.href = `/api/download-audio/${currentJobId}`;
    link.download = `generated_music_${currentJobId}.wav`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

// Generate another
function handleGenerateAnother() {
    resultsSection.classList.add('hidden');
    videoPlayer.pause();
    audioPlayer.pause();
    generateBtn.disabled = false;
    generateBtn.textContent = 'Generate Music';
}

// UI helpers
function showProgressSection() {
    progressSection.classList.remove('hidden');
    resultsSection.classList.add('hidden');
    errorSection.classList.add('hidden');
    historySection.classList.add('hidden');
}

function hideProgressSection() {
    progressSection.classList.add('hidden');
}

function showError(message) {
    errorMessage.textContent = message;
    errorSection.classList.remove('hidden');
    resultsSection.classList.add('hidden');
    progressSection.classList.add('hidden');
}

function hideError() {
    errorSection.classList.add('hidden');
}

// Load history
async function loadHistory() {
    try {
        const response = await fetch('/api/history');
        const data = await response.json();
        
        if (data.history && data.history.length > 0) {
            historySection.classList.remove('hidden');
            const historyList = document.getElementById('historyList');
            historyList.innerHTML = data.history
                .slice(0, 5)
                .map(item => `
                    <div class="history-item ${item.status}">
                        <div class="history-info">
                            <div>${item.job_id}</div>
                            <small class="history-time">${new Date(item.created_at).toLocaleString()}</small>
                        </div>
                        <span class="history-status ${item.status}">${item.status.toUpperCase()}</span>
                    </div>
                `)
                .join('');
        }
    } catch (error) {
        console.error('History load error:', error);
    }
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadHistory();
});
