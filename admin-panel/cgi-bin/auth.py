#!/usr/bin/env python3
"""
OpenVPN Admin Panel Authentication Handler
"""
import cgi
import cgitb
import os
import hashlib
import hmac
import http.cookies
import time
from urllib.parse import quote

# Enable CGI error reporting
cgitb.enable()

# Configuration
ADMIN_CONFIG_FILE = '/etc/openvpn/admin-panel.conf'
SESSION_TIMEOUT = 3600  # 1 hour
SESSION_COOKIE = 'ovpn_admin_session'

def load_admin_config():
    """Load admin credentials from config file"""
    if not os.path.exists(ADMIN_CONFIG_FILE):
        return None, None
    
    try:
        with open(ADMIN_CONFIG_FILE, 'r') as f:
            lines = f.read().strip().split('\n')
            if len(lines) >= 2:
                return lines[0].strip(), lines[1].strip()
    except Exception:
        pass
    return None, None

def create_session(username):
    """Create a secure session token"""
    timestamp = str(int(time.time()))
    data = f"{username}:{timestamp}"
    # Simple HMAC for session token (in production, use proper secret)
    secret = "openvpn_admin_secret_key"
    signature = hmac.new(secret.encode(), data.encode(), hashlib.sha256).hexdigest()
    return f"{data}:{signature}"

def verify_session(session_token):
    """Verify session token and check if it's still valid"""
    try:
        parts = session_token.split(':')
        if len(parts) != 3:
            return False
        
        username, timestamp, signature = parts
        data = f"{username}:{timestamp}"
        secret = "openvpn_admin_secret_key"
        expected_sig = hmac.new(secret.encode(), data.encode(), hashlib.sha256).hexdigest()
        
        # Verify signature
        if not hmac.compare_digest(signature, expected_sig):
            return False
        
        # Check if session is still valid (not expired)
        session_time = int(timestamp)
        current_time = int(time.time())
        if current_time - session_time > SESSION_TIMEOUT:
            return False
        
        return True
    except Exception:
        return False

def main():
    """Main authentication handler"""
    # Parse form data
    form = cgi.FieldStorage()
    username = form.getvalue('username', '').strip()
    password = form.getvalue('password', '').strip()
    
    # Load admin credentials
    admin_username, admin_password = load_admin_config()
    
    if not admin_username or not admin_password:
        # Configuration error
        print("Content-Type: text/html")
        print("Location: /?error=config")
        print()
        return
    
    # Verify credentials
    if username == admin_username and password == admin_password:
        # Create session
        session_token = create_session(username)
        
        # Set session cookie and redirect to dashboard
        print("Content-Type: text/html")
        print(f"Set-Cookie: {SESSION_COOKIE}={session_token}; Path=/; HttpOnly; SameSite=Strict")
        print("Location: /dashboard.html")
        print()
    else:
        # Invalid credentials
        print("Content-Type: text/html")
        print("Location: /?error=invalid")
        print()

if __name__ == '__main__':
    main()