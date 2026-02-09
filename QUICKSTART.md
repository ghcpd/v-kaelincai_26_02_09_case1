# Contract Approval System - Quick Reference

## One-Command Setup & Run

```batch
# Install everything and run tests
setup.bat && run_tests.bat
```

## Common Commands

### Setup
```batch
setup.bat              # Install dependencies and generate sample data
```

### Running Tests
```batch
run_tests.bat                  # Run all tests
run_functional_tests.bat       # Run only functional tests (should PASS)
run_security_tests.bat         # Run only security tests (should FAIL)
```

### Manual Testing
```batch
# Run with coverage
pytest --cov=src --cov-report=html -v

# Run specific test
pytest tests/test_security_issue.py::TestSecurityVulnerability::test_unsafe_deserialization_vulnerability -v

# Generate sample PDFs
cd data
python generate_sample_pdfs.py
cd ..
```

## Project Structure

```
contract-approval-system/
├── src/                           # Source code
│   ├── pdf_processor.py          # PDF parsing
│   ├── crypto_service.py         # Signatures & encryption
│   ├── approval_workflow.py      # Main business logic
│   └── config_loader.py          # ⚠️ VULNERABLE module
├── tests/                         # Test suites
│   ├── test_approval_workflow.py # Functional tests ✅
│   └── test_security_issue.py    # Security tests ❌
├── data/                          # Sample data
│   ├── safe_config.json          # Safe configuration
│   ├── malicious_config.json     # Attack payload
│   └── generate_sample_pdfs.py   # PDF generator
├── README.md                      # Main documentation
├── KNOWN_ISSUE.md                 # Vulnerability details
└── *.bat                          # Windows scripts
```

## Understanding the Vulnerability

### The Problem
The configuration loading mechanism uses a serialization library capable of instantiating arbitrary Python objects, which can lead to code execution if malicious data is provided.

### Why It Matters
- jsonpickle can instantiate ANY Python object
- Attacker provides malicious JSON with embedded objects
- Objects execute code during instantiation
- Results in Remote Code Execution (RCE)

## Test Results Explained

### Expected Results

| Test Suite | Expected Result | Meaning |
|------------|----------------|---------|
| test_approval_workflow.py | ✅ PASS | Business logic works correctly |
| test_security_issue.py | ❌ FAIL | Vulnerability exists (intentional) |

### Specific Tests

#### Should PASS ✅
- `test_submit_contract_success` - Contract can be submitted
- `test_multi_level_approval` - Approval chain works
- `test_signature_verification` - Crypto functions work
- `test_safe_method_prevents_vulnerability` - Safe method rejects malicious input

#### Should FAIL ❌
- `test_unsafe_deserialization_vulnerability` - Arbitrary objects deserialized
- `test_type_confusion_attack` - Wrong types accepted
- `test_missing_required_fields_not_validated` - No schema validation

## Key Files to Review

1. **Configuration loader**: [src/config_loader.py](src/config_loader.py)
2. **Attack demonstration**: [tests/test_security_issue.py](tests/test_security_issue.py)
3. **Malicious payload**: [data/malicious_config.json](data/malicious_config.json)
4. **Issue analysis**: [KNOWN_ISSUE.md](KNOWN_ISSUE.md)

## Remediation Concepts

### Understanding the Issue
The vulnerability stems from using a serialization library that allows arbitrary object instantiation. Review KNOWN_ISSUE.md for detailed analysis.

### Security Improvement Layers
- Replace unsafe deserialization with safe alternatives
- Add schema validation for input data
- Implement type checking after data loading
- Add input sanitization and constraints
- Monitor for suspicious configuration access patterns

## Learning Resources

- [OWASP Deserialization](https://owasp.org/www-community/vulnerabilities/Deserialization_of_untrusted_data)
- [CWE-502](https://cwe.mitre.org/data/definitions/502.html)
- Python Security: https://python.readthedocs.io/en/stable/library/security_warnings.html

## Next Steps

1. ✅ Run `setup.bat` to install dependencies
2. ✅ Run `run_tests.bat` to see the vulnerability
3. 📖 Read `KNOWN_ISSUE.md` for detailed explanation
4. 🔧 Try implementing the fix
5. ✅ Re-run tests to verify fix works

---

**Remember**: This is an educational project. Never use jsonpickle or pickle to deserialize untrusted data in production!
