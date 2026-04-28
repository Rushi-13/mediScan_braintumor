"""
Report Generator - Create medical reports using Google Gemini LLM
"""

import os
from datetime import datetime
from functools import lru_cache

import google.generativeai as genai
from model_handler import CLASS_INFO
from config import Config

# Configure Gemini
if Config.GEMINI_API_KEY:
    genai.configure(api_key=Config.GEMINI_API_KEY)


GEMINI_MODEL_CANDIDATES = [
    "gemini-2.0-flash",
    "gemini-1.5-flash",
    "gemini-1.5-flash-latest",
]


@lru_cache(maxsize=1)
def _discover_available_models() -> list:
    """Return available Gemini model names that support generateContent."""
    discovered = []
    try:
        for m in genai.list_models():
            methods = getattr(m, "supported_generation_methods", []) or []
            if "generateContent" in methods:
                name = getattr(m, "name", "")
                if name:
                    discovered.append(name.replace("models/", ""))
    except Exception:
        return []
    return discovered


class ReportGenerator:
    """Generate structured medical reports using LLM"""
    
    def generate(self, predicted_class: str, confidence: float, class_probs: dict,
                 patient_name: str = 'N/A', patient_age: str = 'N/A',
                 scan_date: str = None) -> str:
        """
        Generate medical report using Google Gemini LLM with fallback
        
        Args:
            predicted_class: Predicted tumor class
            confidence: Prediction confidence (0-1)
            class_probs: Dictionary of class probabilities
            patient_name: Patient name
            patient_age: Patient age
            scan_date: Scan date
        
        Returns:
            Formatted report text
        """
        if scan_date is None:
            scan_date = str(datetime.today().date())
        
        # Try LLM first if API key available
        if Config.GEMINI_API_KEY:
            llm_report = self._generate_llm_report(
                predicted_class, confidence, class_probs, 
                patient_name, patient_age, scan_date
            )
            if llm_report:
                return llm_report
        
        # Fallback to template-based report
        return self._fallback_report(predicted_class, confidence, class_probs, 
                                     patient_name, patient_age, scan_date)
    
    def _generate_llm_report(self, predicted_class: str, confidence: float, 
                            class_probs: dict, patient_name: str, 
                            patient_age: str, scan_date: str) -> str:
        """Generate report using Gemini LLM"""
        
        prob_text = '\n'.join(
            [f"  - {cls}: {prob*100:.2f}%" 
             for cls, prob in sorted(class_probs.items(), key=lambda x: -x[1])]
        )
        
        prompt = f"""
You are an expert neuroradiology AI assistant. Based on a deep learning analysis of a brain MRI scan,
generate a structured, professional medical report. Be informative but note this is AI-assisted analysis only.

=== SCAN ANALYSIS RESULTS ===
Patient Name: {patient_name}
Patient Age: {patient_age}
Scan Date: {scan_date}
Model Architecture: DenseNet121 (Transfer Learning, fine-tuned on Brain Tumor MRI Dataset)
Predicted Diagnosis: {predicted_class}
Confidence: {confidence*100:.2f}%

Class Probabilities:
{prob_text}

=== REPORT FORMAT ===
Generate a report with the following clearly labeled sections:

1. EXECUTIVE SUMMARY
   - One paragraph summary of findings

2. DIAGNOSIS
   - Predicted class and what it means clinically
   - Confidence interpretation

3. DIFFERENTIAL ANALYSIS
   - Brief mention of other considered diagnoses with their probabilities

4. TUMOR CHARACTERISTICS (if applicable)
   - Location, typical behavior, malignancy potential

5. CLINICAL SIGNIFICANCE
   - What this finding typically means for a patient

6. RECOMMENDED NEXT STEPS
   - Suggested follow-up procedures (e.g., contrast MRI, biopsy, neurology consultation)

7. DISCLAIMER
   - Standard AI disclaimer: this report is for educational/research purposes only and must be reviewed by a licensed medical professional.

Keep the tone professional and clinical. Do not use markdown formatting like ** or ##. Use plain text with section numbers as shown above.
"""
        
        # Try discovered models first, then static candidates
        last_error = None
        discovered_models = _discover_available_models()
        
        # Prioritize flash models
        prioritized = []
        for m in discovered_models:
            if "gemini" in m.lower() and "flash" in m.lower():
                prioritized.append(m)
        for m in discovered_models:
            if m not in prioritized:
                prioritized.append(m)
        for m in GEMINI_MODEL_CANDIDATES:
            if m not in prioritized:
                prioritized.append(m)
        
        for model_name in prioritized:
            try:
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(prompt)
                if getattr(response, "text", None):
                    return response.text
            except Exception as e:
                last_error = f"{type(e).__name__}: {e}"
                continue
        
        # Log error but don't crash
        error_msg = (
            "LLM generation failed. Check API key, billing, and network connection. "
            f"Last error: {last_error}"
        )
        print(f"Warning: {error_msg}")
        return None
    
    def _fallback_report(self, predicted_class: str, confidence: float, 
                        class_probs: dict, patient_name: str = 'N/A', 
                        patient_age: str = 'N/A', scan_date: str = None) -> str:
        """Fallback report when Gemini API is unavailable"""
        
        info = CLASS_INFO.get(predicted_class, {})
        prob_text = '\n'.join([f'  • {k}: {v*100:.2f}%' 
                               for k, v in sorted(class_probs.items(), key=lambda x: -x[1])])
        
        report = f"""
{'='*80}
MEDISCAN - BRAIN MRI ANALYSIS REPORT
{'='*80}

PATIENT INFORMATION
{'-'*80}
Name:                    {patient_name}
Age:                     {patient_age}
Scan Date:               {scan_date}
Report Generated:        {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Report ID:               {datetime.now().strftime('%Y%m%d%H%M%S')}

ANALYSIS RESULTS
{'-'*80}
Predicted Diagnosis:     {predicted_class}
Confidence Level:        {confidence*100:.2f}%
Severity Assessment:     {info.get('severity', 'N/A')}

DIAGNOSIS DESCRIPTION
{'-'*80}
{info.get('description', 'No description available')}

CLASS PROBABILITY DISTRIBUTION
{'-'*80}
{prob_text}

CLINICAL INTERPRETATION
{'-'*80}
Based on deep learning analysis of the provided MRI scan:

• The model identified {predicted_class} with {confidence*100:.2f}% confidence
• This is the highest probability among all tumor classes
• The analysis includes assessment of all tumor types

RECOMMENDATIONS
{'-'*80}
1. This AI analysis is for informational purposes only
2. Results should be reviewed by qualified radiologists
3. Clinical correlation with patient symptoms is essential
4. Professional medical evaluation is required for diagnosis
5. Further imaging or tests may be warranted

MODEL INFORMATION
{'-'*80}
Architecture:            DenseNet121
Input Resolution:        224 x 224 pixels
Training Dataset:        Brain Tumor MRI Dataset
Model Accuracy:          ~94%+ (on validation set)

DISCLAIMER
{'-'*80}
⚠️  This report is generated by an AI system for research and educational 
purposes only. It is NOT approved for clinical diagnosis. Results must be 
validated by professional medical personnel. The system is provided "AS-IS" 
without warranties. Always consult qualified healthcare professionals for 
medical decisions.

{'='*80}
MediScan Web Application | For Educational & Research Use Only
{'='*80}
""".strip()
        
        return report
