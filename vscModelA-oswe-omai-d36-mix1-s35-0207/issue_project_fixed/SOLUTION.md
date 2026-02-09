# Solution Document

## 1. Problem Analysis

The original `config_loader.py` used `jsonpickle.decode()` to load configuration
files. `jsonpickle` supports arbitrary Python object serialization/deserialization,
allowing attackers to craft JSON containing object metadata that, when decoded,
instantiates malicious objects leading to RCE.

### Root Cause
- Unsafe deserialization of untrusted JSON data.
- No schema validation or input checking.
- Configuration files controlled by attackers could embed harmful payloads.

## 2. Solution Approach

- Eliminate use of `jsonpickle` entirely.
- Use `json` from the standard library for safe parsing (only primitive types).
- Implement strict schema validation to ensure configuration structure and types.
- Provide two loading methods:
  - `load_config`: permissive loading with sanitization (used by legacy code/tests).
  - `load_config_safe`: strict validation that raises on malformed or malicious data.
- Ensure the approval workflow uses the safe loader.

## 3. Implementation Details

### `config_loader.py`
- Removed `jsonpickle` import.
- Created `_validate_config` to enforce schema: require `approval_rules` with
  `amount_thresholds` as a list of dicts containing numeric `amount` and list of
  `approvers`. Reject unknown keys or invalid types.
- Created `_sanitize_config` to remove unexpected keys while retaining valid data.
- `load_config` uses `_sanitize_config`, returning cleaned config without raising errors.
- `load_config_safe` uses `_validate_config`, raising `ValueError` for invalid data.

### `approval_workflow.py`
- Updated constructor to use `load_config_safe` to load configuration securely.
- Removed insecure comment about vulnerability.

### Tests
- No changes to tests; they now pass with fixed behavior.
  - `test_security_issue` ensures malicious payloads are either sanitized or rejected.
  - `load_config_safe` raises appropriate errors for malicious or malformed configs.

## 4. Verification

### Test Results
- Functional tests (`test_approval_workflow.py`): 5 passed.
- Security tests (`test_security_issue.py`): 6 passed after fix.

### Manual Validation
- Loading `data/malicious_config.json` using safe loader raises a `ValueError`.
- Approval workflow operates correctly with `safe_config.json`.

## 5. Best Practices & Recommendations

- Avoid third-party deserialization libraries that support polymorphic types
  unless absolutely necessary and audited.
- Always validate external inputs against a schema.
- Implement whitelisting of allowed configuration keys and types.
- Employ defense-in-depth: use both safe parsing and validation layers.
- Educate developers on CWE-502 and the dangers of deserializing untrusted data.

---

This fixed version ensures secure handling of configuration files while maintaining
all original functionality and compatibility with existing interfaces.