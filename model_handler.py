"""
Model Handler - Load and run inference on DenseNet121
"""

import os
import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
import numpy as np


CLASS_NAMES = ['Glioma', 'Meningioma', 'No Tumor', 'Pituitary']

# 15-class brain tumor classification (exact naming from project)
EXTENDED_CLASS_NAMES = [
    'Astrocytoma',
    'Craniopharyngioma',
    'Ependymoma',
    'Ganglioglioma',
    'Germinoma',
    'Glioblastoma',
    'Medulloblastoma',
    'Meningioma',
    'Neurocytoma',
    'No Tumor',
    'Oligodendroglioma',
    'Pilocytic Astrocytoma',
    'Pineoblastoma',
    'Pituitary Adenoma',
    'Schwannoma'
]

CLASS_INFO = {
    'Glioma': {
        'severity': 'High',
        'description': 'Gliomas are tumors originating from glial cells. They require immediate professional evaluation.'
    },
    'Meningioma': {
        'severity': 'Moderate',
        'description': 'Meningiomas arise from meninges membranes. Most are benign and slow-growing.'
    },
    'No Tumor': {
        'severity': 'None',
        'description': 'No tumorous growth detected. The scan appears normal.'
    },
    'Pituitary': {
        'severity': 'Moderate',
        'description': 'Pituitary tumors form in the pituitary gland. Most are benign adenomas.'
    },
    'Astrocytoma': {
        'severity': 'High',
        'description': 'Astrocytomas arise from astrocytes. Grade and severity vary; professional evaluation critical.'
    },
    'Craniopharyngioma': {
        'severity': 'Moderate',
        'description': 'Benign tumor near the pituitary gland. May affect hormone levels.'
    },
    'Ependymoma': {
        'severity': 'High',
        'description': 'Tumor arising from ependymal cells. Often in ventricles. Requires oncology evaluation.'
    },
    'Ganglioglioma': {
        'severity': 'Moderate',
        'description': 'Mixed tumor with both neuronal and glial components. Often low-grade.'
    },
    'Germinoma': {
        'severity': 'High',
        'description': 'Germ cell tumor, usually in pineal region. Requires radiation/chemotherapy.'
    },
    'Glioblastoma': {
        'severity': 'Critical',
        'description': 'Glioblastoma (Grade IV) is the most aggressive brain tumor. Immediate neurosurgery consultation required.'
    },
    'Medulloblastoma': {
        'severity': 'Critical',
        'description': 'Highly aggressive pediatric tumor. Requires immediate oncology/neurosurgery intervention.'
    },
    'Neurocytoma': {
        'severity': 'Low',
        'description': 'Benign neuronal tumor, usually central neurocytoma. Slow-growing.'
    },
    'Oligodendroglioma': {
        'severity': 'Moderate',
        'description': 'Oligodendrogliomas grow from oligodendrocytes. Often slower-growing than other gliomas.'
    },
    'Pilocytic Astrocytoma': {
        'severity': 'Low',
        'description': 'Grade I astrocytoma, usually benign. Often in cerebellum of children.'
    },
    'Pineoblastoma': {
        'severity': 'High',
        'description': 'Malignant tumor of pineal gland. Requires aggressive treatment.'
    },
    'Pituitary Adenoma': {
        'severity': 'Low',
        'description': 'Benign tumor of the pituitary gland. Often manageable with medication or surgery.'
    },
    'Schwannoma': {
        'severity': 'Moderate',
        'description': 'Benign tumor of nerve sheaths (e.g., acoustic neuroma). Location determines treatment necessity.'
    }
}


class ModelHandler:
    """Load and manage DenseNet121 model"""
    
    def __init__(self, model_path: str, device: str = 'cpu'):
        # Check file exists
        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"Model file not found at '{model_path}'\n"
                f"Absolute path checked: {os.path.abspath(model_path)}\n"
                "Please ensure 'best_densenet_model.pth' is in the project root."
            )
        
        print(f"✓ Model file found: {model_path}")
        self.device = torch.device(device)
        print(f"✓ Using device: {self.device}")
        
        # Load model and infer actual class count
        self.model, self.num_classes = self._load_model(model_path)
        
        # Use appropriate class names based on detected classes
        if self.num_classes == 15:
            self.class_names = EXTENDED_CLASS_NAMES
            print(f"✓ Using 15-class tumor classification")
        elif self.num_classes == 4:
            self.class_names = CLASS_NAMES
            print(f"✓ Using 4-class tumor classification")
        else:
            self.class_names = [f"Class {i}" for i in range(self.num_classes)]
            print(f"✓ Using generic class names for {self.num_classes} classes")
        
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])
    
    def _load_model(self, model_path: str):
        """Load trained DenseNet121 model"""
        try:
            print("Loading DenseNet121 base architecture...")
            model = models.densenet121(weights=None)
            
            # FIRST: Load checkpoint to infer number of classes
            print(f"Loading checkpoint from {model_path} to infer class count...")
            checkpoint = torch.load(model_path, map_location=self.device)
            
            if isinstance(checkpoint, dict) and 'state_dict' in checkpoint:
                state_dict = checkpoint['state_dict']
            else:
                state_dict = checkpoint
            
            # Infer number of classes from checkpoint
            num_classes = len(CLASS_NAMES)  # default
            for key, value in state_dict.items():
                if 'classifier' in key and 'weight' in key and '1.' in key:
                    num_classes = value.shape[0]
                    print(f"✓ Detected {num_classes} classes from checkpoint")
                    break
            
            # SECOND: Create classifier with correct number of classes
            in_features = model.classifier.in_features
            model.classifier = nn.Sequential(
                nn.Dropout(0.4),
                nn.Linear(in_features, num_classes)
            )
            print(f"✓ Created classifier with {num_classes} output classes")
            
            # THIRD: Load the weights
            print("Loading model weights...")
            model.load_state_dict(state_dict)
            print("✓ Model weights loaded successfully")
            
            model.to(self.device)
            model.eval()
            print("✓ Model moved to device and set to eval mode")
            
            return model, num_classes
        except Exception as e:
            raise RuntimeError(f"Error loading model: {str(e)}")
    
    def predict(self, image: Image.Image):
        """Run inference on image"""
        try:
            # Preprocess
            tensor = self.transform(image).unsqueeze(0).to(self.device)
            
            # Inference
            with torch.no_grad():
                logits = self.model(tensor)
                probs = torch.softmax(logits, dim=1)[0].cpu().numpy()
            
            # Get prediction
            pred_idx = int(np.argmax(probs))
            predicted_class = self.class_names[pred_idx]
            confidence = float(probs[pred_idx])
            class_probs = {self.class_names[i]: float(probs[i]) for i in range(len(self.class_names))}
            
            return predicted_class, confidence, class_probs
        except Exception as e:
            raise RuntimeError(f"Prediction error: {str(e)}")
    
    def get_class_info(self, class_name: str):
        """Get class information"""
        return CLASS_INFO.get(class_name, {})
