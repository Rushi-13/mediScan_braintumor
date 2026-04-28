# MediScan Web App - Complete from Scratch

A modern web application for brain tumor detection using deep learning.

**Complete Stack:** Flask API + HTML/CSS/JavaScript + PyTorch

## ✨ Features

- 🧠 **DenseNet121 Model** - Deep learning inference
- 🔍 **Tumor Classification** - 4 classes (Glioma, Meningioma, No Tumor, Pituitary)
- 📊 **Probability Distribution** - Class-wise confidence scores
- 🔥 **Heatmap Visualization** - Attention-based overlay
- 📄 **Medical Reports** - Detailed analysis text
- 📥 **PDF Export** - Professional PDF report generation
- 🎨 **Modern UI** - Responsive design, clean interface
- 💻 **Professional Styling** - Production-ready CSS

## 📁 Project Structure

```
MediScan-Web-App/
├── app.py                    # Main Flask application
├── config.py                 # Configuration settings
├── model_handler.py          # Model loading & inference
├── heatmap_generator.py      # Heatmap visualization
├── report_generator.py       # Text report generation
├── pdf_generator.py          # PDF report generation
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── templates/
│   └── index.html           # Web interface
└── static/
    ├── style.css            # Professional styling
    └── script.js            # Frontend logic
```

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.8+
- Virtual environment (optional but recommended)

### 2. Install Dependencies

```bash
cd MediScan-Web-App
pip install -r requirements.txt
```

### 3. Run Application

```bash
python app.py
```

The app will start on: **http://127.0.0.1:5002**

### 4. Use the Web Interface

1. Enter patient information (optional)
2. Upload MRI image (JPG or PNG)
3. Click **Analyze MRI**
4. View results:
   - Predicted tumor type
   - Confidence percentage
   - Class probabilities
   - Original + heatmap images
   - Medical report
5. Download PDF report

## 🔧 Configuration

### Basic Configuration

Edit `config.py` to customize:

```python
MODEL_PATH          # Path to best_densenet_model.pth
DEVICE              # 'cuda' or 'cpu'
PORT                # Server port (default 5002)
MAX_CONTENT_LENGTH  # Max upload size
```

### 🤖 LLM Integration (Optional - Gemini API)

For AI-powered medical report generation using Google Gemini:

1. **Get API Key:**
   - Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
   - Click "Create API Key"
   - Copy your key

2. **Add to `.env` file:**
   ```
   GEMINI_API_KEY=your_actual_api_key_here
   ```

3. **Restart the app** — Reports will now be generated using Gemini LLM

**Without API Key:** App uses template-based fallback reports (still works fine)

## 📊 Model Details

- **Architecture:** DenseNet121
- **Input Size:** 224 × 224 pixels
- **Classes:** 
  - Glioma (High severity)
  - Meningioma (Moderate)
  - No Tumor (None)
  - Pituitary (Moderate)
- **Accuracy:** ~94%+
- **Device:** Auto-detects CUDA if available, falls back to CPU

## 🎯 API Endpoints

### Analysis
```
POST /api/analyze
Content-Type: multipart/form-data

Parameters:
- image (file): MRI image
- patient_name (str): Patient name
- patient_age (str): Patient age
- scan_date (str): Scan date

Response: JSON with prediction & images
```

### Download PDF
```
GET /api/download-pdf?analysis_id=<UUID>

Returns: PDF file
```

### Health Check
```
GET /api/health

Response: JSON status
```

## 📝 Report Contents

Generated reports include:
- Patient information
- Prediction results with confidence
- Class probability distribution
- Original MRI image
- Heatmap overlay
- Detailed analysis
- Recommendations
- Disclaimers

## ⚖️ Disclaimer

⚠️ **For Educational & Research Purposes Only**

This system is NOT for clinical use. It is provided:
- Without any medical certification
- Without warranties
- As a learning tool only
- Must be validated by professionals

**Always consult qualified healthcare professionals for actual diagnosis.**

## 🛠️ Technical Stack

- **Backend:** Python, Flask
- **ML:** PyTorch, TorchVision
- **Frontend:** HTML5, CSS3, JavaScript (Vanilla)
- **PDF:** ReportLab
- **Vision:** OpenCV, NumPy, Pillow

## 📦 File Sizes

- Model: ~30-50 MB (best_densenet_model.pth)
- App: ~5 MB (dependencies vary)
- Max upload: 16 MB

## 🐛 Troubleshooting

**Model not found:**
```
Error: Model weights not found at 'best_densenet_model.pth'
→ Ensure best_densenet_model.pth is in parent directory
```

**CUDA not available:**
```
→ App automatically falls back to CPU (slower)
→ Install torch with CUDA support for GPU acceleration
```

**Port already in use:**
```
→ Edit config.py PORT setting
→ Or kill process using port 5002
```

## 💡 Tips

- Use high-quality MRI images (JPG/PNG)
- Resize images to 224×224 for consistency
- PDF reports are generated server-side
- Results cached for 24 hours
- Supports batch operations via API

## 👨‍💼 Development

Built from scratch with:
- Clean code architecture
- Separation of concerns
- Comprehensive error handling
- Professional styling
- Responsive design
- Production-ready structure

## 📄 License

For educational and research purposes only.

---

**Created:** 2024 | **Version:** 1.0 | **Status:** Production Ready
