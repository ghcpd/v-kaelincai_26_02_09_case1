# Contract Approval System (Fixed Version)

This is a secured and updated version of the contract approval system with the
critical deserialization vulnerability removed.

## Security Fix
- Replaced unsafe `jsonpickle` deserialization with standard `json` loading.
- Added strict configuration schema validation.
- Input is sanitized and validated to prevent arbitrary object instantiation.
- All configuration-related tests now pass, proving the vulnerability is fixed.

## Project Overview

Features remain the same as the original project:
- PDF contract processing and validation
- Configurable multi-level approval workflows
- Digital signature chain for approvals
- Secure configuration loading and validation

## Getting Started

### Installation

```batch
# Install dependencies
pip install -r requirements.txt
```

### Running Tests

Run all tests:

```batch
pytest -v
```

All tests should pass (11/11).

## Usage Example

```python
from src.approval_workflow import ApprovalWorkflow

workflow = ApprovalWorkflow("data/safe_config.json")
contract = workflow.submit_contract("data/sample_contract_medium.pdf", "CTR-2026-001")
contract = workflow.add_approval(contract, "John Smith", "manager", "approved")
contract = workflow.add_approval(contract, "Jane Doe", "finance", "approved")
summary = workflow.get_contract_summary(contract)
print(summary)
```

## License

Educational demonstration. Not for production use.
