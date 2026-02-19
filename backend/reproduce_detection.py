from app.core.detector import detector
import sys

sample_text = """
MEDI-COVER HOSPITAL
Patient Medical Report

Patient Name: CH.Harshitha
DOB: 01/15/1980
Age: 22Yrs / Sex:F
MRN: MRN-12345
Date: February 17, 2026

History:
Patient complains of headache.

Signed,
Dr. Alice Smith
"""

print("--- Text ---")
print(sample_text)
print("--- Detections ---")
results = detector.detect_phi(sample_text)
for r in results:
    print(f"Entity: {r.entity_type}, Score: {r.score}, Start: {r.start}, End: {r.end}, Text: '{sample_text[r.start:r.end]}'")
