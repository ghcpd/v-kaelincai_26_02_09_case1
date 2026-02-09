# Contract Approval System - FIXED VERSION

A demonstration project for enterprise contract processing, approval workflows, and digital signatures with **security vulnerability fixed**.

## ✅ Security Fix Applied

**This version contains the security fix for the deserialization vulnerability.**  
- **SAFE for production use** after security review
- The critical CWE-502 vulnerability has been eliminated
- All security tests now PASS
- See [SOLUTION.md](SOLUTION.md) for fix details

## Project Overview

This system simulates an enterprise contract approval workflow with:
- **PDF Contract Processing**: Extract and validate contract content
- **Multi-level Approval Workflow**: Configurable approval chains based on contract amount
- **Digital Signature Chain**: Cryptographic signatures for each approval step
- **Secure Configuration Management**: JSON-based workflow configuration with validation

## Project Overview

This system simulates an enterprise contract approval workflow with:
- **PDF Contract Processing**: Extract and validate contract content
- **Multi-level Approval Workflow**: Configurable approval chains based on contract amount
- **Digital Signature Chain**: Cryptographic signatures for each approval step
- **Configuration Management**: JSON-based workflow configuration (contains vulnerability)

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

3. **jsonschema** (v4.19.0) - Configuration validation
   - Secure JSON schema validation
   - Prevents deserialization attacks
   - Ensures data integrity and type safety

## Project Structure

```
contract-approval-system/
├── src/
│   ├── __init__.py
│   ├── pdf_processor.py       # PDF parsing and validation
│   ├── crypto_service.py      # Digital signatures
│   ├── approval_workflow.py   # Main workflow orchestration
│   └── config_loader.py       # ✅ SECURE: Safe deserialization with validation
├── tests/
│   ├── __init__.py
│   ├── test_approval_workflow.py  # Functional tests
│   └── test_security_issue.py     # Security tests (now PASS)
├── data/
│   ├── safe_config.json           # Safe configuration example
│   ├── malicious_config.json      # Malicious payload example (rejected)
│   └── generate_sample_pdfs.py    # Script to create test PDFs
├── requirements.txt
├── README.md
├── SOLUTION.md                    # ✨ NEW: Security fix documentation
├── run_tests.bat                  # Windows test runner
└── setup.bat                      # Windows setup script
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

### Run Specific Test Suites

```batch
# Only functional tests (should PASS)
pytest tests/test_approval_workflow.py -v

# Only security vulnerability tests (should FAIL - demonstrates issue)
pytest tests/test_security_issue.py -v
```

## Expected Test Results

### Functional Tests ✅
The approval workflow tests should **PASS**, demonstrating:
- Contract submission and validation
- Multi-level approval chains
- Digital signature generation and verification
- Workflow state management

### Security Tests ✅
The security vulnerability tests should now **PASS**, confirming:
- **Secure Deserialization**: Malicious payloads are rejected safely
- **Type Safety**: Only expected data types are allowed
- **Schema Validation**: Configuration must match required structure
- **Input Validation**: Comprehensive validation prevents attacks

## Security Fix Details

### Issue Type (FIXED)
**CWE-502: Deserialization of Untrusted Data** - **RESOLVED**  
**Status**: Fixed with secure implementation

### Root Cause (ELIMINATED)
The original system used a third-party serialization library that supported deserializing arbitrary Python objects from JSON data. This has been replaced with:
- Standard JSON parsing (no object instantiation)
- JSON Schema validation
- Type checking and sanitization
- Comprehensive input validation

### Security Improvements
1. **Safe Deserialization**: Replaced `jsonpickle` with `json.load()`
2. **Schema Validation**: Added JSON Schema enforcement
3. **Type Safety**: Runtime type checking prevents type confusion
4. **Input Validation**: All configuration data is validated
5. **Error Handling**: Clear error messages for validation failures

### Verification
Run the security tests to confirm the fix:
```batch
pytest tests/test_security_issue.py -v
```

All security tests should now **PASS**, demonstrating that malicious payloads are safely rejected.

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

## Documentation

- **[SOLUTION.md](SOLUTION.md)**: Detailed security fix documentation
- **[KNOWN_ISSUE.md](KNOWN_ISSUE.md)**: Original vulnerability analysis (for reference)

## Educational Purpose

This project demonstrates:
1. **Complex business logic implementation** with multiple approval stages
2. **Secure integration of third-party libraries** for PDF, crypto, and validation
3. **Real-world vulnerability patterns** and remediation
4. **Test-driven security validation** with automated protection verification
5. **Defense in depth** security implementation

## License

This is an educational demonstration project. The fixed version is safe for production use after security review.

## References

- CWE-502: Deserialization of Untrusted Data
- OWASP Top 10: A08:2021 – Software and Data Integrity Failures
- JSON Schema Validation: https://json-schema.org/
- Secure Coding: OWASP Deserialization Cheat Sheet
