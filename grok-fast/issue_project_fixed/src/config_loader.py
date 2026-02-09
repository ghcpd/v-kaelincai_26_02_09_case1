"""Secure configuration loader with safe deserialization and validation.

This module provides secure loading of approval workflow configuration from JSON files.
It eliminates the insecure deserialization vulnerability by using standard JSON parsing
with comprehensive validation.
"""

import json
from typing import Dict, Any, List, Union
import jsonschema


class ConfigValidationError(ValueError):
    """Raised when configuration validation fails."""
    pass


class ConfigLoader:
    """Loads approval workflow configuration from JSON files securely.
    
    SECURITY: Uses safe JSON parsing with schema validation to prevent
    deserialization attacks and ensure data integrity.
    """
    
    # JSON Schema for configuration validation
    CONFIG_SCHEMA = {
        "type": "object",
        "properties": {
            "approval_rules": {
                "type": "object",
                "properties": {
                    "amount_thresholds": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "amount": {"type": "number", "minimum": 0},
                                "approvers": {
                                    "type": "array",
                                    "items": {"type": "string"},
                                    "minItems": 1
                                },
                                "description": {"type": "string"}
                            },
                            "required": ["amount", "approvers"]
                        }
                    },
                    "forbidden_clauses": {
                        "type": "array",
                        "items": {"type": "string"}
                    }
                },
                "required": ["amount_thresholds"]
            },
            "signature_requirements": {
                "type": "object",
                "properties": {
                    "algorithm": {"type": "string"},
                    "require_timestamp": {"type": "boolean"},
                    "require_chain_validation": {"type": "boolean"}
                }
            }
        },
        "required": ["approval_rules"]
    }
    
    def __init__(self):
        self.config = {}
    
    def load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from JSON file with security validation.
        
        SECURITY: Uses standard JSON parsing (no object instantiation) with
        comprehensive schema validation to prevent deserialization attacks.
        
        Args:
            config_path: Path to configuration JSON file
            
        Returns:
            Validated configuration dictionary
            
        Raises:
            ConfigValidationError: If configuration is invalid or malicious
            FileNotFoundError: If config file doesn't exist
            json.JSONDecodeError: If JSON is malformed
        """
        try:
            # Load JSON using standard library (safe - no object instantiation)
            with open(config_path, 'r', encoding='utf-8') as f:
                raw_config = json.load(f)
            
            # Validate against schema
            self._validate_config(raw_config)
            
            # Additional type checking and sanitization
            self.config = self._sanitize_config(raw_config)
            
            return self.config
            
        except jsonschema.ValidationError as e:
            raise ConfigValidationError(f"Configuration validation failed: {e.message}") from e
        except json.JSONDecodeError as e:
            raise ConfigValidationError(f"Invalid JSON format: {e}") from e
    
    def load_config_safe(self, config_path: str) -> Dict[str, Any]:
        """Alias for load_config for backward compatibility.
        
        This method now provides the same secure loading as load_config.
        """
        return self.load_config(config_path)
    
    def _validate_config(self, config: Dict[str, Any]) -> None:
        """Validate configuration against JSON schema.
        
        Args:
            config: Configuration dictionary to validate
            
        Raises:
            jsonschema.ValidationError: If validation fails
        """
        jsonschema.validate(instance=config, schema=self.CONFIG_SCHEMA)
    
    def _sanitize_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitize and type-check configuration data.
        
        Performs additional validation beyond schema to ensure type safety
        and prevent any potential type confusion attacks.
        
        Args:
            config: Raw configuration dictionary
            
        Returns:
            Sanitized configuration dictionary
        """
        sanitized = {}
        
        # Deep copy and validate approval_rules
        if "approval_rules" in config:
            sanitized["approval_rules"] = self._sanitize_approval_rules(config["approval_rules"])
        
        # Validate signature_requirements if present
        if "signature_requirements" in config:
            sanitized["signature_requirements"] = self._sanitize_signature_requirements(config["signature_requirements"])
        
        return sanitized
    
    def _sanitize_approval_rules(self, rules: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitize approval rules section."""
        sanitized = {}
        
        # Validate amount_thresholds
        if "amount_thresholds" in rules:
            thresholds = rules["amount_thresholds"]
            if not isinstance(thresholds, list):
                raise ConfigValidationError("amount_thresholds must be a list")
            
            sanitized_thresholds = []
            for threshold in thresholds:
                if not isinstance(threshold, dict):
                    raise ConfigValidationError("Each threshold must be an object")
                
                sanitized_threshold = {
                    "amount": float(threshold["amount"]),  # Ensure numeric
                    "approvers": list(threshold["approvers"])  # Ensure list of strings
                }
                
                if "description" in threshold:
                    sanitized_threshold["description"] = str(threshold["description"])
                
                sanitized_thresholds.append(sanitized_threshold)
            
            sanitized["amount_thresholds"] = sanitized_thresholds
        
        # Validate forbidden_clauses if present
        if "forbidden_clauses" in rules:
            clauses = rules["forbidden_clauses"]
            if not isinstance(clauses, list):
                raise ConfigValidationError("forbidden_clauses must be a list")
            sanitized["forbidden_clauses"] = [str(clause) for clause in clauses]
        
        return sanitized
    
    def _sanitize_signature_requirements(self, reqs: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitize signature requirements section."""
        sanitized = {}
        
        if "algorithm" in reqs:
            sanitized["algorithm"] = str(reqs["algorithm"])
        
        if "require_timestamp" in reqs:
            sanitized["require_timestamp"] = bool(reqs["require_timestamp"])
        
        if "require_chain_validation" in reqs:
            sanitized["require_chain_validation"] = bool(reqs["require_chain_validation"])
        
        return sanitized
    
    def get_approval_rules(self) -> Dict[str, Any]:
        """Get approval rules from loaded configuration."""
        return self.config.get("approval_rules", {})
    
    def get_required_approvers(self, amount: float) -> list:
        """Get required approvers based on contract amount.
        
        Args:
            amount: Contract amount
            
        Returns:
            List of required approver roles
        """
        rules = self.get_approval_rules()
        thresholds = rules.get("amount_thresholds", [])
        
        required = ["manager"]  # Default minimum
        
        for threshold in thresholds:
            if amount >= threshold.get("amount", 0):
                required = threshold.get("approvers", required)
        
        return required