"""Configuration loader with SECURE deserialization and validation.

This module demonstrates the secure approach to loading configuration files.
It uses safe JSON deserialization with schema validation to prevent code execution attacks.
"""

import json
from typing import Dict, List, Any, Optional


class ConfigLoader:
    """Loads approval workflow configuration from JSON files with security validation."""
    
    # Define the schema for valid configuration
    VALID_CONFIG_SCHEMA = {
        "required_top_level": ["approval_rules"],
        "approval_rules": {
            "required": ["amount_thresholds"],
            "optional": ["forbidden_clauses", "signature_requirements"]
        }
    }
    
    def __init__(self):
        """Initialize the config loader."""
        self.config: Dict[str, Any] = {}
    
    def load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from JSON file with security validation.
        
        This method safely loads JSON configuration and validates its structure
        and types to prevent deserialization attacks.
        
        SECURITY: 
        - Uses only json.load() which handles primitive types (dict, list, str, int, float, bool, null)
        - Validates configuration structure against expected schema
        - Type-checks all configuration values
        - Prevents arbitrary object instantiation
        
        Args:
            config_path: Path to configuration JSON file
            
        Returns:
            Loaded and validated configuration dictionary
            
        Raises:
            FileNotFoundError: If configuration file not found
            ValueError: If configuration is invalid or malformed
            TypeError: If configuration contains invalid data types
        """
        try:
            # SECURE: Use standard json.load() which only deserializes basic types
            with open(config_path, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
        except FileNotFoundError as e:
            raise FileNotFoundError(f"Configuration file not found: {config_path}") from e
        except json.JSONDecodeError as e:
            raise ValueError(f"Configuration file is not valid JSON: {str(e)}") from e
        
        # SECURITY: Validate the loaded configuration
        self._validate_config_schema()
        self._validate_config_types()
        
        return self.config
    
    def load_config_safe(self, config_path: str) -> Dict[str, Any]:
        """Alternative configuration loading method (kept for backward compatibility).
        
        This is the same as load_config() - both use safe deserialization.
        """
        return self.load_config(config_path)
    
    def _validate_config_schema(self) -> None:
        """Validate configuration structure against expected schema.
        
        Ensures all required fields exist at the top level.
        Raises:
            ValueError: If required fields are missing
        """
        if not isinstance(self.config, dict):
            raise ValueError(
                f"Configuration must be a JSON object (dictionary). "
                f"Got {type(self.config).__name__} instead."
            )
        
        # Check for jsonpickle serialization metadata (indicates encoded objects)
        self._check_no_serialization_metadata(self.config)
        
        # Check required top-level keys
        required_keys = self.VALID_CONFIG_SCHEMA["required_top_level"]
        for key in required_keys:
            if key not in self.config:
                raise ValueError(
                    f"Configuration missing required field: '{key}'. "
                    f"Valid top-level fields: {required_keys}"
                )
        
        # Validate approval_rules structure
        approval_rules = self.config.get("approval_rules")
        if not isinstance(approval_rules, dict):
            raise ValueError(
                f"Field 'approval_rules' must be a JSON object. "
                f"Got {type(approval_rules).__name__} instead."
            )
        
        if "amount_thresholds" not in approval_rules:
            raise ValueError(
                "Field 'approval_rules' must contain 'amount_thresholds' array"
            )
    
    def _validate_config_types(self) -> None:
        """Validate that configuration values have correct types.
        
        Ensures all values are primitive JSON types (no arbitrary objects).
        Raises:
            TypeError: If configuration contains invalid data types
        """
        # Check for jsonpickle metadata (py/xxx keys) which indicate serialized objects
        self._check_no_serialization_metadata(self.config)
        
        approval_rules = self.config.get("approval_rules", {})
        
        # Validate only expected keys are in approval_rules
        allowed_approval_rules_keys = {"amount_thresholds", "forbidden_clauses", "signature_requirements"}
        actual_keys = set(approval_rules.keys())
        unexpected_keys = actual_keys - allowed_approval_rules_keys
        if unexpected_keys:
            raise ValueError(
                f"approval_rules contains unexpected keys: {unexpected_keys}. "
                f"Allowed keys: {allowed_approval_rules_keys}"
            )
        
        # Validate amount_thresholds is a list
        amount_thresholds = approval_rules.get("amount_thresholds")
        if not isinstance(amount_thresholds, list):
            raise TypeError(
                f"Field 'amount_thresholds' must be an array. "
                f"Got {type(amount_thresholds).__name__} instead."
            )
        
        # Validate each threshold entry
        for i, threshold in enumerate(amount_thresholds):
            if not isinstance(threshold, dict):
                raise TypeError(
                    f"Threshold {i} must be a JSON object. "
                    f"Got {type(threshold).__name__} instead."
                )
            
            # Validate required fields in each threshold
            if "amount" not in threshold or "approvers" not in threshold:
                raise ValueError(
                    f"Threshold {i} missing required fields. "
                    f"Each threshold must have 'amount' and 'approvers'."
                )
            
            # Validate amount is numeric
            amount = threshold.get("amount")
            if not isinstance(amount, (int, float)):
                raise TypeError(
                    f"Threshold {i} 'amount' must be a number. "
                    f"Got {type(amount).__name__} instead."
                )
            
            # Validate approvers is a list of strings
            approvers = threshold.get("approvers")
            if not isinstance(approvers, list):
                raise TypeError(
                    f"Threshold {i} 'approvers' must be an array. "
                    f"Got {type(approvers).__name__} instead."
                )
            
            for j, approver in enumerate(approvers):
                if not isinstance(approver, str):
                    raise TypeError(
                        f"Threshold {i} approver {j} must be a string. "
                        f"Got {type(approver).__name__} instead. "
                        f"Value: {approver}"
                    )
        
        # Optional: Validate forbidden_clauses if present
        forbidden_clauses = approval_rules.get("forbidden_clauses")
        if forbidden_clauses is not None:
            if not isinstance(forbidden_clauses, list):
                raise TypeError(
                    f"Field 'forbidden_clauses' must be an array. "
                    f"Got {type(forbidden_clauses).__name__} instead."
                )
            
            for i, clause in enumerate(forbidden_clauses):
                if not isinstance(clause, str):
                    raise TypeError(
                        f"Forbidden clause {i} must be a string. "
                        f"Got {type(clause).__name__} instead."
                    )
        
        # Optional: Validate signature_requirements if present
        sig_reqs = approval_rules.get("signature_requirements")
        if sig_reqs is not None:
            if not isinstance(sig_reqs, dict):
                raise TypeError(
                    f"Field 'signature_requirements' must be a JSON object. "
                    f"Got {type(sig_reqs).__name__} instead."
                )
            
            # All values in signature_requirements should be strings or booleans
            for key, value in sig_reqs.items():
                if not isinstance(value, (str, bool)):
                    raise TypeError(
                        f"Signature requirement '{key}' must be a string or boolean. "
                        f"Got {type(value).__name__} instead."
                    )
    
    def _check_no_serialization_metadata(self, obj: Any, path: str = "") -> None:
        """Check that configuration doesn't contain serialization library metadata.
        
        This prevents jsonpickle-encoded objects from being loaded.
        Recursively checks nested structures.
        
        Raises:
            ValueError: If jsonpickle or similar metadata is found
        """
        if isinstance(obj, dict):
            for key, value in obj.items():
                # Check for jsonpickle metadata keys
                if key.startswith("py/"):
                    raise ValueError(
                        f"Configuration contains serialization metadata at '{path}.{key}'. "
                        f"This indicates the config was encoded with a serialization library. "
                        f"Only plain JSON is allowed. Found key: '{key}'"
                    )
                # Recursively check nested structures
                if isinstance(value, (dict, list)):
                    self._check_no_serialization_metadata(value, f"{path}.{key}")
        elif isinstance(obj, list):
            for i, item in enumerate(obj):
                if isinstance(item, (dict, list)):
                    self._check_no_serialization_metadata(item, f"{path}[{i}]")
    
    def get_approval_rules(self) -> Dict[str, Any]:
        """Get approval rules from loaded configuration.
        
        Returns:
            The approval_rules section of the configuration
        """
        return self.config.get("approval_rules", {})
    
    def get_required_approvers(self, amount: float) -> List[str]:
        """Get required approvers based on contract amount.
        
        Args:
            amount: Contract amount in dollars
            
        Returns:
            List of required approver roles
        """
        rules = self.get_approval_rules()
        thresholds = rules.get("amount_thresholds", [])
        
        required = ["manager"]  # Default minimum
        
        # Find the highest threshold that applies
        for threshold in thresholds:
            if amount >= threshold.get("amount", 0):
                required = threshold.get("approvers", required)
        
        return required
