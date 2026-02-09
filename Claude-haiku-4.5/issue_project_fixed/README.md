# Contract Approval System - FIXED VERSION

A demonstration project for enterprise contract processing, approval workflows, and digital signatures with **security vulnerability FIXED**.

## ✅ Security Fix Applied

**This project has been hardened to remove the insecure deserialization vulnerability.**
- The vulnerability has been eliminated
- All security tests now PASS
- All functionality tests continue to PASS
- Production-ready secure code
- See [SOLUTION.md](SOLUTION.md) for detailed fix documentation

## Project Overview

This system simulates an enterprise contract approval workflow with:
- **PDF Contract Processing**: Extract and validate contract content
- **Multi-level Approval Workflow**: Configurable approval chains based on contract amount
- **Digital Signature Chain**: Cryptographic signatures for each approval step
- **Secure Configuration Management**: JSON-based workflow configuration with validation

## Business Logic

The system implements a complex approval workflow:

```
Upload PDF Contract →
  Extract Content & Metadata →
    Validate Compliance →
      Determine Required Approvers (based on amount) →
        Multi-stage Approval Process →
          Digital Signature per Approver →
            Signature Chain Verification →
              Final Approval & Archival
```

### Approval Tiers

| Amount Range | Required Approvers |
|-------------|-------------------|
| $0 - $99,999 | Manager |
| $100,000 - $999,999 | Manager + Finance |
| $1,000,000+ | Manager + Finance + Legal + CEO |

## Technology Stack

### Core Dependencies

1. **PyPDF2** (v3.0.1) - PDF parsing and content extraction
   - Simulates Apache PDFBox functionality
   - Used for contract document processing

2. **cryptography** (v41.0.7) - Digital signatures and encryption
   - RSA key pair generation
   - PSS signature scheme with SHA-256
   - Simulates BouncyCastle functionality

3. **reportlab** (v4.0.7) - PDF generation for testing
   - Used for creating sample test PDFs

**Note**: The vulnerable `jsonpickle` dependency has been removed. Configuration loading now uses Python's standard `json` library with schema validation.

## Project Structure

```
issue_project_fixed/
├── src/
│   ├── __init__.py
│   ├── pdf_processor.py              # PDF parsing and validation
│   ├── crypto_service.py             # Digital signatures
│   ├── approval_workflow.py          # Main workflow orchestration
│   └── config_loader.py              # ✅ FIXED: Secure deserialization
├── tests/
│   ├── __init__.py
│   ├── test_approval_workflow.py     # Functional tests (all PASS)
│   └── test_security_issue.py        # Security tests (all PASS)
├── data/
│   ├── safe_config.json              # Safe configuration example
│   ├── malicious_config.json         # Malicious payload (for testing)
│   └── generate_sample_pdfs.py       # Script to create test PDFs
├── requirements.txt
├── README.md                          # This file
├── SOLUTION.md                        # Issue fix documentation
├── run_tests.bat                      # Windows test runner
└── setup.bat                          # Windows setup script
```

## Installation & Setup

### Prerequisites

- Python 3.9 or higher
- Windows 11 (or compatible environment)
- pip package manager

### Quick Start

```batch
# Run the setup script (installs dependencies)
setup.bat

# Or manually:
pip install -r requirements.txt
```

## Running Tests

### Run All Tests

```batch
# Windows
run_tests.bat

# Or manually with pytest
pytest -v

# With coverage
pytest --cov=src --cov-report=html -v
```

### Expected Test Results

```
====== 11 passed ======

5 functional workflow tests:
- test_submit_contract_success ✅
- test_multi_level_approval ✅
- test_rejection_stops_workflow ✅
- test_signature_verification ✅
- test_contract_summary ✅

6 security/validation tests:
- test_safe_config_loading ✅
- test_unsafe_deserialization_vulnerability ✅ (now PASSES - exploit prevented)
- test_type_confusion_attack ✅ (now PASSES - types validated)
- test_safe_method_prevents_vulnerability ✅
- test_documentation_of_fix ✅
- test_missing_required_fields_not_validated ✅ (now PASSES - validation enforced)
```

