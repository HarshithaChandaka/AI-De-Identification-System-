import os
import json
from typing import List, Dict, Any, Tuple
from openai import OpenAI
from presidio_analyzer import RecognizerResult

from dotenv import load_dotenv

class LLMDetector:
    def __init__(self):
        # Load environment variables explicitly to ensure they are available
        load_dotenv()
        
        # Configuration from Environment
        self.provider = os.getenv("LLM_PROVIDER", "openai").lower()
        self.model = os.getenv("LLM_MODEL", "gpt-4o")
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.groq_api_key = os.getenv("GROQ_API_KEY")
        self.base_url = os.getenv("LLM_BASE_URL", None)

        self.client = None
        
        if self.provider == "ollama":
            # For Ollama, use OpenAI client with local base_url
            try:
                self.client = OpenAI(
                    base_url=self.base_url or "http://localhost:11434/v1",
                    api_key="ollama",
                    timeout=20.0
                )
                print(f"✅ LLM: Connected to Ollama (Model: {self.model})")
            except Exception as e:
                print(f"❌ LLM: Failed to connect to Ollama. Error: {e}")

        elif self.provider == "groq":
            # Groq uses an OpenAI-compatible API — just point to their endpoint
            groq_key = self.groq_api_key
            if groq_key:
                self.client = OpenAI(
                    api_key=groq_key,
                    base_url=self.base_url or "https://api.groq.com/openai/v1",
                )
                print(f"✅ LLM: Connected to Groq (Model: {self.model})")
            else:
                print("❌ LLM: GROQ_API_KEY not set in .env")
                
        elif self.api_key:
            # Default OpenAI
            final_base_url = None if self.provider == "openai" else self.base_url
            self.client = OpenAI(
                api_key=self.api_key,
                base_url=final_base_url
            )
            print(f"✅ LLM: Connected to {'Custom Provider' if final_base_url else 'OpenAI'} (Model: {self.model})")

    def detect(self, text: str) -> List[RecognizerResult]:
        """
        Detect PHI references using LLM.
        Returns a list of Presidio RecognizerResult objects.
        """
        # DEBUG: Log to file for visibility
        with open("llm_debug.txt", "a") as f:
            f.write(f"\n\n--- LLM REQUEST ({len(text)} chars) ---\n")
            f.write(text[:500] + "..." if len(text) > 500 else text)

        try:
            # Prepare arguments for client.chat.completions.create
            kwargs = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": """You are a HIPAA de-identification expert. Your ONLY job is to find Protected Health Information (PHI) in medical text.

RETURN ONLY a JSON array. No explanation, no markdown, no surrounding text. Just the raw JSON array.

FIND AND RETURN ONLY these PHI identifiers:
1. PERSON - Patient names, doctor names, technician names, relative names (e.g., "Mubin Sayed", "Dr. P. Ramesh", "CH Harshitha")
2. DATE - Any calendar date in ANY format. See all examples below.
3. AGE - Age values (e.g., "39y", "22Yrs", "Age: 45", "42 Years")
4. PHONE_NUMBER - Phone, fax, mobile numbers (e.g., "7411783298", "+91-9866096887")
5. EMAIL_ADDRESS - Email addresses
6. LOCATION - Specific street addresses with building/road details (e.g., "B.M: NAGTHAN BUILDING, OPP KANNAT MASJID, JM: ROAD, VIJAYAPURA 586101")
7. MRN - Medical record numbers, report IDs, patient IDs (e.g., "Report ID: 725", "ID No: 17/01/26/00")

=== DATE FORMATS — FIND ALL OF THESE ===
Numeric with slash:    19/04/2024  |  04/19/2024  |  11/4/2025  |  1/5/2024
Numeric with dash:     19-04-2024  |  04-19-2024  |  11-04-2025  |  2024-04-19
Numeric with dot:      19.04.2024  |  04.19.2024  |  11.4.2025
Short year:            19/04/24    |  04-19-24
Written month:         19 April 2024  |  April 19, 2024  |  19th April, 2024
Abbreviated month:     19 Apr 2024  |  Apr 19, 2024  |  19-Apr-2024  |  Jan 5, 2024
Month name only+year:  April 2024  |  Jan 2024
With context label:    Reg Date: 11/4/2025  |  DOB: 19-04-1985  |  Date: 01/05/2024
                       Collected: 01/05/2024  |  Reported on: 19 Apr 2024

