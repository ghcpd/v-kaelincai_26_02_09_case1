"""Test suite for approval workflow functionality."""

import pytest
import os
from pathlib import Path
from src.approval_workflow import ApprovalWorkflow, ApprovalStatus, Contract


class TestApprovalWorkflow:
    """Test cases for contract approval workflow."""
    
    @pytest.fixture
    def workflow(self, tmp_path):
        """Create workflow instance with test configuration."""
        # Create a safe config file
        config_content = """{
    "approval_rules": {
        "amount_thresholds": [
            {
                "amount": 0,
                "approvers": ["manager"]
            },
            {
                "amount": 100000,
                "approvers": ["manager", "finance"]
            },
            {
                "amount": 1000000,
                "approvers": ["manager", "finance", "legal", "ceo"]
            }
        ]
    }
}"""
        config_path = tmp_path / "test_config.json"
        config_path.write_text(config_content, encoding='utf-8')
        
        return ApprovalWorkflow(str(config_path))
    
    @pytest.fixture
    def sample_pdf(self, tmp_path):
        """Create a sample PDF for testing."""
        from PyPDF2 import PdfWriter
        
        pdf_writer = PdfWriter()
        from PyPDF2.generic import TextStringObject
        
        # Create a simple PDF with text
        pdf_path = tmp_path / "test_contract.pdf"
        
        # For simplicity, we'll create a minimal valid PDF structure
        # In real scenario this would be more elaborate
        import io
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        buffer = io.BytesIO()
        c = canvas.Canvas(buffer, pagesize=letter)
        c.drawString(100, 750, "CONTRACT AGREEMENT")
        c.drawString(100, 700, "This is a test contract for approval.")
        c.drawString(100, 650, "Amount: $150,000.00")
        c.drawString(100, 600, "Terms and conditions apply.")
        c.drawString(100, 550, "The parties agree to the following terms...")
        c.showPage()
        c.save()
        
        buffer.seek(0)
        pdf_path.write_bytes(buffer.read())
        
        return str(pdf_path)
    
    def test_submit_contract_success(self, workflow, sample_pdf):
        """Test successful contract submission."""
        contract = workflow.submit_contract(sample_pdf, "CONTRACT-001")
        
        assert contract.contract_id == "CONTRACT-001"
        assert contract.status == ApprovalStatus.IN_REVIEW
        assert contract.amount == 150000.0
        assert len(contract.approval_chain) == 0
    
    def test_multi_level_approval(self, workflow, sample_pdf):
        """Test multi-level approval process."""
        contract = workflow.submit_contract(sample_pdf, "CONTRACT-002")
        
        # Amount is 150,000, requires manager and finance approval
        assert contract.amount == 150000.0
        
        # First approval - Manager
        contract = workflow.add_approval(
            contract, 
            "John Smith", 
            "manager", 
            "approved",
            "Budget allocated"
        )
        assert contract.status == ApprovalStatus.IN_REVIEW
        
        # Second approval - Finance
        contract = workflow.add_approval(
            contract,
            "Jane Doe",
            "finance",
            "approved",
            "Financial review complete"
        )
        
        # Should be approved now
        assert contract.status == ApprovalStatus.APPROVED
        assert contract.final_signature_chain is not None
        assert len(contract.approval_chain) == 2
    
    def test_rejection_stops_workflow(self, workflow, sample_pdf):
        """Test that rejection stops the approval workflow."""
        contract = workflow.submit_contract(sample_pdf, "CONTRACT-003")
        
        # Manager rejects
        contract = workflow.add_approval(
            contract,
            "John Smith",
            "manager",
            "rejected",
            "Budget not available"
        )
        
        assert contract.status == ApprovalStatus.REJECTED
    
    def test_signature_verification(self, workflow, sample_pdf):
        """Test signature chain verification."""
        contract = workflow.submit_contract(sample_pdf, "CONTRACT-004")
        
        # Add approvals
        contract = workflow.add_approval(contract, "John Smith", "manager", "approved")
        contract = workflow.add_approval(contract, "Jane Doe", "finance", "approved")
        
        # Verify signatures
        assert workflow.verify_contract_signatures(contract) is True
    
    def test_contract_summary(self, workflow, sample_pdf):
        """Test contract summary generation."""
        contract = workflow.submit_contract(sample_pdf, "CONTRACT-005")
        contract = workflow.add_approval(contract, "John Smith", "manager", "approved")
        
        summary = workflow.get_contract_summary(contract)
        
        assert summary["contract_id"] == "CONTRACT-005"
        assert summary["status"] == "in_review"
        assert summary["amount"] == 150000.0
        assert summary["approvals"] == 1
        assert summary["signature_chain_valid" ] is True
