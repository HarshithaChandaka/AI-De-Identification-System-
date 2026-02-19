from app.core.detector import detector
import sys

# Sample Lab Report based on user description
sample_text = """
SURYA MANIKANTA DOCTORS PLAZA
Patient Name: CH.Harshitha
Age: 22Yrs / Sex:F

INVESTIGATION:
COMPLETE BLOOD COUNT
Test            Result      Units       Reference Range
Hemoglobin      12.5        gm%         11.5 - 16.5
HCT             32.9        %           M: 40-54, F: 37-47
MCV             85          fl          76-96
MCH             29.0        pg          27-32
MCHC            36.3        %           31-35
PLT             2,78,000    cumm        1,50,000-4,00,000

Differential Count:
Neutrophils     70          %           40-70
Lymphocytes     24          %           20-40
Eosinophils     04          %           01-06
Monocytes       02          %           02-10
"""

print("--- Text ---")
print(sample_text)
print("--- Detections ---")
results = detector.detect_phi(sample_text)
for r in results:
    print(f"Entity: {r.entity_type}, Score: {r.score}, Start: {r.start}, End: {r.end}, Text: '{sample_text[r.start:r.end]}'")
