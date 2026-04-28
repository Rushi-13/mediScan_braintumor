import os
import io
import uuid
import base64
from datetime import datetime
from pathlib import Path
import traceback

import torch
import torch.nn as nn
import numpy as np
import cv2
from PIL import Image
from torchvision import models, transforms
from flask import Flask, render_template, request, jsonify, send_file

from config import Config
from model_handler import ModelHandler
from report_generator import ReportGenerator
from pdf_generator import PDFGenerator
from heatmap_generator import HeatmapGenerator


# ============================================================================
# Initialize Flask App
# ============================================================================

app = Flask(__name__)
app.config.from_object(Config)

# Global model instance
model_handler = None
report_gen = None
pdf_gen = None
heatmap_gen = None

# Cache for analysis results (for PDF download)
ANALYSIS_CACHE = {}


# ============================================================================
# Initialization
# ============================================================================

def init_app():
    """Initialize app on startup"""
    global model_handler, report_gen, pdf_gen, heatmap_gen
    
    try:
        print(f"Loading model from: {Config.MODEL_PATH}")
        print(f"Model file exists: {os.path.exists(Config.MODEL_PATH)}")
        
        model_handler = ModelHandler(
            model_path=Config.MODEL_PATH,
            device=Config.DEVICE
        )
        report_gen = ReportGenerator()
        pdf_gen = PDFGenerator()
        heatmap_gen = HeatmapGenerator()
        print("✓ Application initialized successfully")
    except Exception as e:
        print(f"✗ Initialization error: {str(e)}")
        print(f"Full traceback:")
        traceback.print_exc()
        model_handler = None


# ============================================================================
# Routes
# ============================================================================

@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html')


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok' if model_handler else 'error',
        'message': 'Model loaded' if model_handler else 'Model not loaded'
    })


@app.route('/api/analyze', methods=['POST'])
def analyze():
    """Analyze MRI image"""
    
    # Validate model
    if not model_handler:
        return jsonify({'error': 'Model not loaded'}), 500
    
    # Validate file upload
    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No image selected'}), 400
    
    # Extract patient info
    patient_name = request.form.get('patient_name', 'N/A').strip() or 'N/A'
    patient_age = request.form.get('patient_age', 'N/A').strip() or 'N/A'
    scan_date = request.form.get('scan_date', str(datetime.today().date())).strip()
    
    try:
        # Load image
        image = Image.open(file.stream).convert('RGB')
        
        # Run inference
        predicted_class, confidence, class_probs = model_handler.predict(image)
        
        # Generate heatmap
        heatmap_image = heatmap_gen.generate(image)
        
        # Generate report
        report_text = report_gen.generate(
            predicted_class=predicted_class,
            confidence=confidence,
            class_probs=class_probs,
            patient_name=patient_name,
            patient_age=patient_age,
            scan_date=scan_date
        )
        
        # Create analysis ID
        analysis_id = str(uuid.uuid4())
        
        # Cache for PDF download
        ANALYSIS_CACHE[analysis_id] = {
            'original_image': image,
            'heatmap_image': heatmap_image,
            'predicted_class': predicted_class,
            'confidence': confidence,
            'class_probs': class_probs,
            'report_text': report_text,
            'patient_name': patient_name,
            'patient_age': patient_age,
            'scan_date': scan_date,
        }
        
        # Prepare response
        return jsonify({
            'analysis_id': analysis_id,
            'predicted_class': predicted_class,
            'confidence': float(confidence),
            'class_probs': {k: float(v) for k, v in class_probs.items()},
            'class_info': model_handler.get_class_info(predicted_class),
            'report_text': report_text,
            'original_image': _image_to_base64(image.resize((224, 224))),
            'heatmap_image': _image_to_base64(heatmap_image),
        })
    
    except Exception as e:
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500


@app.route('/api/download-pdf', methods=['GET'])
def download_pdf():
    """Download PDF report"""
    analysis_id = request.args.get('analysis_id', '').strip()
    
    if not analysis_id or analysis_id not in ANALYSIS_CACHE:
        return jsonify({'error': 'Analysis not found'}), 404
    
    try:
        data = ANALYSIS_CACHE[analysis_id]
        
        # Generate PDF
        pdf_bytes = pdf_gen.generate(
            report_text=data['report_text'],
            predicted_class=data['predicted_class'],
            confidence=data['confidence'],
            class_probs=data['class_probs'],
            original_image=data['original_image'],
            heatmap_image=data['heatmap_image'],
            patient_name=data['patient_name'],
            patient_age=data['patient_age'],
            scan_date=data['scan_date'],
        )
        
        filename = f"MediScan_{data['predicted_class']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        return send_file(
            io.BytesIO(pdf_bytes),
            mimetype='application/pdf',
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        return jsonify({'error': f'PDF generation failed: {str(e)}'}), 500


# ============================================================================
# Utilities
# ============================================================================

def _image_to_base64(image: Image.Image) -> str:
    """Convert PIL image to base64 data URL"""
    buf = io.BytesIO()
    image.save(buf, format='PNG')
    encoded = base64.b64encode(buf.getvalue()).decode('utf-8')
    return f'data:image/png;base64,{encoded}'


# ============================================================================
# Error Handlers
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def server_error(error):
    return jsonify({'error': 'Server error'}), 500


# ============================================================================
# Main
# ============================================================================

if __name__ == '__main__':
    init_app()
    app.run(host='0.0.0.0', port=5002, debug=False)
