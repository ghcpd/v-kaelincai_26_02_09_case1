# System Architecture & Vulnerability Flow

## System Components

```
┌─────────────────────────────────────────────────────────────┐
│                 CONTRACT APPROVAL SYSTEM                     │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐      ┌──────────────┐      ┌───────────┐ │
│  │              │      │              │      │           │ │
│  │ PDF Contract │─────▶│  Approval    │─────▶│  Digital  │ │
│  │  Processor   │      │  Workflow    │      │ Signature │ │
│  │              │      │              │      │  Service  │ │
│  └──────────────┘      └──────┬───────┘      └───────────┘ │
│                               │                             │
│                               │                             │
│                               ▼                             │
│                        ┌──────────────┐                     │
│                        │              │                     │
│                        │    Config    │  ⚠️ VULNERABLE      │
│                        │    Loader    │                     │
│                        │              │                     │
│                        └──────────────┘                     │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## Attack Flow Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│                    ATTACK SCENARIO                               │
└──────────────────────────────────────────────────────────────────┘

1. ATTACKER PREPARES MALICIOUS CONFIG
   ┌────────────────────────────────┐
   │ malicious_config.json          │
   │ ┌────────────────────────────┐ │
   │ │ {                          │ │
   │ │   "py/object": "os.system",│ │
   │ │   "py/tuple": ["calc.exe"] │ │
   │ │ }                          │ │
   │ └────────────────────────────┘ │
   └────────────────┬───────────────┘
                    │
                    ▼
2. APPLICATION LOADS CONFIG
   ┌────────────────────────────────┐
   │ System loads configuration     │
   │                                │
   │ Unsafe deserialization used    │ ⚠️ VULNERABLE
   └────────────────┬───────────────┘
                    │
                    ▼
3. ARBITRARY OBJECT DESERIALIZED
   ┌────────────────────────────────┐
   │ Python Object Instantiation    │
   │                                │
   │ __reduce__ method called       │
   │ __init__ constructors run      │
   └────────────────┬───────────────┘
                    │
                    ▼
4. CODE EXECUTION
   ┌────────────────────────────────┐
   │ ⚠️ MALICIOUS CODE RUNS          │
   │                                │
   │ System commands execute        │
   │ Attacker gains control         │
   └────────────────────────────────┘
```

## Approval Workflow (Normal Operation)

```
┌──────────────┐
│ Upload       │
│ PDF Contract │
└──────┬───────┘
       │
       ▼
┌──────────────────┐
│ Extract Content  │────▶ Amount: $250,000
│ & Validate       │      Valid: ✓
└──────┬───────────┘
       │
       ▼
┌──────────────────────────────────────┐
│ Determine Required Approvers         │
│                                      │
│ $0-$99K    → [Manager]               │
│ $100K-$999K → [Manager, Finance]     │ ◀── $250K
│ $1M+       → [Manager, Finance,      │
│              Legal, CEO]             │
└──────┬───────────────────────────────┘
       │
       ▼
┌──────────────────┐
│ Manager Approval │──┐
└──────────────────┘  │
                      │
┌──────────────────┐  │
│ Finance Approval │──┤
└──────────────────┘  │
                      │
       ┌──────────────┘
       ▼
┌──────────────────┐
│ Create Signature │
│ Chain            │
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│ ✅ APPROVED &     │
│    SIGNED        │
└──────────────────┘
```

## Test Coverage Map

```
┌─────────────────────────────────────────────────────────┐
│                 TEST COVERAGE                            │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  FUNCTIONAL TESTS (✅ Should PASS)                       │
│  ┌──────────────────────────────────────────┐          │
│  │ • test_submit_contract_success           │          │
│  │ • test_multi_level_approval              │          │
│  │ • test_rejection_stops_workflow          │          │
│  │ • test_signature_verification            │          │
│  │ • test_contract_summary                  │          │
│  └──────────────────────────────────────────┘          │
│                                                          │
│  SECURITY TESTS (❌ Should FAIL - shows vulnerability)   │
│  ┌──────────────────────────────────────────┐          │
│  │ • test_unsafe_deserialization            │ ⚠️       │
│  │ • test_type_confusion_attack             │ ⚠️       │
│  │ • test_safe_method_prevents_vuln         │ ⚠️       │
│  │ • test_missing_field_validation          │ ⚠️       │
│  └──────────────────────────────────────────┘          │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

## Security Improvement Path

```
CURRENT (Vulnerable):
┌───────────────────────────────────┐
│ Uses serialization library        │
│ with arbitrary object support     │
│                                   │
│ ⚠️ No input validation             │
│ ⚠️ No type restrictions            │
│ ⚠️ No schema enforcement           │
└───────────────────────────────────┘
           │
           │ IMPROVEMENT NEEDED
           ▼
