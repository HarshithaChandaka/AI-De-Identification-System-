from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig
from typing import List
from presidio_analyzer import RecognizerResult
from PIL import Image

class Redactor:
    def __init__(self):
        self.anonymizer = AnonymizerEngine()

    def redact_text(self, text: str, analysis_results: List[RecognizerResult]) -> str:
        """
        Redact text based on analysis results.
        Replaces PHI with [ENTITY_TYPE].
        """
        # Define default operators for all entities
        operators = {
            "DEFAULT": OperatorConfig("replace", {"new_value": "<REDACTED>"}),
            "PERSON": OperatorConfig("replace", {"new_value": "[PERSON]"}),
            "DATE_TIME": OperatorConfig("replace", {"new_value": "[DATE]"}),
            "PHONE_NUMBER": OperatorConfig("replace", {"new_value": "[PHONE]"}),
            "EMAIL_ADDRESS": OperatorConfig("replace", {"new_value": "[EMAIL]"}),
            "MRN": OperatorConfig("replace", {"new_value": "[MRN]"}),
            "HEALTH_PLAN": OperatorConfig("replace", {"new_value": "[HEALTH_PLAN]"}),
            "US_SSN": OperatorConfig("replace", {"new_value": "[SSN]"}),
            "AGE": OperatorConfig("replace", {"new_value": "[AGE]"}),
            "DOB": OperatorConfig("replace", {"new_value": "[DOB]"}),
        }
        
        anonymized_result = self.anonymizer.anonymize(
            text=text,
            analyzer_results=analysis_results,
            operators=operators
        )
        
        return anonymized_result.text

    def redact_pdf(self, pages_data: List[dict], detector_func) -> bytes:
        """
        Redact PDF based on OCR pages data.
        pages_data: List of dicts from ocr.extract_text_with_positions
        detector_func: function(text) -> list of RecognizerResult (dependency injection to avoid circular import)
        Returns bytes of the new redacted PDF.
        """
        import io
        from PIL import Image

        redacted_images = []
        
        for page_data in pages_data:
            # 1. Get text for this page
            page_text = " ".join([w['text'] for w in page_data['words']])
            
            # 2. Run detection on this page
            # We use the passed detector function to avoid circular imports or re-instantiating
            detections = detector_func(page_text)
            
            # 3. Redact image
            # The image object is in page_data['image'] (PIL Image)
            original_img = page_data['image']
            redacted_img = self.redact_from_image(original_img, page_data['words'], detections)
            
            redacted_images.append(redacted_img.convert('RGB'))
            
        # 4. Save to PDF
        if not redacted_images:
            return b""
            
        output = io.BytesIO()
        redacted_images[0].save(
            output, "PDF", resolution=100.0, save_all=True, append_images=redacted_images[1:]
        )
        return output.getvalue()

    def redact_from_image(self, page_image, words, detections) -> Image.Image:
        """
        Redact a single page image.
        detections: list of Presidio RecognizerResult for THIS page's text.
        """
        from PIL import ImageDraw
        draw = ImageDraw.Draw(page_image)
        
        # We need to map the detections (start/end chars) to words
        # 1. Reconstruct text to get character offsets of words
        full_text = ""
        word_offsets = []
        current_idx = 0
        
        for word in words:
            # Tesseract usually separates by space, but let's just append
            w_text = word['text'] + " " 
            start = current_idx
            end = current_idx + len(word['text'])
            word_offsets.append({
                "word": word,
                "start": start,
                "end": end
            })
            full_text += w_text
            current_idx += len(w_text)
            
        # 2. Find words that overlap with detections
        for detection in detections:
            for item in word_offsets:
                # Check overlap
                if max(item['start'], detection.start) < min(item['end'], detection.end):
                    # This word is part of PHI
                    w = item['word']
                    # Draw black box
                    draw.rectangle(
                        [w['left'], w['top'], w['left'] + w['width'], w['top'] + w['height']],
                        fill="black",
                        outline="black"
                    )
        
        return page_image
        
redactor = Redactor()
