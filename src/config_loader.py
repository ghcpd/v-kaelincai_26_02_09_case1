"""Configuration loader with INSECURE deserialization (intentional vulnerability).

WARNING: This module contains a deliberate security vulnerability for demonstration purposes.
DO NOT use this pattern in production code.
"""

import json
import jsonpickle
from typing import Dict, Any


class ConfigLoader:
    """Loads approval workflow configuration from JSON files.
    
    SECURITY ISSUE: Uses unsafe deserialization that allows arbitrary code execution.
    """
    
    def __init__(self):
        self.config = {}
    
    def load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from JSON file.
        
        VULNERABILITY: Uses a deserialization library that can instantiate arbitrary Python objects,
        potentially allowing code execution if an attacker provides malicious configuration data.
        
        Args:
            config_path: Path to configuration JSON file
            
        Returns:
            Loaded configuration dictionary
        """
        with open(config_path, 'r', encoding='utf-8') as f:
            json_content = f.read()
        
        # INSECURE: Uses deserialization library with arbitrary object support
        self.config = jsonpickle.decode(json_content)
        
        return self.config
    
    def load_config_safe(self, config_path: str) -> Dict[str, Any]:
        """Alternative configuration loading method.
        
        This method demonstrates a different approach to loading configuration.
        """
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        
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
