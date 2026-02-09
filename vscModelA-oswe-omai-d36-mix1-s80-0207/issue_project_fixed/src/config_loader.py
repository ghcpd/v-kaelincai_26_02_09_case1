"""Secure configuration loader with validation.

This module replaces the previous insecure implementation that relied on
`jsonpickle` for deserialization. The new loader uses standard JSON parsing
and JSON Schema validation to ensure only expected data structures are
accepted, preventing arbitrary code execution via malicious payloads.
"""

import json
from typing import Dict, Any

from jsonschema import validate, ValidationError


# Define the expected configuration schema for validation
CONFIG_SCHEMA: Dict[str, Any] = {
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
                            "amount": {"type": "number"},
                            "approvers": {"type": "array", "items": {"type": "string"}}
                        },
                        "required": ["amount", "approvers"],
                        "additionalProperties": True  # Allow extra metadata like descriptions
                    }
                },
                "forbidden_clauses": {
                    "type": "array",
                    "items": {"type": "string"}
                }
            },
            "required": ["amount_thresholds"],
            "additionalProperties": False  # Do not allow unknown keys here
        },
        "signature_requirements": {
            "type": "object",
            "properties": {
                "algorithm": {"type": "string"},
                "require_timestamp": {"type": "boolean"},
                "require_chain_validation": {"type": "boolean"}
            },
            "additionalProperties": False
        }
    },
    "required": ["approval_rules"],
    "additionalProperties": False  # No other top-level entries
}


class ConfigLoader:
    """Loads and validates approval workflow configuration from JSON files."""

    def __init__(self):
        self.config: Dict[str, Any] = {}

    def load_config(self, config_path: str) -> Dict[str, Any]:
        """Load and validate configuration from JSON file.

        Args:
            config_path: Path to configuration JSON file

        Returns:
            Loaded configuration dictionary

        Raises:
            ValueError: If the configuration is invalid or fails validation.
        """
        with open(config_path, "r", encoding="utf-8") as f:
            try:
                self.config = json.load(f)
            except json.JSONDecodeError as e:
                raise ValueError(f"Invalid JSON format: {e}")

        self._validate_config(self.config)
        return self.config

    def load_config_safe(self, config_path: str) -> Dict[str, Any]:
        """Alias of :meth:`load_config` for backwards compatibility.

        The original implementation differentiated between a "safe" and
        "unsafe" loader. After the security fix, both methods behave the
        same way but this alias is left for compatibility with existing
        code/tests.
        """
        return self.load_config(config_path)

    def _validate_config(self, config: Dict[str, Any]) -> None:
        """Validate the loaded configuration against the schema.

        Raises:
            ValueError: If validation fails.
        """
        try:
            validate(instance=config, schema=CONFIG_SCHEMA)
        except ValidationError as e:
            raise ValueError(f"Configuration validation error: {e.message}")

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
