#!/usr/bin/env python3
"""
OpenVPN Admin Panel - Client List Handler
"""
import json
import cgi
import cgitb
import os
import re
from datetime import datetime

# Enable CGI error reporting
cgitb.enable()

def check_session():
    """Check if user is authenticated"""
    # Import session checking logic from auth.py
    import http.cookies
    import os
    
    # Get session cookie
    cookie_string = os.environ.get('HTTP_COOKIE', '')
    cookies = http.cookies.SimpleCookie()
    try:
        cookies.load(cookie_string)
        session_token = cookies.get('ovpn_admin_session')
        if session_token:
            # Import verify_session from auth module
            import sys
            sys.path.append('/etc/openvpn/admin-panel/cgi-bin')
            from auth import verify_session
            return verify_session(session_token.value)
    except Exception:
        pass
    return False

def parse_client_index():
    """Parse the Easy-RSA index file to get client information"""
    index_file = '/etc/openvpn/easy-rsa/pki/index.txt'
    clients = []
    
    if not os.path.exists(index_file):
        return clients
    
    try:
        with open(index_file, 'r') as f:
            lines = f.readlines()
        
        # Skip the first line (header)
        for line in lines[1:]:
            line = line.strip()
            if not line:
                continue
            
            parts = line.split('\t')
            if len(parts) >= 6:
                status = parts[0]  # V = Valid, R = Revoked
                expiry = parts[1]
                serial = parts[2]
                filename = parts[3]
                subject = parts[4]
                
                # Extract CN (Common Name) from subject
                cn_match = re.search(r'/CN=([^/]+)', subject)
                if cn_match:
                    client_name = cn_match.group(1)
                    
                    # Parse expiry date
                    try:
                        expiry_date = datetime.strptime(expiry, '%y%m%d%H%M%SZ')
                        expiry_str = expiry_date.strftime('%Y-%m-%d %H:%M')
                    except:
                        expiry_str = 'Invalid date'
                    
                    clients.append({
                        'name': client_name,
                        'status': 'Valid' if status == 'V' else 'Revoked',
                        'expiry': expiry_str,
                        'serial': serial
                    })
    except Exception as e:
        pass
    
    return clients

def main():
    """Main handler for listing clients"""
    # Check authentication
    if not check_session():
        print("Status: 401 Unauthorized")
        print("Content-Type: application/json")
        print()
        print(json.dumps({"error": "Authentication required"}))
        return
    
    # Get clients list
    clients = parse_client_index()
    
    # Return JSON response
    print("Content-Type: application/json")
    print()
    print(json.dumps({"clients": clients}))

if __name__ == '__main__':
    main()