=== DO NOT RETURN (NOT DATES) ===
- Lab result values (integers): 65, 30, 03, 02, 8500, 19, 28
- Lab result values (decimals): 12.0, 32.9, 79.9, 29.0, 4.12, 14.8, 10.90, 0.8, 3.2, 1.1, 5.53, 30.1, 8.7, 6.0
- Reference ranges (with dash): 40-75, 4000-11000, 4.2-5.8, 12-17, 0-1, 1-6, 0.9-1.5, 3.5-7.2
- Reference ranges (with semicolons): M:0.9-1.5;F:0.8-1.3, M:3.5-7.2;F:2.5-5.6
- Ratios or scores: 6.0, 4.5:1, 5.1
- Units: mg%, Gms%, Cumm, fl, pg, %, mg/dl, mEq/L
- Test names: CBC, Hemoglobin, Eosinophil, Neutrophils, WBC, RBC, HCT, MCV, MCH, MCHC
- Table headers: Test Name, Result, Reference Range, Unit, Flag
- Gender: Male, Female
- Referral: SELF, Walk-in
- IMPORTANT: A number like "12.0" or "32.9" is a lab value, NOT a date. Dates always have a day, month, AND year together (e.g., 19/04/2024). A single decimal number is NEVER a date.

=== CRITICAL RULES ===
- Return the EXACT text as it appears in the document (do NOT reformat dates)
- Use ONLY these entity_type values: PERSON, DATE, AGE, PHONE_NUMBER, EMAIL_ADDRESS, LOCATION, MRN
- If nothing is PHI, return: []

