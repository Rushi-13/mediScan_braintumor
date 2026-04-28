"""
Heatmap Generator - Create attention visualization
"""

import cv2
import numpy as np
from PIL import Image


class HeatmapGenerator:
    """Generate heatmap overlays for visualization"""
    
    def generate(self, image: Image.Image, intensity: float = 0.6) -> Image.Image:
        """
        Generate heatmap overlay
        
        Args:
            image: PIL Image
            intensity: Overlay intensity (0.0-1.0)
        
        Returns:
            PIL Image with heatmap overlay
        """
        # Convert and resize
        img_rgb = np.array(image.convert('RGB').resize((224, 224)))
        
        # Create attention map (Laplacian edge detection)
        img_gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)
        laplacian = cv2.Laplacian(img_gray, cv2.CV_64F)
        laplacian = np.abs(laplacian)
        laplacian = cv2.normalize(laplacian, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        
        # Apply Gaussian blur for smoothness
        blurred = cv2.GaussianBlur(laplacian, (15, 15), 0)
        
        # Create heatmap
        heatmap = cv2.applyColorMap(blurred, cv2.COLORMAP_JET)
        heatmap_rgb = cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB)
        
        # Blend
        overlay = cv2.addWeighted(img_rgb, 1.0 - intensity, heatmap_rgb, intensity, 0)
        
        return Image.fromarray(overlay.astype(np.uint8))
