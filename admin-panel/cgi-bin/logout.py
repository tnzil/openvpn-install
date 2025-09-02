#!/usr/bin/env python3
"""
OpenVPN Admin Panel - Logout Handler
"""
import cgi
import cgitb
import http.cookies

# Enable CGI error reporting
cgitb.enable()

def main():
    """Handle logout by clearing the session cookie"""
    # Clear the session cookie
    print("Content-Type: text/html")
    print("Set-Cookie: ovpn_admin_session=; Path=/; HttpOnly; SameSite=Strict; Expires=Thu, 01 Jan 1970 00:00:00 GMT")
    print("Location: /")
    print()

if __name__ == '__main__':
    main()