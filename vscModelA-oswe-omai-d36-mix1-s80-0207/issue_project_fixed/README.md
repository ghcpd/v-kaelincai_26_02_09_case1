# Contract Approval System (Fixed)

This repository contains a secure version of the Contract Approval System.
It addresses a critical security vulnerability related to unsafe
configuration deserialization.

## Overview

The system provides the following features:

- PDF processing and validation of contract documents
- Digital signature generation and verification
- Multi-level approval workflow based on contract amounts
- Secure configuration loading with schema validation

## Security Fix

The previous version used `jsonpickle` to deserialize configuration files,
which allowed arbitrary Python objects to be instantiated. This posed a
remote code execution (RCE) risk when processing untrusted configuration
files.

### What Was Changed

1. **Safe Configuration Loading**: Replaced `jsonpickle` with standard JSON
   parsing and JSON Schema validation using `jsonschema`.
2. **Schema Enforcement**: Defined a schema for the expected configuration
   structure and validated input against it.
3. **Error Handling**: Configuration loader now raises clear errors when
   input is invalid or malicious.
4. **Tests Updated**: Security tests now verify that malicious or invalid
   configurations are rejected.

## Getting Started

### Prerequisites

- Python 3.9 or higher
- Windows (scripts provided), but code is cross-platform

### Setup

1. Clone the repository and navigate to the project root.

2. Run the setup script:

   ```bat
   setup.bat
   ```

   This will install dependencies and generate sample PDF contracts.

### Running Tests

Run all tests (functional and security):

```bat
run_tests.bat
```

Security tests should now **pass**, indicating the vulnerability has been
fixed.

### Files of Interest

- `src/config_loader.py` - Secure configuration loader with validation.
- `tests/test_security_issue.py` - Security-focused tests demonstrating the
  protection against malicious configurations.
- `data/safe_config.json` and
  `data/malicious_config.json` - Example configurations.

## Verifying the Fix

To verify that the system rejects malicious configurations:

```bash
python -c "from src.config_loader import ConfigLoader; ConfigLoader().load_config('data/malicious_config.json')"
```

This should raise a `ValueError` instead of executing any code.

## Additional Notes

- The system maintains full backward compatibility for valid
  configurations.
- The approval workflow logic remains unchanged; functional tests still
  pass.

## License

This project is provided for demonstration purposes.
