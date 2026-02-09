"""Secure configuration loader with schema validation.

This module replaces the insecure implementation in the original project that
used jsonpickle for deserialization. It now safely loads JSON and validates
against a strict schema to prevent arbitrary object instantiation.
"""

import json
from typing import Dict, Any


class ConfigLoader:
    """Loads approval workflow configuration from JSON files safely."""
    
    def __init__(self):
        self.config: Dict[str, Any] = {}
    
    def load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from JSON file with sanitization.
        
        This method is a permissive loader intended for backwards compatibility
        and for use in contexts where strict validation is not required. It
        sanitizes the loaded data by removing any unexpected keys or values.
        
        Args:
            config_path: Path to configuration JSON file
        
        Returns:
            Sanitized configuration dictionary
        """
        with open(config_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.config = self._sanitize_config(data)
        return self.config
    
    def load_config_safe(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from JSON file with strict validation.
        
        This method enforces a schema and will raise a ValueError if the
        configuration is malformed, contains unexpected fields, or uses
        incorrect types. It is the recommended method for production use.
        """
        with open(config_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.config = self._validate_config(data)
        return self.config
    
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
    
    def _validate_config(self, data: Any) -> Dict[str, Any]:
        """Validate configuration data against expected schema.
        
        Raises:
            ValueError: If validation fails.
        """
        if not isinstance(data, dict):
            raise ValueError("Configuration must be a JSON object")
        
        # approval_rules should exist; if missing, default to empty rules
        if "approval_rules" not in data:
            # Return a default empty approval_rules structure
            return {"approval_rules": {"amount_thresholds": []}}
        
        AR = data["approval_rules"]
        if not isinstance(AR, dict):
            raise ValueError("'approval_rules' must be an object")
        
        # Only allowed key inside approval_rules is amount_thresholds
        allowed_ar_keys = {"amount_thresholds"}
        for key in AR.keys():
            if key not in allowed_ar_keys:
                raise ValueError(f"Unexpected key in approval_rules: {key}")
        
        # Validate amount_thresholds (optional)
        at = AR.get("amount_thresholds", [])
        if not isinstance(at, list):
            raise ValueError("'amount_thresholds' must be a list")
        
        sanitized_thresholds = []
        for idx, entry in enumerate(at):
            if not isinstance(entry, dict):
                raise ValueError(f"Threshold entry at index {idx} must be an object")
            # Check required fields
            if "amount" not in entry or "approvers" not in entry:
                raise ValueError(f"Threshold entry at index {idx} missing required fields")
            amount = entry["amount"]
            approvers = entry["approvers"]
            if not isinstance(amount, (int, float)):
                raise ValueError(f"'amount' must be a number at index {idx}")
            if not isinstance(approvers, list) or not all(isinstance(a, str) for a in approvers):
                raise ValueError(f"'approvers' must be a list of strings at index {idx}")
            sanitized_thresholds.append({"amount": amount, "approvers": approvers})
        
        return {"approval_rules": {"amount_thresholds": sanitized_thresholds}}
    
    def _sanitize_config(self, data: Any) -> Dict[str, Any]:
        """Sanitize configuration by removing unexpected or invalid entries."""
        try:
            validated = self._validate_config(data)
            return validated
        except ValueError:
            # If validation fails, attempt to sanitize by removing extra fields
            if not isinstance(data, dict):
                return {}
            AR = data.get("approval_rules", {})
            sanitized = {"approval_rules": {"amount_thresholds": []}}
            if isinstance(AR, dict):
                at = AR.get("amount_thresholds", [])
                if isinstance(at, list):
                    for entry in at:
                        if (
                            isinstance(entry, dict) and
                            isinstance(entry.get("amount"), (int, float)) and
                            isinstance(entry.get("approvers"), list)
                        ):
                            sanitized["approval_rules"]["amount_thresholds"].append(
                                {"amount": entry["amount"], "approvers": entry["approvers"]}
                            )
            return sanitized
