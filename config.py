"""
Configuration Settings
"""

import os
import torch
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration"""
    
    # Base directories
    BASE_DIR = Path(__file__).parent
    PROJECT_ROOT = Path(__file__).parent.parent
    
    # Model settings
    MODEL_PATH = os.path.join(BASE_DIR, 'best_densenet_model.pth')
    DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'
    
    # Flask settings
    SECRET_KEY = 'mediscan-web-app-secret-key'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    
    # Application settings
    DEBUG = False
    HOST = '0.0.0.0'
    PORT = 5002
    
    # LLM settings
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
