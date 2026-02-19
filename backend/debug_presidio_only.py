from app.core.detector import detector
import sys

# Exact text from the User's 3rd case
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
print("CHECKS:")
print("1. 'DATE_TIME' in detector entities list?")
if "DATE_TIME" in detector.detect_phi.__code__.co_consts: # Hard to check locally, let's just inspect code
     # Actually we can check the call in source, but here let's just run detection
     pass

print("\n--- RUNNING PRESIDIO ANALYZER DIRECTLY ---")
# Analyze with ALL entities to see what is found
results = detector.analyzer.analyze(text=ocr_text, language="en")
print(f"Found {len(results)} entities:")
for res in results:
    print(f"  - Entity: '{ocr_text[res.start:res.end]}' | Type: {res.entity_type} | Score: {res.score}")

print("\n--- RUNNING DETECTOR.DETECT_PHI (The real function) ---")
# This uses the restricted list of entities
phi_results = detector.detect_phi(ocr_text)
print(f"Found {len(phi_results)} entities:")
found_types = set()
for res in phi_results:
    print(f"  - Entity: '{ocr_text[res.start:res.end]}' | Type: {res.entity_type}")
    found_types.add(res.entity_type)

print("\n--- VERIFICATION ---")
print("\n--- VERIFICATION ---")
# Helper Functions
def verify(target, entity_type):
    for res in phi_results:
        target_clean = "".join(target.split()).lower()
        match_clean = "".join(ocr_text[res.start:res.end].split()).lower()
        if target_clean in match_clean:
            print(f"✅ Found '{target}' as {res.entity_type} (Score: {res.score})")
            return
    print(f"❌ MISSED '{target}' (Expected {entity_type})")

def verify_safe(target):
    for res in phi_results:
        target_clean = "".join(target.split()).lower()
        match_clean = "".join(ocr_text[res.start:res.end].split()).lower()
        if target_clean in match_clean:
            print(f"❌ DANGER: '{target}' flagged as {res.entity_type}")
            return
    print(f"✅ SAFE: '{target}' was NOT flagged.")

# Check for Over-Redaction
verify_safe("Test")
verify_safe("Result")
verify_safe("Reference Range")
verify_safe("Units")
verify_safe("WBC")
verify_safe("RBC")
verify_safe("Hemoglobin")
verify_safe("4.52")
verify_safe("12.0")
verify_safe("70")

# Check for Under-Redaction (Hospital Name?)
# verify("SURYA MANIKANTA DOCTORS PLAZA", "LOCATION") 

print("\n--- SAFETY CHECK ---")
verify_safe("105.0")
verify_safe("Glucose")