IMPROVED (Secure):
┌───────────────────────────────────┐
│ Use safe deserialization          │
│ Limited to basic data types       │
│                                   │
│ ✅ Schema validation               │
│ ✅ Type checking                   │
│ ✅ Input constraints               │
└───────────────────────────────────┘
```

## Dependencies & Their Roles

```
┌──────────────────┐
│ PyPDF2 (3.0.1)   │──▶ Extract contract text from PDFs
└──────────────────┘    Validate document structure

┌──────────────────────┐
│ cryptography         │──▶ Generate RSA key pairs
│ (41.0.7)             │    Create digital signatures
└──────────────────────┘    Verify signature chains

┌──────────────────────┐
│ jsonpickle (3.0.2)   │──▶ ⚠️ VULNERABILITY SOURCE
└──────────────────────┘    Unsafe deserialization
                            Allows arbitrary objects
                            Can execute code
```

## Security Layers (Current vs. Recommended)

```
CURRENT (Vulnerable):
┌──────────────────────────────┐
│ User Input                   │
│    ↓                         │
│ [No Validation]              │ ⚠️ Missing
│    ↓                         │
│ Unsafe Deserialization       │ ⚠️ Arbitrary Objects
│    ↓                         │
│ Direct Object Creation       │ ⚠️ No Restrictions
└──────────────────────────────┘

RECOMMENDED (Secure):
┌──────────────────────────────┐
│ User Input                   │
│    ↓                         │
│ [Schema Validation]          │ ✅ Enforce Structure
│    ↓                         │
│ Safe Deserialization         │ ✅ Basic Types Only
│    ↓                         │
│ [Type Checking]              │ ✅ Validate Types
│    ↓                         │
│ [Business Logic Validation]  │ ✅ Check Rules
│    ↓                         │
│ Safe Object Creation         │ ✅ Controlled
└──────────────────────────────┘
```

## Project File Organization

```
contract-approval-system/
│
├── 📄 Documentation Layer
│   ├── README.md ..................... Project overview
│   ├── KNOWN_ISSUE.md ................ Vulnerability details
│   ├── QUICKSTART.md ................. Quick reference
│   └── PROJECT_SUMMARY.md ............ Completion summary
│
├── 🐍 Source Code Layer
│   └── src/
│       ├── pdf_processor.py .......... PDF parsing
│       ├── crypto_service.py ......... Signatures
│       ├── approval_workflow.py ...... Main logic
│       └── config_loader.py .......... ⚠️ VULNERABLE
│
├── 🧪 Test Layer
│   └── tests/
│       ├── test_approval_workflow.py . Functional tests ✅
│       └── test_security_issue.py .... Security tests ❌
│
├── 📦 Data Layer
│   └── data/
│       ├── safe_config.json .......... Valid config
│       ├── malicious_config.json ..... Attack payload
│       └── *.pdf ..................... Sample contracts
│
└── 🔧 Automation Layer
    ├── setup.bat ..................... Install & setup
    ├── run_tests.bat ................. Run all tests
    ├── run_functional_tests.bat ...... Run functional
    └── run_security_tests.bat ........ Run security
```

---

## Quick Reference Commands

```batch
# Setup (first time)
setup.bat

# Run all tests
run_tests.bat

# Run specific tests
run_functional_tests.bat   # Should PASS ✅
run_security_tests.bat     # Should FAIL ❌ (demonstrates issue)

# Manual test execution
pytest -v
pytest tests/test_security_issue.py::TestSecurityVulnerability -v
```
