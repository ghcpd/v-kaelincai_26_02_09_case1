"""Security tests for configuration loader ensuring safe behavior.

These tests verify that configuration loading does not allow arbitrary
code execution, enforces schema validation, and handles malformed input
securely.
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
    """Tests that verify secure configuration loading behavior."""
    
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
        """Ensure that loading a malicious config raises an error and does not
        instantiate arbitrary objects.
        """
        loader = ConfigLoader()
        
        with pytest.raises(ValueError):
            loader.load_config(malicious_config_path)
        
        # Ensure no malicious side effects occurred
        assert not (tmp_path / "malicious_output.txt").exists()
    
    def test_type_confusion_attack(self, tmp_path):
        """Ensure that type confusion in configuration is rejected."""
        import jsonpickle
        
        # Create config with unexpected type for amount_thresholds
        malicious_config = {
            "approval_rules": {
                "amount_thresholds": MaliciousPayload()
            }
        }
        
        config_path = tmp_path / "type_confusion_config.json"
        config_path.write_text(jsonpickle.encode(malicious_config), encoding='utf-8')
        
        loader = ConfigLoader()
        with pytest.raises(ValueError):
            loader.load_config(str(config_path))
    
    def test_safe_method_prevents_vulnerability(self, tmp_path):
        """Safe loading method should also reject malicious configs."""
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
        
        with pytest.raises(ValueError):
            # The safe method uses the same validated loading
            loader.load_config_safe(str(config_path))
    
    def test_documentation_of_fix(self):
        """Documents the root cause of this vulnerability.
        
        ROOT CAUSE: The system previously used a deserialization library that
        could instantiate arbitrary Python objects from JSON, including objects
        with special methods that execute code during instantiation.
        
        SECURITY PRINCIPLES:
        1. Only deserialize trusted data
        2. Use libraries that limit object instantiation
        3. Validate configuration schema after loading
        4. Use a whitelist of allowed configuration keys
        5. Implement type checking for all configuration values
        6. Never deserialize untrusted data with libraries that support
           arbitrary objects
        
        REMEDIATION APPROACH:
        - Replaced insecure deserialization with standard JSON parsing
        - Added JSON Schema validation to enforce structure
        - Implemented type checking and error handling
        - Removed use of `jsonpickle` in config loading
        """
        # This test always passes - it's for documentation
        assert True, "See docstring for vulnerability analysis"


class TestInputValidation:
    """Additional tests for input validation."""
    
    def test_missing_required_fields_validated(self, tmp_path):
        """Ensure that missing required fields cause validation errors."""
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
        with pytest.raises(ValueError):
            loader.load_config_safe(str(config_path))