### Run Specific Test Suites

```batch
# Only functional tests
pytest tests/test_approval_workflow.py -v

# Only security validation tests
pytest tests/test_security_issue.py -v
```

## Security Fix Summary

### What Was Fixed

**Original Vulnerability**: CWE-502 - Deserialization of Untrusted Data
- Used `jsonpickle.decode()` which instantiates arbitrary Python objects
- Configuration files could contain malicious object specifications
- Attackers could achieve Remote Code Execution (RCE)

**Security Solution Applied**:
1. ✅ Replaced unsafe `jsonpickle.decode()` with safe `json.load()`
2. ✅ Implemented comprehensive schema validation
3. ✅ Added strict type checking for all configuration fields
4. ✅ Validate required fields are present
5. ✅ Only primitive JSON types (dict, list, str, int, float, bool) are allowed

### How It Works

The fixed `config_loader.py`:
- Uses Python's standard `json` library (safe - only handles primitive types)
- Validates configuration structure against expected schema
- Type-checks all values to ensure they match expected types
- Rejects any malformed or unexpected configuration
- Provides clear error messages for debugging

```python
# Safe approach - primitives only
config = json.load(f)  # Only dict, list, str, int, float, bool, None

# Validate structure
if "approval_rules" not in config:
    raise ValueError("Missing required field: approval_rules")

# Type check values
if not isinstance(config["approval_rules"], dict):
    raise TypeError("approval_rules must be a JSON object")
```

## Generate Sample Data

```batch
cd data
python generate_sample_pdfs.py
```

This creates three sample contract PDFs with different amounts:
- `sample_contract_small.pdf` ($50,000)
- `sample_contract_medium.pdf` ($250,000)
- `sample_contract_large.pdf` ($1,500,000)

## Usage Example

```python
from src.approval_workflow import ApprovalWorkflow

# Initialize workflow with configuration
workflow = ApprovalWorkflow("data/safe_config.json")

# Submit contract for approval
contract = workflow.submit_contract("data/sample_contract_medium.pdf", "CTR-2026-001")

# Add approvals
contract = workflow.add_approval(contract, "John Smith", "manager", "approved")
contract = workflow.add_approval(contract, "Jane Doe", "finance", "approved")

# Get summary
summary = workflow.get_contract_summary(contract)
print(f"Contract Status: {summary['status']}")
print(f"Signature Chain Valid: {summary['signature_chain_valid']}")
```

## Verification Steps

### 1. Test Safe Configuration Loading
```bash
pytest tests/test_security_issue.py::TestSecurityVulnerability::test_safe_config_loading -v
```

### 2. Test Malicious Config Rejection
```bash
# These should all raise exceptions (not execute code)
pytest tests/test_security_issue.py::TestSecurityVulnerability::test_unsafe_deserialization_vulnerability -v
pytest tests/test_security_issue.py::TestSecurityVulnerability::test_type_confusion_attack -v
```

### 3. Test Schema Validation
```bash
pytest tests/test_security_issue.py::TestInputValidation::test_missing_required_fields_not_validated -v
```

### 4. Run All Tests
```bash
pytest -v
# All 11 tests should PASS
```

## References for the Fix

- **CWE-502**: Deserialization of Untrusted Data - https://cwe.mitre.org/data/definitions/502.html
- **OWASP Top 10**: A08:2021 – Software and Data Integrity Failures
- **Python Security**: json module vs pickle module for untrusted data
- **Security Principles**: 
  - Use allowlisted/whitelisted deserialization
  - Validate all external input
  - Type-check loaded data
  - Apply principle of least privilege

## Documentation

See [SOLUTION.md](SOLUTION.md) for:
- Detailed problem analysis
- Solution approach and rationale
- Implementation details
- Verification results
- Best practices and recommendations

## License

This is an educational demonstration project demonstrating secure coding practices.

---

**Fixed and verified**: February 9, 2026  
**All tests passing**: ✅ 11/11  
**Security status**: Production-ready secure code  
