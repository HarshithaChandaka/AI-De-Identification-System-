import os
from app.core.detector import detector
from presidio_analyzer import RecognizerResult

# Mock Text based on User's Screenshot
sample_text = """
NMK
KAZI MEDICAL LABORATORY
Report ID: 725
Sex / Age: Male / 38y
Referred By: SELF
Reg Date: 11/4/2025
Test Name Result Reference Range Unit
COMPLETE BLOOD COUNT (CBC)
W.B.C Total Count 10,90 4000 - 11000 /cumm
"""

print(f"--- ANALYZING TEXT ---\n{sample_text}\n----------------------")

# 1. Run Detection
results = detector.detect_phi(sample_text)

print(f"\n--- FOUND {len(results)} ENTITIES ---")
for res in results:
    entity_text = sample_text[res.start:res.end]
    source = "LLM" if res.score == 0.95 else "Presidio" # Heuristic based on code
    print(f"[{source}] Entity: '{entity_text}' | Type: {res.entity_type} | Score: {res.score}")

# 2. Specific Checks
male_redacted = any(sample_text[r.start:r.end].lower() == "male" for r in results)
self_redacted = any(sample_text[r.start:r.end].lower() == "self" for r in results)
date_redacted = any("11/4/2025" in sample_text[r.start:r.end] for r in results)

print(f"\n--- VERIFICATION ---")
print(f"Over-redaction 'Male' detected? {male_redacted} (Should be False)")
print(f"Over-redaction 'SELF' detected? {self_redacted} (Should be False)")
print(f"Under-redaction 'Date' detected? {date_redacted} (Should be True)")
