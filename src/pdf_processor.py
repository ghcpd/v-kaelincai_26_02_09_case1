"""PDF processing module for extracting and validating contract content."""

import io
from typing import Dict, List
from PyPDF2 import PdfReader, PdfWriter


class PDFProcessor:
    """Handles PDF contract parsing and content extraction."""
    
    def __init__(self):
        self.forbidden_keywords = ["illegal", "fraudulent", "unauthorized"]
    
    def extract_text(self, pdf_path: str) -> str:
        """Extract text content from PDF file.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Extracted text content
        """
        try:
            reader = PdfReader(pdf_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text()
            return text
        except Exception as e:
            raise ValueError(f"Failed to parse PDF: {str(e)}")
    
    def validate_content(self, text: str) -> Dict[str, any]:
        """Validate contract content for compliance.
        
        Args:
            text: Contract text content
            
        Returns:
            Validation result with status and issues
        """
        issues = []
        
        # Check for forbidden keywords
        for keyword in self.forbidden_keywords:
            if keyword.lower() in text.lower():
                issues.append(f"Forbidden keyword detected: {keyword}")
        
        # Check minimum length
        if len(text) < 100:
            issues.append("Contract too short (minimum 100 characters)")
        
        # Extract amount if present
        amount = self._extract_amount(text)
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "amount": amount,
            "length": len(text)
        }
    
    def _extract_amount(self, text: str) -> float:
        """Extract contract amount from text."""
        import re
        # Simple pattern to find amounts like $1,000,000 or 1000000
        patterns = [
            r'\$\s*([\d,]+(?:\.\d{2})?)',
            r'Amount:\s*([\d,]+(?:\.\d{2})?)',
            r'Total:\s*([\d,]+(?:\.\d{2})?)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                amount_str = match.group(1).replace(',', '')
                return float(amount_str)
        
        return 0.0
