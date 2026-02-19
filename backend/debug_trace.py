from app.core.detector import detector
from app.core.llm_detector import LLMDetector
from dotenv import load_dotenv
import os

load_dotenv() # Load .env file


# Exact text from the User's Log
ocr_text = """
SURYA MANIKANTA DOCTORS PLAZA
Test Result Reference Range Units
COMPLETE BLOOD COUNT
Total WBC 8,500 4000-11000 Cells/cumm
RBC 4.52 4.5-6.5 M
Hemoglobin 12.0 13.0-18.0 gm%
HCT 32.9 40-54 %
MCV 79.9 76-96 fl
MCH 28.6 27-32 pg
MCHC 36.3 32-36 %
PLT 1,78,000 1,50,000-4,50,000 /cumm
Differential Count:
Neutrophils 70 40-75 %
Lymphocytes 24 20-45 %
Monocytes 04 2-8 %
Basophils 00 0-1 %
Eosinophils 02 1-6 %
"""

print(f"--- ANALYZING TEXT ({len(ocr_text)} chars) ---")
print(ocr_text)
print("----------------------------------------------")

# 1. Test LLM Directly
print("\n[1] Testing LLM Detector...")
llm = LLMDetector()
llm_results = llm.detect(ocr_text)
print(f"LLM found {len(llm_results)} entities:")
for res in llm_results:
    print(f"  - Entity: '{ocr_text[res.start:res.end]}' | Type: {res.entity_type} | Range: {res.start}-{res.end}")

# 2. Test Full Pipeline (Presidio + LLM + Whitelist)
print("\n[2] Testing Full Detector Pipeline...")
full_results = detector.detect_phi(ocr_text)
print(f"Full Pipeline found {len(full_results)} entities:")
for res in full_results:
    print(f"  - Entity: '{ocr_text[res.start:res.end]}' | Type: {res.entity_type} | Range: {res.start}-{res.end}")

# 3. specific checks
def check_redaction(target, results):
    found = any(target in ocr_text[r.start:r.end] for r in results)
    print(f"  - '{target}': {'REDACTED' if found else 'VISIBLE ❌'}")

print("\n[3] Verification Check:")
check_redaction("42", full_results)
check_redaction("01/05/2024", full_results)
check_redaction("Kim Richard", full_results)   # Doctor Name
check_redaction("Tim Johnson", full_results)   # Patient Name
check_redaction("105.0", full_results)         # Glucose Value (Should be VISIBLE)

