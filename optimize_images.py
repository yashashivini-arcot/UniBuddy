import os
from PIL import Image
import glob

def process_images():
    target_width = 370
    target_height = 200
    
    # 1. First, find all .jpeg files and convert them to .jpg
    jpeg_files = glob.glob('static/images/venues/*.jpeg', recursive=False)
    for jpeg_path in jpeg_files:
        try:
            with Image.open(jpeg_path) as img:
                if img.mode in ("RGBA", "P"):
                    img = img.convert("RGB")
                    
                new_path = jpeg_path.rsplit('.', 1)[0] + '.jpg'
                img.save(new_path, 'JPEG')
                print(f"Converted {jpeg_path} to {new_path}")
                
            os.remove(jpeg_path)
            
        except Exception as e:
            print(f"Error converting {jpeg_path}: {e}")

    # 2. Process all .jpg files to resize and crop them correctly
    jpg_files = glob.glob('static/images/venues/*.jpg', recursive=False)
    for jpg_path in jpg_files:
        try:
            with Image.open(jpg_path) as img:
                # Calculate aspect ratios
                img_ratio = img.width / img.height
                target_ratio = target_width / target_height

                # Resize to cover the target dimensions while maintaining aspect ratio
                if img_ratio > target_ratio:
                    new_height = target_height
                    new_width = int(new_height * img_ratio)
                else:
                    new_width = target_width
                    new_height = int(new_width / img_ratio)
                
                img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                
                # Crop the center to exact dimensions
                left = (new_width - target_width) / 2
                top = (new_height - target_height) / 2
                right = (new_width + target_width) / 2
                bottom = (new_height + target_height) / 2
                
                img = img.crop((left, top, right, bottom))
                
                # Save optimized image back
                img.save(jpg_path, 'JPEG', quality=85)
                print(f"Resized & Optimized {jpg_path}")
                
        except Exception as e:
            print(f"Error processing {jpg_path}: {e}")

if __name__ == '__main__':
    process_images()
