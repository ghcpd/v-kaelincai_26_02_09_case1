"""Test suite demonstrating the INSECURE deserialization vulnerability.

These tests demonstrate the security issue and should FAIL when the vulnerability exists.
"""

import pytest
import os
import json
from pathlib import Path
from src.config_loader import ConfigLoader


class MaliciousPayload:
    """A malicious class that executes code when instantiated."""
    
    def __init__(self):
        # Simulates malicious behavior - creates a file to prove code execution
        self.executed = True
        
    def __reduce__(self):
        """This method is called during pickle serialization."""
        # In a real attack, this could execute shell commands
        import os
        return (os.system, ('echo "MALICIOUS CODE EXECUTED" > malicious_output.txt',))


class TestSecurityVulnerability:
    """Tests that expose the insecure deserialization vulnerability."""
    
    @pytest.fixture
    def safe_config_path(self, tmp_path):
        """Create a safe configuration file."""
        config = {
            "approval_rules": {
                "amount_thresholds": [
                    {"amount": 0, "approvers": ["manager"]},
                    {"amount": 100000, "approvers": ["manager", "finance"]}
                ]
            }
        }
        
        config_path = tmp_path / "safe_config.json"
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f)
        
        return str(config_path)
    
    @pytest.fixture
    def malicious_config_path(self, tmp_path):
        """Create a malicious configuration with embedded Python object.
        
        This simulates an attacker-controlled configuration file.
        """
        import jsonpickle
        
        # Create malicious payload
        payload = {
            "approval_rules": {
                "amount_thresholds": [],
                # Embedded malicious object
                "malicious": MaliciousPayload()
            }
        }
        
        # Serialize with jsonpickle (includes type information)
        malicious_json = jsonpickle.encode(payload)
        
        config_path = tmp_path / "malicious_config.json"
        config_path.write_text(malicious_json, encoding='utf-8')
        
        return str(config_path)
    
    def test_safe_config_loading(self, safe_config_path):
        """Test that safe configuration loads correctly."""
        loader = ConfigLoader()
        config = loader.load_config_safe(safe_config_path)
        
        assert "approval_rules" in config
        assert isinstance(config["approval_rules"]["amount_thresholds"], list)
    
    def test_unsafe_deserialization_vulnerability(self, malicious_config_path, tmp_path):
        """TEST THAT SHOULD FAIL: Demonstrates arbitrary code execution via deserialization.
        
        This test loads a malicious config file using the vulnerable load_config() method.
        When jsonpickle.decode() processes the malicious JSON, it will instantiate
        arbitrary Python objects, potentially executing malicious code.
        
        Expected behavior: This test should FAIL because malicious code can be executed.
        The vulnerability allows an attacker to:
        1. Craft a JSON file with embedded Python object metadata
        2. When loaded, arbitrary Python code executes
        3. This could lead to Remote Code Execution (RCE)
        """
        loader = ConfigLoader()
        
        # Change to temp directory to contain any file creation
        original_dir = os.getcwd()
        os.chdir(tmp_path)
        
        try:
            # VULNERABLE: This uses jsonpickle.decode() which deserializes arbitrary objects
            config = loader.load_config(malicious_config_path)
            
            # If we get here, the malicious payload was deserialized
            # Check if malicious object was instantiated
            if "approval_rules" in config and "malicious" in config["approval_rules"]:
                malicious_obj = config["approval_rules"]["malicious"]
                
                # ASSERTION SHOULD FAIL: We should NOT allow arbitrary object instantiation
                pytest.fail(
                    "SECURITY VULNERABILITY: Arbitrary Python object was deserialized! "
                    f"Malicious object type: {type(malicious_obj).__name__}. "
                    "This could lead to Remote Code Execution (RCE)."
                )
        
        finally:
            os.chdir(original_dir)
    
    def test_type_confusion_attack(self, tmp_path):
        """TEST THAT SHOULD FAIL: Demonstrates type confusion via deserialization.
        
        An attacker can inject unexpected object types that may bypass validation.
        """
        import jsonpickle
        
        # Create config with unexpected type for amount_thresholds
        malicious_config = {
            "approval_rules": {
                # Instead of a list, inject a malicious object
                "amount_thresholds": MaliciousPayload()
            }
        }
        
        config_path = tmp_path / "type_confusion_config.json"
        config_path.write_text(jsonpickle.encode(malicious_config), encoding='utf-8')
        
        loader = ConfigLoader()
        config = loader.load_config(str(config_path))
        
        # Check if type is what we expect
        thresholds = config["approval_rules"]["amount_thresholds"]
        
        # ASSERTION SHOULD FAIL: Type should be list, not arbitrary object
        if not isinstance(thresholds, list):
            pytest.fail(
                f"SECURITY VULNERABILITY: Expected list but got {type(thresholds).__name__}. "
                "Type confusion could bypass security checks."
            )
    
    def test_safe_method_prevents_vulnerability(self, tmp_path):
        """TEST THAT SHOULD PASS: Safe loading method prevents deserialization attacks."""
        import jsonpickle
        
        # Create malicious config
        malicious_config = {
            "approval_rules": {
                "malicious": MaliciousPayload()
            }
        }
        
        config_path = tmp_path / "test_safe_config.json"
        config_path.write_text(jsonpickle.encode(malicious_config), encoding='utf-8')
        
        loader = ConfigLoader()
        
        # Using safe method should fail to load or strip malicious content
        with pytest.raises((json.JSONDecodeError, ValueError, TypeError)):
            # The safe method uses a different deserialization approach
            loader.load_config_safe(str(config_path))
    
    def test_documentation_of_fix(self):
        """Documents the root cause of this vulnerability.
        
        ROOT CAUSE: The system uses a deserialization library that can instantiate
        arbitrary Python objects from JSON, including objects with special methods
        that execute code during instantiation.
        
        SECURITY PRINCIPLES:
        1. Only deserialize trusted data
        2. Use libraries that limit object instantiation
        3. Validate configuration schema after loading
        4. Use a whitelist of allowed configuration keys
        5. Implement type checking for all configuration values
        6. Never deserialize untrusted data with libraries that support arbitrary objects
        
        REMEDIATION APPROACH:
        - Replace the current deserialization mechanism with safer alternatives
        - Add schema validation to enforce structure
        - Implement type checking after data loading
        - Add comprehensive input validation
        """
        # This test always passes - it's for documentation
        assert True, "See docstring for vulnerability analysis"


class TestInputValidation:
    """Additional tests for input validation failures."""
    
    def test_missing_required_fields_not_validated(self, tmp_path):
        """TEST THAT SHOULD FAIL: Missing required fields aren't validated.
        
        The system should validate that required configuration fields exist.
        """
        import json
        
        # Config missing required fields
        incomplete_config = {
            "some_field": "value"
            # Missing "approval_rules"
        }
        
        config_path = tmp_path / "incomplete_config.json"
        with open(config_path, 'w') as f:
            json.dump(incomplete_config, f)
        
        loader = ConfigLoader()
        config = loader.load_config_safe(str(config_path))
        
        # Try to get approval rules
        rules = loader.get_approval_rules()
        
        # SHOULD FAIL: System doesn't validate required fields
        if rules == {}:
            pytest.fail(
                "VALIDATION FAILURE: System accepts configuration without required fields. "
                "Should validate that 'approval_rules' exists."
            )
