"""Sample script to generate a test PDF contract."""

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os


def create_sample_contract(output_path: str, amount: float = 150000.0):
    """Create a sample PDF contract for testing.
    
    Args:
        output_path: Path where PDF will be saved
        amount: Contract amount in dollars
    """
    c = canvas.Canvas(output_path, pagesize=letter)
    width, height = letter
    
    # Title
    c.setFont("Helvetica-Bold", 18)
    c.drawString(100, height - 100, "SERVICE CONTRACT AGREEMENT")
    
    # Contract details
    c.setFont("Helvetica", 12)
    y_position = height - 150
    
    contract_text = [
        "CONTRACT NUMBER: CTR-2026-001",
        "DATE: February 9, 2026",
        "",
        f"CONTRACT AMOUNT: ${amount:,.2f}",
        "",
        "PARTIES:",
        "  Client: ACME Corporation",
        "  Service Provider: Tech Solutions Inc.",
        "",
        "TERMS AND CONDITIONS:",
        "",
        "1. Scope of Work",
        "   The Service Provider agrees to deliver software development",
        "   services as detailed in Appendix A.",
        "",
        "2. Payment Terms",
        f"   Total contract value of ${amount:,.2f} payable in quarterly",
        "   installments upon completion of milestones.",
        "",
        "3. Duration",
        "   This agreement is effective for 12 months from the date of",
        "   execution, with option to renew.",
        "",
        "4. Confidentiality",
        "   Both parties agree to maintain confidentiality of proprietary",
        "   information shared during the execution of this contract.",
        "",
        "5. Termination",
        "   Either party may terminate with 30 days written notice.",
        "",
        "SIGNATURES:",
        "This contract requires approval from authorized representatives",
        "of both parties as per their internal approval processes.",
    ]
    
    for line in contract_text:
        c.drawString(100, y_position, line)
        y_position -= 20
        
        # Start new page if needed
        if y_position < 100:
            c.showPage()
            c.setFont("Helvetica", 12)
            y_position = height - 100
    
    c.save()
    print(f"Sample contract created: {output_path}")


if __name__ == "__main__":
    # Create data directory if it doesn't exist
    os.makedirs("data", exist_ok=True)
    
    # Generate sample contracts
    create_sample_contract("data/sample_contract_small.pdf", 50000.0)
    create_sample_contract("data/sample_contract_medium.pdf", 250000.0)
    create_sample_contract("data/sample_contract_large.pdf", 1500000.0)
