"""
Token Management Utility
Handles saving, loading, and managing ENC_TOKEN history
"""
import json
import os
from datetime import datetime
from typing import List, Dict, Optional

TOKEN_FILE = "tokens_history.json"

def load_tokens() -> List[Dict]:
    """Load tokens from file"""
    if os.path.exists(TOKEN_FILE):
        try:
            with open(TOKEN_FILE, 'r') as f:
                return json.load(f)
        except:
            return []
    return []

def save_token(token: str, label: Optional[str] = None) -> bool:
    """Save a new token to history"""
    if not token or len(token.strip()) == 0:
        return False
    
    tokens = load_tokens()
    
    # Check if token already exists
    for t in tokens:
        if t.get('token') == token:
            # Update last used time
            t['last_used'] = datetime.now().isoformat()
            t['use_count'] = t.get('use_count', 0) + 1
            with open(TOKEN_FILE, 'w') as f:
                json.dump(tokens, f, indent=2)
            return True
    
    # Add new token
    new_token = {
        'token': token,
        'label': label or f"Token {len(tokens) + 1}",
        'created': datetime.now().isoformat(),
        'last_used': datetime.now().isoformat(),
        'use_count': 1
    }
    tokens.append(new_token)
    
    try:
        with open(TOKEN_FILE, 'w') as f:
            json.dump(tokens, f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving token: {e}")
        return False

def delete_token(token: str) -> bool:
    """Delete a token from history"""
    tokens = load_tokens()
    tokens = [t for t in tokens if t.get('token') != token]
    
    try:
        with open(TOKEN_FILE, 'w') as f:
            json.dump(tokens, f, indent=2)
        return True
    except Exception as e:
        print(f"Error deleting token: {e}")
        return False

def get_token_list() -> List[Dict]:
    """Get list of all saved tokens"""
    return load_tokens()

def get_latest_token() -> Optional[str]:
    """Get the most recently used token"""
    tokens = load_tokens()
    if not tokens:
        return None
    
    # Sort by last_used, most recent first
    sorted_tokens = sorted(tokens, key=lambda x: x.get('last_used', ''), reverse=True)
    return sorted_tokens[0].get('token')

