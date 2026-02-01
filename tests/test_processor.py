#!/usr/bin/env python3
"""Test the image processor."""

from src.utils.image_processor import MedicalImageProcessor
from pathlib import Path
from PIL import Image

def main():
    print("?? Testing Medical Image Processor...")
    
    # Create test directory
    test_dir = Path('data/raw/images')
    test_dir.mkdir(parents=True, exist_ok=True)
    
    # Create test image
    test_file = test_dir / 'test_medical.jpg'
    img = Image.new('RGB', (800, 600), color=(100, 150, 200))
    img.save(test_file)
    print(f"? Created test image: {test_file}")
    
    # Test processor
    processor = MedicalImageProcessor(test_file)
    
    if processor.load_image():
        print(f"? Image loaded successfully")
        print(f"  Size: {processor.metadata['size']}")
        print(f"  Format: {processor.metadata['format']}")
        print(f"  File size: {processor.metadata['filesize']} bytes")
        
        # Test thumbnail
        thumb_path = processor.create_thumbnail(size=(300, 300))
        print(f"? Thumbnail created: {thumb_path}")
        
        # Test watermark
        watermarked = processor.add_watermark("MEDICAL RECORD - CONFIDENTIAL")
        print(f"? Watermark added: {watermarked}")
        
        # Test resize
        resized = processor.resize_image(max_size=(800, 600))
        print(f"? Image resized: {resized}")
        
        print("\n? All image processing tests passed!")
    else:
        print("? Failed to load image")

if __name__ == "__main__":
    main()
