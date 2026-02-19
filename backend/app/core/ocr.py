import pytesseract
import time
from pdf2image import convert_from_bytes
import io
from typing import Tuple, List, Dict, Any
from PIL import Image, ImageEnhance, ImageFilter

import easyocr
import numpy as np

class OCRProcessor:
    def __init__(self):
        # We DO NOT initialize EasyOCR here to avoid Celery/Multiprocessing deadlocks.
        # It must be initialized inside the worker process (Lazy Loading).
        self.reader = None
        self.use_easyocr = True # Default intention, will check later

    def _get_reader(self):
        """
        Lazy initialization of EasyOCR reader. 
        Ensures it runs in the worker process, not the parent.
        """
        if self.reader is None:
            try:
                print(f"[{time.strftime('%X')}] Initializing EasyOCR Reader in process...")
                # verbose=False to keep logs clean
                self.reader = easyocr.Reader(['en'], gpu=False, verbose=False) 
                print(f"[{time.strftime('%X')}] EasyOCR initialized successfully.")
            except Exception as e:
                print(f"Failed to initialize EasyOCR: {e}. Fallback to Tesseract.")
                self.use_easyocr = False
                self.reader = None
        return self.reader

    def extract_text_from_file(self, file_bytes: bytes, mime_type: str) -> Tuple[str, int]:
        """
        Extract text from file bytes. 
        Returns (extracted_text, page_count).
        """
        if mime_type == "application/pdf":
            return self._process_pdf(file_bytes)
        elif mime_type.startswith("image/"):
            return self._process_image(file_bytes)
        elif mime_type == "text/plain":
             return file_bytes.decode("utf-8", errors="ignore"), 1
        else:
            raise ValueError(f"Unsupported mime type: {mime_type}")

    def _process_pdf(self, pdf_bytes: bytes) -> Tuple[str, int]:
        images = convert_from_bytes(pdf_bytes)
        full_text = ""
        for i, image in enumerate(images):
            # EasyOCR works on numpy arrays or file paths
            if self.use_easyocr:
                reader = self._get_reader()
                if reader:
                    result = reader.readtext(np.array(image), detail=0) # detail=0 returns list of strings
                    text = " ".join(result)
                else:
                    text = pytesseract.image_to_string(image)
            else:
                text = pytesseract.image_to_string(image)
                
            full_text += f"\n--- Page {i+1} ---\n{text}"
        
        return full_text, len(images)

    def _preprocess_image(self, image: Image.Image, allow_upscale: bool = True) -> Image.Image:
        """
        Enhance image for better OCR accuracy.
        1. Grayscale
        2. Resize (upscale) if needed (Tesseract only)
        3. Contrast enhancement
        4. Sharpening
        """
        # 1. Grayscale
        img = image.convert('L')
        
        # 2. Upscale (2x) - ONLY for Tesseract. EasyOCR handles distinct text well and is slow on large images.
        if allow_upscale:
            img = img.resize((img.width * 2, img.height * 2), Image.Resampling.LANCZOS)
        
        # 3. Contrast
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(2.0) # High contrast
        
        # 4. Sharpen
        img = img.filter(ImageFilter.SHARPEN)
        
        return img

    def _process_image(self, image_bytes: bytes) -> Tuple[str, int]:
        image = Image.open(io.BytesIO(image_bytes))
        
        if self.use_easyocr:
            # EasyOCR handles preprocessing internally reasonably well, but we can pass numpy array
            # However, our manual preprocessing (Upscale) helps small text significantly.
            # OPTIMIZATION: Skip upscale for EasyOCR to improve speed (approx 4x faster)
            processed_image = self._preprocess_image(image, allow_upscale=False)
            
            reader = self._get_reader()
            if reader:
                result = reader.readtext(np.array(processed_image), detail=0)
                text = " ".join(result)
            else:
                text = pytesseract.image_to_string(processed_image)
        else:
            processed_image = self._preprocess_image(image, allow_upscale=True)
            text = pytesseract.image_to_string(processed_image)
            
        return text, 1
    
    def extract_text_with_positions(self, file_bytes: bytes, mime_type: str) -> List[Dict[str, Any]]:
        """
        Extract text with bounding boxes. Useful for PDF redaction overlay.
        Returns a list of pages, where each page has a list of words with bbox.
        """
        start_time = time.time()
        print(f"[{time.strftime('%X')}] Starting extract_text_with_positions for {mime_type}")

        if mime_type == "application/pdf":
             try:
                 # Default DPI is 200. Reducing to 150 might help speed if quality allows.
                 images = convert_from_bytes(file_bytes)
                 print(f"[{time.strftime('%X')}] PDF converted to {len(images)} images. took {time.time() - start_time:.2f}s")
             except Exception as e:
                 print(f"Error converting PDF to images: {e}")
                 return []
        elif mime_type.startswith("image/"):
             try:
                 image = Image.open(io.BytesIO(file_bytes))
                 images = [image] # Treat as single-page PDF
             except Exception as e:
                 print(f"Error opening image: {e}")
                 return []
        else:
            return []

        pages_data = []
        for i, image in enumerate(images):
            page_start = time.time()
            
            # Preprocess image for better accuracy
            # Optimize: Skip upscale for EasyOCR
            allow_upscale = not self.use_easyocr
            processed_image = self._preprocess_image(image, allow_upscale=allow_upscale)
            print(f"[{time.strftime('%X')}] Page {i+1} Preprocessing done. took {time.time() - page_start:.2f}s")
            
            # Calculate scale factor to map coordinates back to original image
            scale_x = processed_image.width / image.width
            scale_y = processed_image.height / image.height

            words = []
            
            if self.use_easyocr:
                print(f"[{time.strftime('%X')}] Starting EasyOCR inference for Page {i+1}...")
                ocr_start = time.time()
                # EasyOCR returns: ([[x1,y1],[x2,y2],[x3,y3],[x4,y4]], text, conf)
                # quantize=False is default. True might speed up but lower accuracy.
                
                reader = self._get_reader()
                if reader:
                    results = reader.readtext(np.array(processed_image))
                else:
                    results = []
                print(f"[{time.strftime('%X')}] EasyOCR inference done. took {time.time() - ocr_start:.2f}s")
                
                for (bbox, text, conf) in results:
                    if conf > 0.01: # Low threshold, let logic filter later
                        # Convert polygon to bounding box (left, top, width, height)
                        # bbox points: [top-left, top-right, bottom-right, bottom-left]
                        tl, tr, br, bl = bbox
                        
                        # Find min/max coordinates
                        min_x = min(tl[0], bl[0])
                        min_y = min(tl[1], tr[1])
                        max_x = max(tr[0], br[0])
                        max_y = max(bl[1], br[1])
                        
                        words.append({
                            "text": text,
                            "left": int(min_x / scale_x),
                            "top": int(min_y / scale_y),
                            "width": int((max_x - min_x) / scale_x),
                            "height": int((max_y - min_y) / scale_y),
                            "conf": float(conf) * 100 # Convert 0-1 to 0-100
                        })
            
            else:
                # Fallback to Tesseract
                custom_config = r'--oem 3 --psm 6'
                data = pytesseract.image_to_data(processed_image, output_type=pytesseract.Output.DICT, config=custom_config)
                
                n_boxes = len(data['text'])
                for j in range(n_boxes):
                    if int(data['conf'][j]) > -1 and data['text'][j].strip():
                        words.append({
                            "text": data['text'][j],
                            "left": int(data['left'][j] / scale_x),
                            "top": int(data['top'][j] / scale_y),
                            "width": int(data['width'][j] / scale_x),
                            "height": int(data['height'][j] / scale_y),
                            "conf": data['conf'][j]
                        })
            
            pages_data.append({
                "page_number": i + 1,
                "image": image, # Keep PIL image in memory for redaction step
                "words": words,
                "width": image.width,
                "height": image.height
            })
            
        print(f"[{time.strftime('%X')}] Total extraction time: {time.time() - start_time:.2f}s")
        return pages_data

ocr_processor = OCRProcessor()
