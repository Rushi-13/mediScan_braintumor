/* ============================================================================
   MEDISCAN WEB APP - JAVASCRIPT
   ============================================================================ */

// Constants
const CLASS_NAMES = ['Glioma', 'Meningioma', 'No Tumor', 'Pituitary'];

const CLASS_ICONS = {
    'Glioma': '🔴',
    'Meningioma': '🟠',
    'No Tumor': '🟢',
    'Pituitary': '🟡'
};

// DOM Elements
const fileInput = document.getElementById('fileInput');
const previewImage = document.getElementById('previewImage');
const analyzeBtn = document.getElementById('analyzeBtn');
const statusMsg = document.getElementById('statusMsg');
const scanDate = document.getElementById('scanDate');

const resultsPlaceholder = document.getElementById('resultsPlaceholder');
const resultsContainer = document.getElementById('resultsContainer');
const downloadBtn = document.getElementById('downloadBtn');
const resetBtn = document.getElementById('resetBtn');

// State
let currentAnalysisId = null;

// ============================================================================
// Initialization
// ============================================================================

document.addEventListener('DOMContentLoaded', () => {
    // Set today's date
    scanDate.valueAsDate = new Date();

    // File input
    fileInput.addEventListener('change', handleFileSelect);
    document.querySelector('.file-drop-area').addEventListener('click', () => fileInput.click());

    // Drag and drop
    setupDragDrop();

    // Buttons
    analyzeBtn.addEventListener('click', analyzeImage);
    downloadBtn.addEventListener('click', downloadReport);
    resetBtn.addEventListener('click', resetAnalysis);
});

// ============================================================================
// File Handling
// ============================================================================

function handleFileSelect(event) {
    const file = event.target.files[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (e) => {
        previewImage.src = e.target.result;
        previewImage.classList.remove('hidden');
        analyzeBtn.disabled = false;
        statusMsg.textContent = '';
    };
    reader.readAsDataURL(file);
}

function setupDragDrop() {
    const dropArea = document.querySelector('.file-drop-area');
    
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropArea.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        dropArea.addEventListener(eventName, () => {
            dropArea.style.backgroundColor = 'rgba(15, 110, 86, 0.1)';
        });
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropArea.addEventListener(eventName, () => {
            dropArea.style.backgroundColor = '';
        });
    });

    dropArea.addEventListener('drop', (e) => {
        const files = e.dataTransfer.files;
        fileInput.files = files;
        handleFileSelect({ target: { files } });
    });
}

// ============================================================================
// Analysis
// ============================================================================

async function analyzeImage() {
    const file = fileInput.files[0];
    if (!file) return;

    analyzeBtn.disabled = true;
    statusMsg.textContent = '🔍 Analyzing MRI scan...';
    statusMsg.classList.remove('error', 'success');

    const formData = new FormData();
    formData.append('image', file);
    formData.append('patient_name', document.getElementById('patientName').value);
    formData.append('patient_age', document.getElementById('patientAge').value);
    formData.append('scan_date', scanDate.value);

    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Analysis failed');
        }

        const data = await response.json();
        currentAnalysisId = data.analysis_id;
        displayResults(data);
        statusMsg.textContent = '✓ Analysis complete';
        statusMsg.classList.add('success');

    } catch (error) {
        statusMsg.textContent = `✗ ${error.message}`;
        statusMsg.classList.add('error');
    } finally {
        analyzeBtn.disabled = false;
    }
}

// ============================================================================
// Display Results
// ============================================================================

function displayResults(data) {
    const { predicted_class, confidence, class_probs, class_info, report_text, original_image, heatmap_image } = data;

    // Update prediction
    document.getElementById('predictionIcon').textContent = CLASS_ICONS[predicted_class] || '🔵';
    document.getElementById('predictionClass').textContent = predicted_class;
    document.getElementById('predictionDescription').textContent = class_info.description || '';
    document.getElementById('confidence').textContent = (confidence * 100).toFixed(2) + '%';
    document.getElementById('severity').textContent = class_info.severity || 'Unknown';

    // Update probabilities
    const probBox = document.getElementById('probabilitiesBox');
    probBox.innerHTML = '';
    
    Object.entries(class_probs)
        .sort((a, b) => b[1] - a[1])
        .forEach(([name, prob]) => {
            const row = document.createElement('div');
            row.className = 'probability-row';
            
            const label = document.createElement('span');
            label.className = 'prob-label';
            label.textContent = name;
            
            const barContainer = document.createElement('div');
            barContainer.className = 'prob-bar';
            
            const fill = document.createElement('div');
            fill.className = 'prob-fill';
            fill.style.width = (prob * 100) + '%';
            fill.textContent = (prob * 100).toFixed(1) + '%';
            
            barContainer.appendChild(fill);
            row.appendChild(label);
            row.appendChild(barContainer);
            probBox.appendChild(row);
        });

    // Update images
    document.getElementById('originalImage').src = original_image;
    document.getElementById('heatmapImage').src = heatmap_image;

    // Update report
    document.getElementById('reportText').textContent = report_text;

    // Show results
    resultsPlaceholder.classList.add('hidden');
    resultsContainer.classList.remove('hidden');

    // Scroll to results
    resultsContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ============================================================================
// Download PDF
// ============================================================================

function downloadReport() {
    if (!currentAnalysisId) {
        statusMsg.textContent = '✗ No analysis to download';
        statusMsg.classList.add('error');
        return;
    }

    const url = `/api/download-pdf?analysis_id=${encodeURIComponent(currentAnalysisId)}`;
    const link = document.createElement('a');
    link.href = url;
    link.click();
}

// ============================================================================
// Reset
// ============================================================================

function resetAnalysis() {
    fileInput.value = '';
    previewImage.src = '';
    previewImage.classList.add('hidden');
    document.getElementById('patientName').value = '';
    document.getElementById('patientAge').value = '';
    scanDate.valueAsDate = new Date();
    statusMsg.textContent = '';
    analyzeBtn.disabled = true;
    currentAnalysisId = null;
    resultsContainer.classList.add('hidden');
    resultsPlaceholder.classList.remove('hidden');
}
