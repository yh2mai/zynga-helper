"""Windows Credential Manager wrapper for secure credential storage."""

import win32cred
import win32con
import pywintypes
from typing import Optional


class WindowsCredentialManager:
    """Wrapper for Windows Credential Manager API."""
    
    CRED_TYPE = win32cred.CRED_TYPE_GENERIC
    CRED_PERSIST = win32cred.CRED_PERSIST_LOCAL_MACHINE
    
    def get_credential(self, target_name: str) -> Optional[str]:
        """
        Retrieves a credential from Windows Credential Manager.
        
        Args:
            target_name: The name/key of the credential to retrieve
            
        Returns:
            The credential value as a string, or None if not found
            
        Raises:
            CredentialError: If retrieval fails for reasons other than not found
        """
        try:
            cred = win32cred.CredRead(
                TargetName=target_name,
                Type=self.CRED_TYPE
            )
            
            # Extract credential blob (password)
            if cred and 'CredentialBlob' in cred:
                credential_blob = cred['CredentialBlob']
                # win32cred may return bytes in UTF-16-LE encoding
                if isinstance(credential_blob, bytes):
                    return credential_blob.decode('utf-16-le')
                return credential_blob
            
            return None
            
        except pywintypes.error as e:
            # Error code 1168 means credential not found
            if e.winerror == 1168:
                return None
            raise CredentialError(f"Failed to retrieve credential '{target_name}': {e}")
    
    def set_credential(self, target_name: str, credential: str, username: str = "CardGameHelper") -> None:
        """
        Stores a credential in Windows Credential Manager.
        
        Args:
            target_name: The name/key for the credential
            credential: The credential value to store
            username: Optional username for the credential (default: "CardGameHelper")
            
        Raises:
            CredentialError: If storage fails
        """
        try:
            # Create credential structure
            # Note: CredentialBlob should be a string for win32cred
            cred = {
                'Type': self.CRED_TYPE,
                'TargetName': target_name,
                'CredentialBlob': credential,
                'Persist': self.CRED_PERSIST,
                'UserName': username,
                'Comment': 'Stored by Card Game Helper'
            }
            
            # Write credential
            win32cred.CredWrite(cred, 0)
            
        except pywintypes.error as e:
            raise CredentialError(f"Failed to store credential '{target_name}': {e}")
    
    def delete_credential(self, target_name: str) -> bool:
        """
        Deletes a credential from Windows Credential Manager.
        
        Args:
            target_name: The name/key of the credential to delete
            
        Returns:
            True if deleted successfully, False if credential not found
            
        Raises:
            CredentialError: If deletion fails for reasons other than not found
        """
        try:
            win32cred.CredDelete(
                TargetName=target_name,
                Type=self.CRED_TYPE
            )
            return True
            
        except pywintypes.error as e:
            # Error code 1168 means credential not found
            if e.winerror == 1168:
                return False
            raise CredentialError(f"Failed to delete credential '{target_name}': {e}")
    
    def credential_exists(self, target_name: str) -> bool:
        """
        Checks if a credential exists in Windows Credential Manager.
        
        Args:
            target_name: The name/key of the credential to check
            
        Returns:
            True if credential exists, False otherwise
        """
        return self.get_credential(target_name) is not None


class CredentialError(Exception):
    """Raised when credential operations fail."""
    pass
