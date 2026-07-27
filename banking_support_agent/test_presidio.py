from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import RecognizerResult

# Initialize engines
analyzer = AnalyzerEngine()
anonymizer = AnonymizerEngine()

# Test text with PII
test_text = "My account number is 4532-1111-2222-3333 and my SSN is 123-45-6789. Call me at 555-0123."

# Detect PII
results = analyzer.analyze(text=test_text, language="en")
print("🔍 Detected PII:")
for result in results:
    print(f"  - {result.entity_type}: {test_text[result.start:result.end]}")

# Convert results to correct type for anonymizer
analyzer_results = [RecognizerResult(entity_type=r.entity_type, start=r.start, end=r.end, score=r.score) for r in results]

# Mask PII
masked_text = anonymizer.anonymize(text=test_text, analyzer_results=analyzer_results)
print(f"\n🔐 Masked text: {masked_text.text}")
