#!/usr/bin/env python3
"""
Simple HTTPS server to host Pkl target locally.
Serves files from the ../target directory on https://localhost:8443
"""
import http.server
import ssl
from pathlib import Path

# Configuration
HOST = 'localhost'
PORT = 8443
TARGET_DIR = Path(__file__).parent.parent / 'target'
CERT_FILE = Path(__file__).parent / 'localhost.pem'

class PackageHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(TARGET_DIR), **kwargs)

    def log_message(self, format, *args):
        print(f"[SERVER] {self.client_address[0]} - {format % args}")

def main():
    # Ensure target directory exists
    TARGET_DIR.mkdir(exist_ok=True)

    # Check certificate exists
    if not CERT_FILE.exists():
        print(f"Certificate not found: {CERT_FILE}")
        print(f"Generate it with: openssl req -x509 -newkey rsa:4096 -keyout {CERT_FILE} -out {CERT_FILE} -days 365 -nodes -subj '/CN=localhost'")
        return

    # Create HTTPS server
    server_address = (HOST, PORT)
    httpd = http.server.HTTPServer(server_address, PackageHTTPRequestHandler)

    # Wrap with SSL
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(CERT_FILE)
    httpd.socket = context.wrap_socket(httpd.socket, server_side=True)

    print(f"\n{'='*60}")
    print(f"Pkl Package Server Running")
    print(f"{'='*60}")
    print(f"  URL:         https://{HOST}:{PORT}/")
    print(f"  Directory:   {TARGET_DIR}")
    print(f"  Certificate: {CERT_FILE}")
    print(f"{'='*60}\n")
    print(f"Press Ctrl+C to stop the server\n")

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n\n✓ Server stopped")
        httpd.shutdown()

if __name__ == '__main__':
    main()
