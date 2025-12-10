"""
Download sample workplace safety images for testing
"""

import urllib.request
import os
from pathlib import Path

# Sample workplace images from free sources
SAMPLE_IMAGES = [
    {
        "url": "https://images.unsplash.com/photo-1581094794329-c8112a89af12?w=800",
        "filename": "construction_site_1.jpg",
        "description": "Construction workers with safety gear"
    },
    {
        "url": "https://images.unsplash.com/photo-1504307651254-35680f356dfd?w=800",
        "filename": "construction_site_2.jpg",
        "description": "Construction site overview"
    },
    {
        "url": "https://images.unsplash.com/photo-1589939705384-5185137a7f0f?w=800",
        "filename": "factory_workers.jpg",
        "description": "Factory workers"
    },
    {
        "url": "https://images.unsplash.com/photo-1513828583688-c52646db42da?w=800",
        "filename": "warehouse.jpg",
        "description": "Warehouse environment"
    },
]

def download_test_images():
    """Download sample images for testing"""
    
    # Create test_images directory
    test_dir = Path("test_images")
    test_dir.mkdir(exist_ok=True)
    
    print("Downloading sample workplace safety images...")
    print(f"   Directory: {test_dir.absolute()}")
    print()
    
    for idx, image in enumerate(SAMPLE_IMAGES, 1):
        filepath = test_dir / image["filename"]
        
        if filepath.exists():
            print(f"[OK] [{idx}/{len(SAMPLE_IMAGES)}] {image['filename']} already exists")
            continue
        
        try:
            print(f"[>>] [{idx}/{len(SAMPLE_IMAGES)}] Downloading {image['filename']}...")
            print(f"   {image['description']}")
            
            # Add user agent to avoid 403 errors
            req = urllib.request.Request(
                image["url"],
                headers={'User-Agent': 'Mozilla/5.0'}
            )
            
            with urllib.request.urlopen(req) as response:
                with open(filepath, 'wb') as f:
                    f.write(response.read())
            
            print(f"[OK] Downloaded successfully")
            print()
            
        except Exception as e:
            print(f"[ERROR] Failed to download {image['filename']}: {e}")
            print()
    
    print("=" * 50)
    print("Download complete!")
    print(f"Images saved to: {test_dir.absolute()}")
    print()
    print("You can now test SafeEye AI by uploading these images")
    print("or adding your own workplace photos to this directory.")

if __name__ == "__main__":
    download_test_images()
