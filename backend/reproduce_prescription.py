from app.core.detector import detector
import sys

# Sample Prescription Report based on user description
sample_text = """
CITY HOSPITAL
Prescription Service

Dr. Anjali Gupta (MD, Cardiology)
Lic: 88776655

Patient: Mr. Rajesh Kumar
Age: 45
Date: 17/02/2026

Vitals:
BP: 120/80 mmHg
Pulse: 72 bpm
SPO2: 98%
Temp: 98.6 F

Diagnosis:
Hypertension
Type 2 Diabetes Mellitus

Rx:
1. Tab. Amlodipine 5mg - 1-0-0
2. Tab. Metformin 500mg - 1-0-1

Advice:
Regular exercise.
Review after 15 days.
"""

print("--- Text ---")
print(sample_text)
print("--- Detections ---")
results = detector.detect_phi(sample_text)
for r in results:
    print(f"Entity: {r.entity_type}, Score: {r.score}, Start: {r.start}, End: {r.end}, Text: '{sample_text[r.start:r.end]}'")
