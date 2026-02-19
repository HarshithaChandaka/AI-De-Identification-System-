from typing import List, Optional
import os
from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern, RecognizerResult
from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern, RecognizerResult
from presidio_analyzer.nlp_engine import NlpEngineProvider
from app.core.llm_detector import LLMDetector

# Ensure spaCy model is downloaded or handled in Dockerfile
# MODEL_NAME = "en_core_web_lg" 

class PHIDetector:
    def __init__(self):
        # Configuration for spaCy model
        configuration = {
            "nlp_engine_name": "spacy",
            "models": [{"lang_code": "en", "model_name": "en_core_web_lg"}],
        }
        provider = NlpEngineProvider(nlp_configuration=configuration)
        nlp_engine = provider.create_engine()
        
        self.analyzer = AnalyzerEngine(nlp_engine=nlp_engine, supported_languages=["en"])
        
        # Add custom recognizers
        self._add_custom_recognizers()
        
        self.llm_detector = LLMDetector()
        
        # DEBUG: Log system status on init
        with open("system_status.txt", "a") as f:
            f.write(f"\n--- DETECTOR INIT ---\n")
            f.write(f"LLM Client Active: {'YES' if self.llm_detector.client else 'NO'}\n")
            f.write(f"LLM Provider: {self.llm_detector.provider}\n")
            f.write(f"LLM Model: {self.llm_detector.model}\n")
            if self.llm_detector.client:
                 f.write(f"Base URL: {self.llm_detector.client.base_url}\n")
            f.write("---------------------\n")

    def _add_custom_recognizers(self):
        # MRN Recognizer: Matches MRN-12345 format
        # Regex: MRN followed by hyphen and 5 digits
        mrn_pattern = Pattern(name="mrn_pattern", regex=r"\bMRN-\d{5}\b", score=1.0)
        mrn_recognizer = PatternRecognizer(supported_entity="MRN", patterns=[mrn_pattern])
        self.analyzer.registry.add_recognizer(mrn_recognizer)

        hp_pattern = Pattern(name="hp_pattern", regex=r"\bHP-\d{9}\b", score=1.0)
        hp_recognizer = PatternRecognizer(supported_entity="HEALTH_PLAN", patterns=[hp_pattern])
        self.analyzer.registry.add_recognizer(hp_recognizer)

        # Age Recognizer
        # Handles "Age: 45", "Age: 45Yrs", "Age: 45 Yrs", "Age: 45 Years"
        # Age Recognizer
        # Handles "Age: 45", "Age: 45Yrs", "AGE: 42"
        # 1. Standard "Age: 45", "AGE 42" (Case insensitive, flexible separator)
        age_pattern = Pattern(name="age_pattern", regex=r"(?i)\bAge\s*[:\-\.]*\s*[\._\s]*(\d{1,3}(?:\s*(?:Yrs?|Years?))?)\b", score=0.9)
        age_recognizer = PatternRecognizer(supported_entity="AGE", patterns=[age_pattern])
        self.analyzer.registry.add_recognizer(age_recognizer)
        
        # 2. Suffix-based "39y" or "45 Years" (Standalone)
        # Catches "Male / 39y" where "Age:" is far away
        age_suffix_pattern = Pattern(name="age_suffix_pattern", regex=r"(?i)\b\d{1,3}\s*y(?:rs?|ears?)?\b", score=0.6) # Lower score to avoid false positives like "30y" measurement? But "39y" is usually Age.
        # Actually 39y is very specific to Age.
        age_suffix_recognizer = PatternRecognizer(supported_entity="AGE", patterns=[age_suffix_pattern])
        self.analyzer.registry.add_recognizer(age_suffix_recognizer)

        # Context-based Patient Name support
        # Matches "Patient Name: CH.Harshitha", "Name: CH. Harshitha", "Name : ..."
        # Handles initials (CH.), dots, and multiple words
        # CRITICAL FIX: [\._\s]* allows for "Name . . . . . . . Value"
        pat_pattern = Pattern(name="patient_name_pattern", regex=r"(?i)\b(?:Patient\s+)?Name\s*[:\-\.]+\s*[\._\s]*([A-Za-z\.]+(?:\s+[A-Za-z\.]+)+)", score=0.95)
        pat_recognizer = PatternRecognizer(supported_entity="PERSON", patterns=[pat_pattern])
        self.analyzer.registry.add_recognizer(pat_recognizer)

        # Doctor Name support
        # Matches "Dr. P. Ramesh", "Dr Anjali"
        # CRITICAL FIX: [\._\s]* allows for "Dr . . . Name"
        dr_pattern = Pattern(name="doctor_name_pattern", regex=r"(?i)\bDr\.?\s*[\._\s]*([A-Za-z\.]+(?:\s+[A-Za-z\.]+)+)", score=0.95)
        dr_recognizer = PatternRecognizer(supported_entity="PERSON", patterns=[dr_pattern])
        self.analyzer.registry.add_recognizer(dr_recognizer)

        # DOB support - Specific entity to avoid generic DATE_TIME false positives
        # Allow dots and spaces in date key
        dob_pattern = Pattern(name="dob_pattern", regex=r"(?i)\b(?:DOB|Date|Born)\s*[:\-\.]+\s*[\._\s]*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})", score=0.85)
        dob_recognizer = PatternRecognizer(supported_entity="DOB", patterns=[dob_pattern])
        self.analyzer.registry.add_recognizer(dob_recognizer)

        # PID / Registration Number Support
        # Matches "PID: 555", "Reg No: 1234", "ID: 725", "PID 555"
        # Relaxed separator to ensure no-colon cases are caught
        pid_pattern = Pattern(name="pid_pattern", regex=r"(?i)\b(?:PID|Reg\.?\s*No|ID|MRN)\s*[:\-\.]*\s*([A-Z0-9\-]+)", score=0.9)
        pid_recognizer = PatternRecognizer(supported_entity="MRN", patterns=[pid_pattern])
        self.analyzer.registry.add_recognizer(pid_recognizer)

        # Explicit Phone/Mobile Support (Indian/International formats)
        # Matches +91..., 741..., 0123...
        # Also matches "Sample Collection 0123...", "1800.858.2739" (Dot separated)
        # Updated: Handle 1-800 (4 digits start) and Standalone
        phone_pattern = Pattern(name="phone_pattern", regex=r"(?i)\b(?:Phone|Mobile|Cell|Tel|Collection|Call|Fax|Contact)?\s*[:\-\.]*\s*[\._\s]*((?:\d{3,4}[\.-]\d{3}[\.-]\d{4})|(?:\d{10,15}))", score=1.0) # Boost score
        phone_recognizer = PatternRecognizer(supported_entity="PHONE_NUMBER", patterns=[phone_pattern])
        self.analyzer.registry.add_recognizer(phone_recognizer)
        
        # Reg Date / Collection Date context pattern — REMOVED
        # Standalone Date Pattern — REMOVED
        # Reason: All date detection is now handled by the LLM with few-shot examples.
        # Presidio's regex date patterns were causing false positives on lab values
        # (e.g., matching "65", "30", "03" in CBC results as dates).

        
    def detect_phi(self, text: str) -> List[RecognizerResult]:
        """
        Detect PHI in text.
        Returns a list of Presidio RecognizerResult objects.
        """
        results = self.analyzer.analyze(
            text=text,
            language="en",
            entities=[
                # DATE_TIME is intentionally EXCLUDED — all date detection is done by the LLM.
                # Presidio's spaCy DATE recognizer matches lab values (65, 30, 03) as dates.
                "PERSON", "EMAIL_ADDRESS", "PHONE_NUMBER",
                "US_SSN", "US_ITIN", "US_PASSPORT", "US_BANK_NUMBER",
                "IP_ADDRESS", "URL", "MRN", "HEALTH_PLAN", "AGE", "DOB",
            ],
            score_threshold=0.6
        )
        
        # Enhance with LLM results
        if self.llm_detector.client:
            llm_results = self.llm_detector.detect(text)
            results.extend(llm_results)
            
        # Post-processing to remove False Positives (Medical Terms)
        
        # 1. Substring Match Allowed (Long/Unique medical terms)
        MEDICAL_SUBSTRINGS = {
            "dyspepsia", "gerd", "hypertension", "diabetes", "mellitus", 
            "cardiology", "gastritis", "screening", "endoscopy", "srikakulam", 
            "trends", "plaza", "clinic", "hospital", "pharma", "center", "centre", 
            "gastro", "epigastric", "region", "reference range", "medical", "laboratorty"
        }

        # 2. Exact Match ONLY (Short/Common words that could be part of names)
        # e.g. "med" is in "Ahmed", "gen" is in "Eugene", "day" is in "Dayton"
        # ADDED: "self", "male", "female" to prevent over-redaction
        # ADDED: "reference", "value", "unit" to protect lab headers
        # ADDED: "interpretation", "flag"
        MEDICAL_EXACT = {
            "day", "night", "room", "show", "doctors",
            "gen", "med", "dnb", "mbbs", "md", 
            "sex", "female", "male", "date", "weight", "temp", "spo2", "p", "c",
            "self", "ref", "unit", "units", "result", "results", "normal", "range", "reference", "value", "investigation",
            "flag", "interpretation", "interval", "low", "high", "abnormal", "critical", "panic", "test", "tests", "result", "results", "reference", "range", "units", "unit", "specimen", "collected", "received", "reported",
            "eosinophil", "eosinophils", "neutrophil", "neutrophils", "basophil", "basophils", "monocyte", "monocytes", "lymphocyte", "lymphocytes", "platelet", "platelets", "wbc", "rbc", "haemoglobin", "hemoglobin", "hematocrit", "mcv", "mch", "mchc", "count", "counts", "total", "differential"
        }
        
        filtered_results = []
        for res in results:
            entity_text = text[res.start:res.end].lower().strip()

            # RULE 1: NEVER filter DATE_TIME, PHONE_NUMBER, AGE, DOB, MRN, SSN
            # These are always PHI and should never be whitelisted out.
            if res.entity_type in {"DATE_TIME", "PHONE_NUMBER", "AGE", "DOB", "MRN",
                                   "US_SSN", "US_ITIN", "US_PASSPORT", "HEALTH_PLAN", "EMAIL_ADDRESS"}:
                filtered_results.append(res)
                continue

            # RULE 2: For PERSON entities — apply strict whitelist to avoid false positives
            if res.entity_type == "PERSON":
                # Skip very short names with low confidence
                if len(entity_text) < 3 and res.score < 0.9:
                    continue
                # Skip known medical/demographic terms that spaCy misclassifies as names
                PERSON_EXACT_IGNORE = {
                    "day", "night", "room", "show",
                    "gen", "med", "dnb", "mbbs", "md",
                    "sex", "female", "male", "weight", "temp", "spo2",
                    "self", "ref", "unit", "units", "result", "results",
                    "normal", "range", "reference", "value", "investigation",
                    "flag", "interpretation", "interval", "low", "high",
                    "abnormal", "critical", "panic", "test", "tests",
                    "specimen", "collected", "received", "reported",
                    "eosinophil", "eosinophils", "neutrophil", "neutrophils",
                    "basophil", "basophils", "monocyte", "monocytes",
                    "lymphocyte", "lymphocytes", "platelet", "platelets",
                    "wbc", "rbc", "haemoglobin", "hemoglobin", "hematocrit",
                    "mcv", "mch", "mchc", "count", "counts", "total", "differential",
                    "p", "c", "doctors"
                }
                PERSON_SUBSTRING_IGNORE = {
                    "dyspepsia", "gerd", "hypertension", "diabetes", "mellitus",
                    "cardiology", "gastritis", "screening", "endoscopy",
                    "gastro", "epigastric", "region", "reference range"
                }
                if entity_text in PERSON_EXACT_IGNORE:
                    continue
                if any(term in entity_text for term in PERSON_SUBSTRING_IGNORE):
                    continue
                filtered_results.append(res)
                continue

            # RULE 3: For LOCATION entities — allow through (they are valid PHI)
            # But skip generic non-identifying terms
            if res.entity_type == "LOCATION":
                LOCATION_IGNORE = {"clinic", "hospital", "center", "centre", "pharma",
                                   "plaza", "trends", "srikakulam"}
                if any(term in entity_text for term in LOCATION_IGNORE):
                    continue
                filtered_results.append(res)
                continue

            # RULE 4: All other entity types — pass through
            filtered_results.append(res)
            
        return filtered_results

# Singleton instance
detector = PHIDetector()