=== FEW-SHOT EXAMPLE ===
Input text: "Patient Name: Mr. Mubin Sayed  Report ID: 725  Sex/Age: Male 39y  Phone: 7411783298  Reg Date: 11/4/2025  WBC Total Count 10,90  Neutrophils 65  40-75  Lymphocyte 30  20-45  Eosinophil 03  1-6"
Output:
[
  {"text": "Mr. Mubin Sayed", "entity_type": "PERSON"},
  {"text": "725", "entity_type": "MRN"},
  {"text": "39y", "entity_type": "AGE"},
  {"text": "7411783298", "entity_type": "PHONE_NUMBER"},
  {"text": "11/4/2025", "entity_type": "DATE"}
]
Note: 10,90 / 65 / 30 / 03 / 40-75 / 20-45 / 1-6 are lab values — DO NOT include them."""},
                    {"role": "user", "content": text}
                ],
                "temperature": 0,
            }
            
            # Only use JSON mode for OpenAI models or if explicitly supported
            # Llama 3 via Ollama might fail with strict JSON mode, so we skip it or prompt better.
            # However, new Ollama versions support format="json". 
            # For now, let's keep it conditioned on OpenAI to be safe, or if using a recent model.
            # Only use JSON mode for OpenAI models or if explicitly supported
            # Llama 3 via Ollama might fail with strict JSON mode, so we skip it or prompt better.
            # However, new Ollama versions support format="json". 
            # For now, let's keep it conditioned on OpenAI to be safe, or if using a recent model.
            if self.provider == "openai":
                kwargs["response_format"] = { "type": "json_object" }
            elif self.provider == "ollama":
                 # Update: Llama 3 on Ollama works better with "format": "json" (raw API) or via prompt.
                 # Python Client wrapper might not map response_format correctly for older Ollama.
                 # Let's TRY it, but if it fails, we catch it.
                 kwargs["response_format"] = { "type": "json_object" }

            try:
                response = self.client.chat.completions.create(**kwargs)
                content = response.choices[0].message.content
                
                # DEBUG: Log response
                with open("llm_debug.txt", "a") as f:
                    f.write(f"\n--- LLM RESPONSE ---\n{content}\n")

                if not content or not content.strip():
                    with open("llm_debug.txt", "a") as f:
                        f.write("⚠️ LLM returned empty content (possible rate limit)\n")
                    return []

                # Strip markdown code blocks BEFORE parsing JSON
                # Groq/Llama often wraps JSON in ```json ... ``` blocks
                stripped = content.strip()
                if "```json" in stripped:
                    stripped = stripped.split("```json")[1].split("```")[0].strip()
                elif "```" in stripped:
                    stripped = stripped.split("```")[1].split("```")[0].strip()
                
                # Extract just the JSON array if there's surrounding text
                if not stripped.startswith("[") and "[" in stripped:
                    stripped = "[" + stripped.split("[", 1)[1]
                if not stripped.endswith("]") and "]" in stripped:
                    stripped = stripped.rsplit("]", 1)[0] + "]"

                try:
                    data = json.loads(stripped)
                except json.JSONDecodeError as je:
                    with open("llm_debug.txt", "a") as f:
                        f.write(f"❌ JSON Parse Error: {je}\nRaw: {stripped[:200]}\n")
                    return []

                # Handle potential wrapper keys if the model adds them (e.g. {"phi": [...]})
                if isinstance(data, dict):
                    # Try to find a list value
                    for key, value in data.items():
                        if isinstance(value, list):
                            data = value
                            break
                    else:
                        # If returned single dict not in list
                        if "text" in data:
                            data = [data]
                        else:
                             return []
                if isinstance(data, dict):
                    # Try to find a list value
                    for key, value in data.items():
                        if isinstance(value, list):
                            data = value
                            break
                    else:
                        # If returned single dict not in list
                        if "text" in data:
                            data = [data]
                        else:
                             return []

            except Exception as e:
                error_msg = f"❌ LLM CALL FAILED: {str(e)}"
                print(error_msg)
                with open("llm_debug.txt", "a") as f:
                    f.write(f"\n{error_msg}\n")
                return []
            
            results = []

            results = []
            # Post-processing: Map text back to character indices
            # FIX: Loop to find ALL occurrences of the entity, not just the first one!
            
            # CRITICAL: Only allow HIPAA-relevant entity types from the LLM.
            # Groq/Llama often returns TEST_NAME, RESULT, REFERENCE_RANGE, MEDICAL INFORMATION etc.
            # which are NOT PHI and should NOT be redacted.
            ALLOWED_ENTITY_TYPES = {
                "PERSON", "Patient", "Doctor", "NAME",
                "DATE", "DATE_TIME", "DOB", "TIME",
                "PHONE", "PHONE_NUMBER", "TELEPHONE",
                "EMAIL", "EMAIL_ADDRESS",
                "ADDRESS", "LOCATION", "CITY", "ZIP", "ZIPCODE",
                "SSN", "SOCIAL_SECURITY",
                "MRN", "MEDICAL_RECORD", "IDENTIFIER", "REPORT_ID",
                "AGE",
                "URL", "IP", "IP_ADDRESS",
                "ACCOUNT", "LICENSE", "CERTIFICATE",
                "HEALTH_PLAN",
                "PHI",  # Generic fallback
            }

            for item in data:
                term = item.get("text")
                if not term:
                    continue
                    
                word = str(term).strip()
                if len(word) < 2: 
                    continue

                entity_type = item.get("entity_type", item.get("label", "PHI"))

                # FILTER: Skip non-HIPAA entity types entirely
                if entity_type not in ALLOWED_ENTITY_TYPES:
                    with open("llm_debug.txt", "a") as f:
                        f.write(f"SKIP (non-HIPAA type): '{word}' [{entity_type}]\n")
                    continue

                # Normalize entity types to Presidio standard names
                if entity_type in ["DATE", "Date", "DOB", "TIME"]: entity_type = "DATE_TIME"
                if entity_type in ["PERSON", "Patient", "Doctor", "NAME"]: entity_type = "PERSON"
                if entity_type in ["PHONE", "TELEPHONE"]: entity_type = "PHONE_NUMBER"
                if entity_type in ["EMAIL"]: entity_type = "EMAIL_ADDRESS"
                if entity_type in ["ADDRESS", "CITY", "ZIP", "ZIPCODE"]: entity_type = "LOCATION"
                if entity_type in ["IP"]: entity_type = "IP_ADDRESS"
                if entity_type in ["REPORT_ID", "MEDICAL_RECORD", "IDENTIFIER"]: entity_type = "MRN"

                # Text-level whitelist for known safe terms
                clean_word = word.lower().strip()
                IGNORE_TERMS = {
                    "test", "result", "results", "reference", "range", "units", "unit",
                    "flag", "interpretation", "interval", "low", "high", "abnormal",
                    "critical", "panic", "complete blood count", "differential count",
                    "reference range", "medical", "laboratory", "self", "male", "female"
                }
                if clean_word in IGNORE_TERMS:
                    with open("llm_debug.txt", "a") as f:
                        f.write(f"SKIP (whitelist): '{word}'\n")
                    continue

                # HARD GUARD: Block any entity that is purely a number, decimal, or numeric range.
                # This catches lab values (12.0, 32.9, 8500), reference ranges (40-75, 4.2-5.8),
                # and comma-formatted numbers (8,500) that the LLM incorrectly flags.
                import re
                _NUMERIC_PATTERN = re.compile(
                    r"""^
                    [\+\-]?                          # optional sign
                    [\d,]+                           # integer part (with optional commas: 8,500)
                    (\.\d+)?                         # optional decimal part
                    (\s*[-–]\s*[\d,]+(\.\d+)?)?      # optional range: 40-75, 4.2-5.8
                    \s*(%|mg%|Gms%|Cumm|fl|pg|mEq)?  # optional unit suffix
                    $""",
                    re.VERBOSE | re.IGNORECASE
                )
                if _NUMERIC_PATTERN.match(word.strip()):
                    with open("llm_debug.txt", "a") as f:
                        f.write(f"SKIP (numeric guard): '{word}' [{entity_type}]\n")
                    continue

                # Search for ALL occurrences in the text
                search_start_idx = 0
                while True:
                    start, end = self._fuzzy_find_ignoring_spaces(text, word, search_start_idx)
                    if start == -1:
                        break

                    score = 0.95
                    results.append(RecognizerResult(
                        entity_type=entity_type,
                        start=start,
                        end=end,
                        score=score,
                    ))
                    search_start_idx = end
                
                # DEBUG for Page 2 Name Issue
                if results and results[-1].start == -1: # Logic error, but just to be safe
                    pass
                elif search_start_idx == 0:
                     # Log if we found NOTHING for a term the LLM said exists
                     with open("llm_debug.txt", "a") as f:
                         f.write(f"⚠️ WARNING: LLM found '{word}' but Fuzzy Search found 0 occurrences in text.\n")
                else:
                     # Log success count
                     pass # Too noisy to log every success
            
            return results
                    # Move search forward to avoid finding same entity repeatedly if unique
                    # But be careful with common names. For now, we search from 0 or last found?
                    # Let's search from 0 as LLM gives unique entities usually.
                    
            return results

        except Exception as e:
            print(f"!!! LLM ERROR: {e}")
            return []

    def _fuzzy_find_ignoring_spaces(self, text: str, word: str, start_idx: int = 0) -> Tuple[int, int]:
        """
        Finds `word` in `text` ignoring spaces and case.
        Returns (start, end) indices in original `text`.
        """
        # Normalize: remove all whitespace from search word
        clean_word = "".join(word.split()).lower()
        if not clean_word:
            return -1, -1

        text_lower = text.lower()
        n = len(text)
        m = len(clean_word)
        
        # Simple scan
        # Find first char match, then check subsequent chars skipping spaces
        for i in range(start_idx, n):
            if text_lower[i] == clean_word[0]:
                # Candidate start
                k = 0 # index in clean_word
                j = i # index in text
                while j < n and k < m:
                    if text_lower[j].isspace():
                        j += 1
                        continue
                    if text_lower[j] == clean_word[k]:
                        j += 1
                        k += 1
                    else:
                        break
                
                if k == m:
                    # Found full match
                    return i, j
        
        return -1, -1
