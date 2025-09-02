#!/usr/bin/env python3
"""
OpenVPN Admin Panel - Remove Client Handler
"""
import cgi
import cgitb
import os
import subprocess
import glob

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

def remove_openvpn_client(client_name):
    """Remove/revoke an OpenVPN client using the existing Easy-RSA infrastructure"""
    try:
        easyrsa_dir = '/etc/openvpn/easy-rsa'
        if not os.path.exists(easyrsa_dir):
            return False, "Easy-RSA directory not found"
        
        # Revoke the client certificate
        revoke_cmd = ['./easyrsa', '--batch', 'revoke', client_name]
        result = subprocess.run(
            revoke_cmd,
            cwd=easyrsa_dir,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode != 0:
            return False, f"Error revoking certificate: {result.stderr}"
        
        # Generate new CRL
        crl_cmd = ['./easyrsa', 'gen-crl']
        env = os.environ.copy()
        env['EASYRSA_CRL_DAYS'] = '3650'
        
        result = subprocess.run(
            crl_cmd,
            cwd=easyrsa_dir,
            env=env,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode != 0:
            return False, f"Error generating CRL: {result.stderr}"
        
        # Update CRL file
        try:
            if os.path.exists('/etc/openvpn/crl.pem'):
                os.remove('/etc/openvpn/crl.pem')
            
            if os.path.exists('/etc/openvpn/easy-rsa/pki/crl.pem'):
                subprocess.run(['cp', '/etc/openvpn/easy-rsa/pki/crl.pem', '/etc/openvpn/crl.pem'])
                subprocess.run(['chmod', '644', '/etc/openvpn/crl.pem'])
        except Exception as e:
            # CRL update failed, but revocation succeeded
            pass
        
        # Clean up client files
        try:
            # Remove .ovpn files from home directories
            for home_dir in ['/home', '/root']:
                for ovpn_file in glob.glob(f"{home_dir}/**/{client_name}.ovpn", recursive=True):
                    if os.path.exists(ovpn_file):
                        os.remove(ovpn_file)
            
            # Remove from IP pool if it exists
            ipp_file = '/etc/openvpn/ipp.txt'
            if os.path.exists(ipp_file):
                with open(ipp_file, 'r') as f:
                    lines = f.readlines()
                
                # Filter out the client's line
                filtered_lines = [line for line in lines if not line.startswith(f"{client_name},")]
                
                with open(ipp_file, 'w') as f:
                    f.writelines(filtered_lines)
            
            # Backup index.txt
            index_file = '/etc/openvpn/easy-rsa/pki/index.txt'
            if os.path.exists(index_file):
                subprocess.run(['cp', index_file, f"{index_file}.bk"])
        
        except Exception as e:
            # Cleanup failed, but revocation succeeded
            pass
        
        return True, f"Client {client_name} removed successfully"
    
    except subprocess.TimeoutExpired:
        return False, "Operation timed out"
    except Exception as e:
        return False, f"Error: {str(e)}"

def main():
    """Main handler for removing clients"""
    # Check authentication
    if not check_session():
        print("Content-Type: text/html")
        print("Location: /?error=auth")
        print()
        return
    
    # Parse form data
    form = cgi.FieldStorage()
    client_name = form.getvalue('client_name', '').strip()
    
    # Validate client name
    if not client_name:
        print("Content-Type: text/html")
        print("Location: /remove-client.html?error=empty_name")
        print()
        return
    
    # Remove the client
    success, message = remove_openvpn_client(client_name)
    
    if success:
        print("Content-Type: text/html")
        print("Location: /dashboard.html?success=client_removed")
        print()
    else:
        print("Content-Type: text/html")
        print("Location: /dashboard.html?error=operation_failed")
        print()

if __name__ == '__main__':
    main()