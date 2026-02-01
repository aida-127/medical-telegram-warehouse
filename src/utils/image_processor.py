#!/usr/bin/env python3
"""Image processing utilities for medical images."""

import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import cv2
import numpy as np
from datetime import datetime

class MedicalImageProcessor:
    def __init__(self, image_path: Path):
        self.image_path = Path(image_path)
        self.image = None
        self.metadata = {}
        
    def load_image(self):
        """Load the image for processing."""
        if self.image_path.exists():
            self.image = Image.open(self.image_path)
            self.metadata = {
                'format': self.image.format,
                'size': self.image.size,
                'mode': self.image.mode,
                'filesize': self.image_path.stat().st_size
            }
            return True
        return False
    
    def add_watermark(self, text="MEDICAL RECORD - CONFIDENTIAL", output_path=None):
        """Add watermark to medical image."""
        if not self.image:
            self.load_image()
            
        # Create watermark
        watermark = Image.new('RGBA', self.image.size, (255, 255, 255, 0))
        draw = ImageDraw.Draw(watermark)
        
        # Try to load font, use default if not available
        try:
            font = ImageFont.truetype("arial.ttf", 40)
        except:
            font = ImageFont.load_default()
        
        # Calculate text position (center) - FIXED for newer Pillow
        # Get text bounding box using textbbox
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        position = (
            (self.image.width - text_width) // 2,
            (self.image.height - text_height) // 2
        )
        
        # Draw semi-transparent text
        draw.text(position, text, font=font, fill=(255, 255, 255, 128))
        
        # Combine with original
        if self.image.mode != 'RGBA':
            image_rgba = self.image.convert('RGBA')
        else:
            image_rgba = self.image
            
        watermarked = Image.alpha_composite(image_rgba, watermark)
        
        # Save
        if output_path is None:
            output_path = self.image_path.parent / f"watermarked_{self.image_path.name}"
        
        # Convert back to original mode if needed
        if self.image.mode != 'RGBA':
            watermarked = watermarked.convert(self.image.mode)
            
        watermarked.save(output_path, format=self.image.format if self.image.format else 'PNG')
        return output_path
    
    def resize_image(self, max_size=(1024, 1024), output_path=None):
        """Resize image while maintaining aspect ratio."""
        if not self.image:
            self.load_image()
            
        # Calculate new size
        width, height = self.image.size
        max_width, max_height = max_size
        
        if width > max_width or height > max_height:
            # Calculate scaling factor
            width_ratio = max_width / width
            height_ratio = max_height / height
            ratio = min(width_ratio, height_ratio)
            
            new_size = (int(width * ratio), int(height * ratio))
            resized = self.image.resize(new_size, Image.Resampling.LANCZOS)
        else:
            resized = self.image
        
        # Save
        if output_path is None:
            output_path = self.image_path.parent / f"resized_{self.image_path.name}"
        
        resized.save(output_path, format=self.image.format if self.image.format else 'PNG')
        return output_path
    
    def extract_text(self):
        """Extract text from image using OCR (if available)."""
        try:
            import pytesseract
            if not self.image:
                self.load_image()
            
            # Convert to grayscale for better OCR
            gray = self.image.convert('L')
            text = pytesseract.image_to_string(gray)
            return text.strip()
        except ImportError:
            return "OCR not available. Install pytesseract."
        except Exception as e:
            return f"OCR error: {e}"
    
    def get_dominant_colors(self, n_colors=5):
        """Extract dominant colors from image."""
        if not self.image:
            self.load_image()
        
        # Convert to RGB if needed
        rgb_image = self.image.convert('RGB')
        
        # Resize for faster processing
        small = rgb_image.resize((100, 100))
        
        # Convert to numpy array
        arr = np.array(small)
        pixels = arr.reshape(-1, 3)
        
        # Get unique colors and counts
        unique_colors, counts = np.unique(pixels, axis=0, return_counts=True)
        
        # Sort by frequency
        sorted_indices = np.argsort(counts)[::-1][:n_colors]
        dominant_colors = unique_colors[sorted_indices]
        
        return [tuple(color) for color in dominant_colors]
    
    def create_thumbnail(self, size=(200, 200), output_path=None):
        """Create thumbnail of image."""
        if not self.image:
            self.load_image()
        
        # Create a copy to avoid modifying the original
        img_copy = self.image.copy()
        img_copy.thumbnail(size)
        
        if output_path is None:
            output_path = self.image_path.parent / f"thumb_{self.image_path.name}"
        
        img_copy.save(output_path, format=self.image.format if self.image.format else 'PNG')
        return output_path

# Example usage
if __name__ == "__main__":
    # Test with a sample image
    test_image = Path("test_medical_image.jpg")
    
    if test_image.exists():
        processor = MedicalImageProcessor(test_image)
        processor.load_image()
        print(f"Image loaded: {processor.metadata}")
        
        # Test watermark
        watermarked = processor.add_watermark()
        print(f"Watermarked saved to: {watermarked}")
        
        # Test resize
        resized = processor.resize_image()
        print(f"Resized saved to: {resized}")
        
        # Test thumbnail
        thumb = processor.create_thumbnail()
        print(f"Thumbnail saved to: {thumb}")
    else:
        print("Test image not found. Create a test image first.")
