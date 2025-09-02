# OpenVPN Admin Panel

A web-based administration panel for managing OpenVPN clients, integrated with the openvpn-install script.

## Features

- 🔐 **Secure Authentication**: Random username/password generated during installation
- 👥 **Client Management**: Add and remove VPN clients via web interface
- 📊 **Dashboard**: View all current VPN clients and their status
- 🚀 **Easy Installation**: Install with a single option in the main script
- 🔧 **System Integration**: Runs as a systemd service for reliability
- 📱 **Responsive Design**: Works on desktop and mobile devices

## Screenshots

### Login Interface
![Admin Panel Login](https://github.com/user-attachments/assets/d4687972-b0cd-4169-b2dd-363d4448c5da)

### Dashboard
![Admin Panel Dashboard](https://github.com/user-attachments/assets/20adf0a6-999b-4fa6-aaeb-35582559daa7)

### Add Client Interface
![Add Client](https://github.com/user-attachments/assets/e758ee23-924c-44dc-94b1-752e78399b1c)

## Installation

1. **Run the OpenVPN install script:**
   ```bash
   sudo ./openvpn-install.sh
   ```

2. **Select "Manage admin panel" option (option 3)**

3. **Choose "Install admin panel" (option 1)**

4. **Access the panel at:** `http://your-server-ip:8080`

## Usage

### Installing the Admin Panel

After OpenVPN is installed, run the script again and select:
- Option 3: Manage admin panel
- Option 1: Install admin panel

The installer will:
- Generate random admin credentials
- Install the web interface
- Create a systemd service
- Start the admin panel on port 8080

### Managing Clients

1. **Login** with the generated credentials
2. **Add clients** using the "Add New Client" button
3. **Remove clients** using the "Remove Client" button
4. **View status** of all clients on the dashboard

### Admin Panel Management

The script provides options to:
- View admin credentials
- Restart the admin panel service
- Stop/start the service
- Completely uninstall the admin panel

## Security Features

- **Random Credentials**: Username and password are randomly generated
- **Session Management**: Secure session tokens with expiration
- **HTTP-Only Cookies**: Protection against XSS attacks
- **Input Validation**: Client names are validated for security
- **Port Isolation**: Runs on a separate port (8080)

## Technical Details

### Components

- **Frontend**: HTML/CSS/JavaScript with responsive design
- **Backend**: Python CGI scripts for server-side logic
- **Server**: Python's built-in HTTP server with CGI support
- **Authentication**: Session-based with HMAC tokens
- **Integration**: Uses existing Easy-RSA infrastructure

### File Structure

```
admin-panel/
├── index.html              # Login page
├── dashboard.html           # Main dashboard
├── add-client.html          # Add client form
├── remove-client.html       # Remove client form
├── server.py               # HTTP server with CGI support
└── cgi-bin/
    ├── auth.py             # Authentication handler
    ├── list_clients.py     # Client listing API
    ├── add_client.py       # Add client handler
    ├── remove_client.py    # Remove client handler
    └── logout.py           # Logout handler
```

### Configuration

- **Config file**: `/etc/openvpn/admin-panel.conf`
- **Installation path**: `/etc/openvpn/admin-panel/`
- **Service name**: `openvpn-admin.service`
- **Default port**: 8080

## Firewall Configuration

The installer can automatically open port 8080 if you have:
- `ufw` (Ubuntu/Debian)
- `firewall-cmd` (CentOS/RHEL/Fedora)

Or configure manually:
```bash
# UFW
sudo ufw allow 8080/tcp

# Firewalld
sudo firewall-cmd --permanent --add-port=8080/tcp
sudo firewall-cmd --reload

# iptables
sudo iptables -A INPUT -p tcp --dport 8080 -j ACCEPT
```

## Requirements

- **Python 3**: Required for the web server
- **OpenVPN**: Must be installed first using openvpn-install.sh
- **Root access**: Required for installation and client management
- **Network access**: Port 8080 must be accessible

## Troubleshooting

### Check Service Status
```bash
sudo systemctl status openvpn-admin.service
```

### View Logs
```bash
sudo journalctl -u openvpn-admin.service -f
```

### Restart Service
```bash
sudo systemctl restart openvpn-admin.service
```

### View Credentials
```bash
sudo cat /etc/openvpn/admin-panel.conf
```

## Security Considerations

- **Network Security**: Consider restricting access to port 8080 to trusted networks
- **HTTPS**: For production use, consider setting up a reverse proxy with HTTPS
- **Firewall**: Ensure proper firewall configuration
- **Updates**: Keep the system and Python updated

## Compatibility

The admin panel is compatible with the same systems as the main openvpn-install script:
- Ubuntu 18.04+
- Debian 10+
- CentOS 7+
- Fedora 35+
- Arch Linux
- Rocky Linux 8+
- AlmaLinux 8+