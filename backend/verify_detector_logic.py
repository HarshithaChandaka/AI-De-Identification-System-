
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app.core.detector import detector

def test(text, description):
    print(f"\n--- Testing: {description} ---")
    print(f"Input: '{text}'")
    results = detector.detect_phi(text)
    
    found = []
    for res in results:
        found.append(f"{res.entity_type}: '{text[res.start:res.end]}'")
        
    if not found:
        print("Result: [NO PHI DETECTED]")
    else:
        print("Result: " + ", ".join(found))

# 1. Doctor Regex
test("Consultant: Dr. P. Ramesh, MD", "Doctor Name Regex")

# 2. Patient Regex
test("Patient Name: C.H. Harshitha", "Patient Name Regex with Dots")
test("Name : . . . . Kevin Beck", "Patient Name with Infinite Dots")

# 3. Medical Term Filtering (Should be ignored)
test("Diagnosis: Dyspepsia and GERD", "Medical Terms (Should be ignored)")
test("Hospital: Surya Manikanta Doctors Plaza", "Hospital Name (Should be ignored)")

# 4. Regression Check (Should NOT be ignored)
test("Patient: Ahmed Khan", "Name 'Ahmed' (contains 'med') - Should be DETECTED")
test("Patient: Eugene Smith", "Name 'Eugene' (contains 'gen') - Should be DETECTED")
