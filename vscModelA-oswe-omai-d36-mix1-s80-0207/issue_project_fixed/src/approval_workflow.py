"""Approval workflow orchestration for contract processing."""

from typing import Dict, List, Optional
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime

from .pdf_processor import PDFProcessor
from .crypto_service import CryptoService
from .config_loader import ConfigLoader


class ApprovalStatus(Enum):
    """Contract approval status."""
    PENDING = "pending"
    IN_REVIEW = "in_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    SIGNED = "signed"


@dataclass
class ApprovalStep:
    """Single approval step in the workflow."""
    approver: str
    role: str
    timestamp: str
    decision: str  # "approved" or "rejected"
    comments: Optional[str] = None
    signature: Optional[Dict] = None


@dataclass
class Contract:
    """Contract document representation."""
    contract_id: str
    content: str
    amount: float
    status: ApprovalStatus = ApprovalStatus.PENDING
    approval_chain: List[ApprovalStep] = field(default_factory=list)
    final_signature_chain: Optional[str] = None


class ApprovalWorkflow:
    """Manages contract approval workflow with signature chain."""
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize approval workflow.
        
        Args:
            config_path: Path to workflow configuration file
        """
        self.pdf_processor = PDFProcessor()
        self.crypto_service = CryptoService()
        self.config_loader = ConfigLoader()
        
        # Load configuration if provided
        if config_path:
            # Previously this used an unsafe loader; now it uses validated loading
            self.config_loader.load_config(config_path)
    
    def submit_contract(self, pdf_path: str, contract_id: str) -> Contract:
        """Submit a new contract for approval.
        
        Args:
            pdf_path: Path to PDF contract file
            contract_id: Unique contract identifier
            
        Returns:
            Contract object
        """
        # Extract and validate content
        content = self.pdf_processor.extract_text(pdf_path)
        validation = self.pdf_processor.validate_content(content)
        
        if not validation["valid"]:
            raise ValueError(f"Contract validation failed: {validation['issues']}")
        
        # Create contract object
        contract = Contract(
            contract_id=contract_id,
            content=content,
            amount=validation["amount"],
            status=ApprovalStatus.IN_REVIEW
        )
        
        return contract
    
    def add_approval(
        self, 
        contract: Contract, 
        approver: str, 
        role: str, 
        decision: str,
        comments: Optional[str] = None
    ) -> Contract:
        """Add an approval/rejection to the contract.
        
        Args:
            contract: Contract to approve
            approver: Name of approver
            role: Approver's role
            decision: "approved" or "rejected"
            comments: Optional approval comments
            
        Returns:
            Updated contract
        """
        # Check if required approvers are met
        required_approvers = self.config_loader.get_required_approvers(contract.amount)
        current_roles = [step.role for step in contract.approval_chain]
        
        # Create digital signature for this approval
        approval_data = f"{contract.contract_id}|{approver}|{role}|{decision}"
        signature = self.crypto_service.sign_document(approval_data, approver)
        
        # Add approval step
        step = ApprovalStep(
            approver=approver,
            role=role,
            timestamp=datetime.utcnow().isoformat(),
            decision=decision,
            comments=comments,
            signature=signature
        )
        
        contract.approval_chain.append(step)
        
        # Update contract status
        if decision == "rejected":
            contract.status = ApprovalStatus.REJECTED
        elif self._check_approval_complete(contract, required_approvers):
            contract.status = ApprovalStatus.APPROVED
            # Create signature chain
            signatures = [step.signature for step in contract.approval_chain]
            contract.final_signature_chain = self.crypto_service.create_signature_chain(signatures)
        
        return contract
    
    def _check_approval_complete(self, contract: Contract, required_approvers: List[str]) -> bool:
        """Check if all required approvals are obtained."""
        approved_roles = [
            step.role for step in contract.approval_chain 
            if step.decision == "approved"
        ]
        
        for required_role in required_approvers:
            if required_role not in approved_roles:
                return False
        
        return True
    
    def verify_contract_signatures(self, contract: Contract) -> bool:
        """Verify all signatures in the contract approval chain.
        
        Args:
            contract: Contract to verify
            
        Returns:
            True if all signatures are valid
        """
        for step in contract.approval_chain:
            if step.signature:
                approval_data = f"{contract.contract_id}|{step.approver}|{step.role}|{step.decision}"
                if not self.crypto_service.verify_signature(approval_data, step.signature):
                    return False
        
        return True
    
    def get_contract_summary(self, contract: Contract) -> Dict:
        """Get a summary of contract status.
        
        Args:
            contract: Contract to summarize
            
        Returns:
            Summary dictionary
        """
        return {
            "contract_id": contract.contract_id,
            "status": contract.status.value,
            "amount": contract.amount,
            "approvals": len(contract.approval_chain),
            "approval_chain": [
                {
                    "approver": step.approver,
                    "role": step.role,
                    "decision": step.decision,
                    "timestamp": step.timestamp
                }
                for step in contract.approval_chain
            ],
            "signature_chain_valid": self.verify_contract_signatures(contract),
            "final_signature_chain": contract.final_signature_chain
        }