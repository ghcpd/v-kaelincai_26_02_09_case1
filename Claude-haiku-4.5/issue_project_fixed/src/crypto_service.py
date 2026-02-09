"""Cryptographic service for digital signatures and encryption."""

import hashlib
import json
from datetime import datetime
from typing import Dict, Optional
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.backends import default_backend


class CryptoService:
    """Handles digital signatures and encryption for contracts."""
    
    def __init__(self):
        self.private_key = None
        self.public_key = None
        self._generate_key_pair()
    
    def _generate_key_pair(self):
        """Generate RSA key pair for signing."""
        self.private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        self.public_key = self.private_key.public_key()
    
    def sign_document(self, content: str, signer: str) -> Dict[str, str]:
        """Create digital signature for document content.
        
        Args:
            content: Document content to sign
            signer: Name of the person signing
            
        Returns:
            Signature metadata including hash and timestamp
        """
        # Create content hash
        content_hash = hashlib.sha256(content.encode()).hexdigest()
        
        # Sign the hash
        signature = self.private_key.sign(
            content_hash.encode(),
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        
        return {
            "signer": signer,
            "content_hash": content_hash,
            "signature": signature.hex(),
            "timestamp": datetime.utcnow().isoformat(),
            "algorithm": "RSA-2048-PSS-SHA256"
        }
    
    def verify_signature(self, content: str, signature_data: Dict[str, str]) -> bool:
        """Verify document signature.
        
        Args:
            content: Original document content
            signature_data: Signature metadata
            
        Returns:
            True if signature is valid
        """
        try:
            # Verify content hash matches
            content_hash = hashlib.sha256(content.encode()).hexdigest()
            if content_hash != signature_data["content_hash"]:
                return False
            
            # Verify signature
            signature = bytes.fromhex(signature_data["signature"])
            self.public_key.verify(
                signature,
                content_hash.encode(),
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except Exception:
            return False
    
    def create_signature_chain(self, signatures: list) -> str:
        """Create a signature chain hash from multiple signatures.
        
        Args:
            signatures: List of signature dictionaries
            
        Returns:
            Chain hash as hex string
        """
        chain_data = json.dumps(signatures, sort_keys=True)
        return hashlib.sha256(chain_data.encode()).hexdigest()
