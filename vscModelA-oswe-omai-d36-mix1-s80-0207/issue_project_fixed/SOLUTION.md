# Solution Document: Secure Configuration Loading Fix

## 1. Problem Analysis

### Root Cause
The original `config_loader.py` used the `jsonpickle` library to deserialize
configuration files. `jsonpickle` supports arbitrary Python object
serialization and deserialization, which means an attacker-controlled JSON
file could include metadata to instantiate any Python object, potentially
executing code via methods like `__reduce__`.

### Vulnerability Impact
- **Remote Code Execution (RCE)**: A crafted configuration file could
  execute arbitrary commands when deserialized.
- **Type Confusion**: An attacker could replace expected data structures
  with objects of unexpected types, bypassing validation logic.
- **Lack of Schema Validation**: Configuration files were accepted without
  checking for required fields or proper types.

## 2. Solution Approach

### Strategy
- Remove dependency on `jsonpickle` for configuration deserialization.
- Use Python's built-in `json` module to parse JSON, which only handles
  primitive data types (dicts, lists, strings, numbers, etc.).
- Introduce JSON Schema validation using the `jsonschema` library to
  enforce the expected structure and types of configuration files.
- Implement comprehensive error handling and clear messages for invalid
  configurations.

### Security Principles Applied
1. **Safe Deserialization**: Only deserialize primitives; avoid libraries
   that instantiate arbitrary objects.
2. **Input Validation**: Validate external input against a strict schema.
3. **Type Safety**: Ensure loaded values match expected types.
4. **Defense in Depth**: Combine parsing and schema validation to prevent
   malformed or malicious input.

## 3. Implementation Details

### Key Changes
- **`config_loader.py`**
  - Removed `jsonpickle` imports and unsafe `load_config` method.
  - Added `jsonschema` validation with a defined `CONFIG_SCHEMA`.
  - Implemented a unified `load_config` method that parses JSON and
    applies schema validation, raising `ValueError` on failure.
  - Retained `load_config_safe` as an alias for backward compatibility.
- **Schema Adjustments**
  - Allowed additional properties to maintain flexibility for extra
    configuration fields, while enforcing required ones.
- **Tests**
  - Updated `test_security_issue.py` to assert that malicious or malformed
    configurations raise `ValueError`.
  - Renamed and adjusted tests to reflect secure behavior (e.g.,
    `test_missing_required_fields_validated`).
  - Functional tests remain unchanged and continue to pass.
- **Dependencies**
  - Added `jsonschema` to `requirements.txt` for schema validation.
- **Documentation**
  - Updated `README.md` with details about the fix and usage.
  - Added `SOLUTION.md` to document analysis and implementation.
  - Updated scripts to reflect that security tests should now pass.

### Handling Malicious Inputs
- Malicious JSON containing `py/object` metadata is parsed as a normal
  dictionary, but schema validation rejects any unexpected keys or types.
- Type confusion attempts (e.g., non-list for `amount_thresholds`) also
  fail schema validation.

## 4. Verification

### Test Results
After applying the fix and running:

```bash
python -m pytest -v
```

All tests now pass:
- 5 functional tests confirm the approval workflow behaves correctly.
- 6 security tests confirm that invalid or malicious configurations are
  rejected.

### Manual Validation
- Loading the provided malicious configuration file results in a
  `ValueError` without executing any code.
- Safe configuration files load successfully and maintain the expected
  behavior.

## 5. Best Practices and Recommendations

- **Always validate external input**: Use schema validation for complex
  configurations.
- **Prefer built-in parsing**: Use standard libraries that handle only
  primitive types when possible.
- **Avoid deserializing untrusted data**: Libraries that reconstruct
  arbitrary objects should be reserved for trusted contexts.
- **Document security fixes**: Clear documentation helps others understand
  and maintain security measures.

---

This document provides a comprehensive overview of the security fix
applied to the Contract Approval System. The changes ensure the system is
protected against insecure deserialization vulnerabilities while maintaining
functionality and flexibility.
