# Contract Approval System

A demonstration project for enterprise contract processing, approval workflows, and digital signatures with an intentionally planted security vulnerability.

## ⚠️ Security Warning

**This project contains an intentional security vulnerability for educational purposes.**  
- **DO NOT use this code in production**
- The vulnerability demonstrates insecure deserialization in third-party dependencies
- See [KNOWN_ISSUE.md](KNOWN_ISSUE.md) for details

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

3. **jsonpickle** (v3.0.2) - Configuration serialization
   - **⚠️ Contains vulnerability**: Unsafe deserialization
   - Simulates Jackson polymorphic type handling issues
   - Allows arbitrary Python object instantiation

## Project Structure

```
contract-approval-system/
├── src/
│   ├── __init__.py
│   ├── pdf_processor.py       # PDF parsing and validation
│   ├── crypto_service.py      # Digital signatures
│   ├── approval_workflow.py   # Main workflow orchestration
│   └── config_loader.py       # ⚠️ VULNERABLE: Insecure deserialization
├── tests/
│   ├── __init__.py
│   ├── test_approval_workflow.py  # Functional tests
│   └── test_security_issue.py     # Tests demonstrating vulnerability
├── data/
│   ├── safe_config.json           # Safe configuration example
│   ├── malicious_config.json      # Malicious payload example
│   └── generate_sample_pdfs.py    # Script to create test PDFs
├── requirements.txt
├── README.md
├── KNOWN_ISSUE.md
├── run_tests.bat              # Windows test runner
└── setup.bat                  # Windows setup script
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

### Security Tests ❌
The security vulnerability tests should **FAIL**, exposing:
- **Insecure Deserialization**: Arbitrary object instantiation from JSON
- **Type Confusion**: Unexpected object types bypassing validation
- **Remote Code Execution Risk**: Malicious payloads in configuration files

## Vulnerability Details

### Issue Type
**CWE-502: Deserialization of Untrusted Data**  
**Category**: Dependency Security - Third-party library vulnerabilities

### Root Cause
The system uses a third-party serialization library that supports deserializing arbitrary Python objects from JSON data. This functionality can be exploited by attackers who provide specially crafted configuration files containing malicious object specifications.

### Attack Scenario
1. Attacker provides malicious JSON configuration file
2. Configuration contains embedded Python object metadata
3. `jsonpickle.decode()` instantiates arbitrary objects
4. Malicious objects execute code via `__reduce__` or `__init__`
5. Results in Remote Code Execution (RCE)

### Reproduction
Run the security tests to see the vulnerability in action:
```batch
pytest tests/test_security_issue.py -v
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

## Known Issues

See [KNOWN_ISSUE.md](KNOWN_ISSUE.md) for detailed information about:
- Vulnerability description
- Attack vectors
- Fix recommendations
- Testing approach

## Educational Purpose

This project demonstrates:
1. **Complex business logic implementation** with multiple approval stages
2. **Integration of third-party libraries** for PDF, crypto, and serialization
3. **Real-world vulnerability patterns** in dependency management
4. **Test-driven security validation** with automated exploit detection

## License

This is an educational demonstration project. Not for production use.

## References

- CWE-502: Deserialization of Untrusted Data
- OWASP Top 10: A08:2021 – Software and Data Integrity Failures
- CVE-2023-35116: Jackson polymorphic deserialization vulnerability (reference)
