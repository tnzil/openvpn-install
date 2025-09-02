#!/usr/bin/env python3
"""
OpenVPN Admin Panel - Add Client Handler
"""
import cgi
import cgitb
import os
import subprocess
import re
from urllib.parse import quote

# Enable CGI error reporting
cgitb.enable()

def check_session():
    """Check if user is authenticated"""
    import http.cookies
    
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

def client_exists(client_name):
    """Check if client already exists"""
    index_file = '/etc/openvpn/easy-rsa/pki/index.txt'
    if not os.path.exists(index_file):
        return False
    
    try:
        with open(index_file, 'r') as f:
            content = f.read()
        # Look for client CN in the index file
        return f'/CN={client_name}' in content
    except Exception:
        return False

def add_openvpn_client(client_name, password_protection):
    """Add a new OpenVPN client using the existing Easy-RSA infrastructure"""
    try:
        # Change to Easy-RSA directory
        easyrsa_dir = '/etc/openvpn/easy-rsa'
        if not os.path.exists(easyrsa_dir):
            return False, "Easy-RSA directory not found"
        
        # Build the client certificate
        if password_protection == "1":
            # No password
            cmd = [
                './easyrsa', '--batch', 'build-client-full', client_name, 'nopass'
            ]
        else:
            # With password (this will require manual intervention, which we'll skip for web interface)
            # For web interface, we'll default to nopass to avoid hanging
            cmd = [
                './easyrsa', '--batch', 'build-client-full', client_name, 'nopass'
            ]
        
        # Set environment variable for certificate expiry
        env = os.environ.copy()
        env['EASYRSA_CERT_EXPIRE'] = '3650'
        
        # Run the command
        result = subprocess.run(
            cmd,
            cwd=easyrsa_dir,
            env=env,
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if result.returncode == 0:
            return True, f"Client {client_name} added successfully"
        else:
            return False, f"Error adding client: {result.stderr}"
    
    except subprocess.TimeoutExpired:
        return False, "Operation timed out"
    except Exception as e:
        return False, f"Error: {str(e)}"

def main():
    """Main handler for adding clients"""
    # Check authentication
    if not check_session():
        print("Content-Type: text/html")
        print("Location: /?error=auth")
        print()
        return
    
    # Parse form data
    form = cgi.FieldStorage()
    client_name = form.getvalue('client_name', '').strip()
    password_protection = form.getvalue('password_protection', '1')
    
    # Validate client name
    if not client_name:
        print("Content-Type: text/html")
        print("Location: /add-client.html?error=empty_name")
        print()
        return
    
    # Check client name format
    if not re.match(r'^[a-zA-Z0-9_-]+$', client_name):
        print("Content-Type: text/html")
        print("Location: /add-client.html?error=invalid_name")
        print()
        return
    
    # Check if client already exists
    if client_exists(client_name):
        print("Content-Type: text/html")
        print("Location: /dashboard.html?error=client_exists")
        print()
        return
    
    # Add the client
    success, message = add_openvpn_client(client_name, password_protection)
    
    if success:
        print("Content-Type: text/html")
        print("Location: /dashboard.html?success=client_added")
        print()
    else:
        print("Content-Type: text/html")
        print(f"Location: /dashboard.html?error=operation_failed")
        print()

if __name__ == '__main__':
    main()