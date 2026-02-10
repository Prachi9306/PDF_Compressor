import fitz  # PyMuPDF
from PIL import Image
import io
import os
import subprocess
import platform

def get_gs_command():
    """Get Ghostscript command based on OS."""
    if platform.system() == "Windows":
        return "gswin64c"  # Or 'gswin32c' for 32-bit
    else:
        return "gs"

def compress_pdf(input_path, output_path, quality=75):
    """
    Compresses a PDF by reducing image quality, subsetting fonts, and removing duplicates using PyMuPDF and Pillow.
    
    :param input_path: Path to input PDF
    :param output_path: Path to save compressed PDF
    :param quality: Image quality (1-100, lower = more compression)
    """
    try:
        doc = fitz.open(input_path)
        images_compressed = False
        for page in doc:
            image_list = page.get_images(full=True)
            if image_list:  # Only process if images exist
                images_compressed = True
            for img_index, img in enumerate(image_list):
                xref = img[0]  # Image reference
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                
                # Compress image using Pillow
                image = Image.open(io.BytesIO(image_bytes))
                if image.mode in ("RGBA", "P"):  # Handle transparency
                    image = image.convert("RGB")
                buffer = io.BytesIO()
                image.save(buffer, format="JPEG", quality=quality, optimize=True)
                compressed_bytes = buffer.getvalue()
                
                # Replace original image with compressed version
                rect = page.get_image_rects(xref)[0]
                page.insert_image(rect, stream=compressed_bytes, keep_proportion=True)
                page.clean_contents()  # Optimize page
        
        # Additional optimizations: subset fonts and remove duplicates
        doc.subset_fonts()
        doc.save(output_path, garbage=4, deflate=True, clean=True, deflate_images=True, deflate_fonts=True)
        doc.close()
        
        original_size = os.path.getsize(input_path)
        new_size = os.path.getsize(output_path)
        
        if new_size >= original_size:
            if images_compressed:
                print("Warning: File size did not decrease significantly. Try lower quality or Ghostscript method.")
            else:
                print("No compressible images found. Text-only optimization applied; try Ghostscript for better results.")
        else:
            print(f"Success: File reduced by {((original_size - new_size) / original_size * 100):.1f}%")
        
        print(f"PyMuPDF compression: Original size: {original_size} bytes, New size: {new_size} bytes")
    except Exception as e:
        print(f"Error compressing PDF with PyMuPDF: {e}")
        raise

def compress_with_ghostscript(input_path, output_path, level="ebook"):
    """
    Uses Ghostscript for PDF compression.
    
    :param input_path: Path to input PDF
    :param output_path: Path to save compressed PDF
    :param level: 'screen' (low res), 'ebook' (medium), 'printer' (high)
    """
    try:
        gs_cmd = get_gs_command()
        cmd = [
            gs_cmd, "-sDEVICE=pdfwrite", "-dCompatibilityLevel=1.4",
            f"-dPDFSETTINGS=/{level}", "-dNOPAUSE", "-dQUIET", "-dBATCH",
            f"-sOutputFile={output_path}", input_path
        ]
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        
        if result.stderr:
            print(f"Ghostscript warnings: {result.stderr}")
        
        original_size = os.path.getsize(input_path)
        new_size = os.path.getsize(output_path)
        print(f"Ghostscript compression done. Level: {level}. Original size: {original_size} bytes, New size: {new_size} bytes")
    except FileNotFoundError:
        raise FileNotFoundError("Ghostscript not found. Please install it and add to PATH.")
    except subprocess.CalledProcessError as e:
        print(f"Ghostscript error output: {e.stderr}")
        raise RuntimeError(f"Error with Ghostscript compression: {e}")
    except Exception as e:
        raise RuntimeError(f"Error with Ghostscript compression: {e}")