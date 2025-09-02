#!/usr/bin/env python3
"""
Simple HTTP server with CGI support for OpenVPN Admin Panel
"""
import http.server
import socketserver
import os
import sys

class AdminPanelHandler(http.server.CGIHTTPRequestHandler):
    """Custom handler for the admin panel"""
    
    def __init__(self, *args, **kwargs):
        # Set the CGI directories
        self.cgi_directories = ['/cgi-bin']
        super().__init__(*args, **kwargs)
    
    def do_GET(self):
        """Handle GET requests"""
        # Redirect root to index.html
        if self.path == '/':
            self.path = '/index.html'
        
        # Handle authentication check for protected pages
        if self.path in ['/dashboard.html', '/add-client.html', '/remove-client.html', '/download-client.html']:
            if not self._check_session():
                self.send_response(302)
                self.send_header('Location', '/?error=auth')
                self.end_headers()
                return
        
        super().do_GET()
    
    def _check_session(self):
        """Check if user has a valid session"""
        try:
            cookie_header = self.headers.get('Cookie', '')
            if 'ovpn_admin_session=' in cookie_header:
                # Extract session token
                for cookie in cookie_header.split(';'):
                    cookie = cookie.strip()
                    if cookie.startswith('ovpn_admin_session='):
                        session_token = cookie.split('=', 1)[1]
                        
                        # Import verification function
                        sys.path.append('/etc/openvpn/admin-panel/cgi-bin')
                        from auth import verify_session
                        return verify_session(session_token)
            return False
        except Exception:
            return False

def start_server(port=8080):
    """Start the admin panel server"""
    # Change to admin panel directory
    admin_dir = '/etc/openvpn/admin-panel'
    if os.path.exists(admin_dir):
        os.chdir(admin_dir)
    else:
        print(f"Error: Admin panel directory {admin_dir} not found")
        return False
    
    # Make CGI scripts executable
    cgi_dir = os.path.join(admin_dir, 'cgi-bin')
    if os.path.exists(cgi_dir):
        for filename in os.listdir(cgi_dir):
            filepath = os.path.join(cgi_dir, filename)
            if filename.endswith('.py'):
                os.chmod(filepath, 0o755)
    
    try:
        with socketserver.TCPServer(("", port), AdminPanelHandler) as httpd:
            print(f"OpenVPN Admin Panel server starting on http://localhost:{port}")
            print("Press Ctrl+C to stop the server")
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        return True
    except Exception as e:
        print(f"Error starting server: {e}")
        return False

if __name__ == '__main__':
    port = 8080
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print("Invalid port number. Using default port 8080.")
    
    start_server(port)