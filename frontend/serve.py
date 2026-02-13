#!/usr/bin/env python3
"""
Simple HTTP server to serve the dashboard HTML
"""
from http.server import HTTPServer, SimpleHTTPRequestHandler
import os
import sys

class MyHTTPRequestHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        # Add headers to prevent caching
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        super().end_headers()
    
    def log_message(self, format, *args):
        # Custom logging
        print(f"[{self.client_address[0]}] {format % args}", file=sys.stderr)

if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    port = 3000
    server = HTTPServer(('0.0.0.0', port), MyHTTPRequestHandler)
    
    print(f"✓ Dashboard serveur démarré sur http://localhost:{port}")
    print(f"✓ Backend API sur http://localhost:8000")
    print(f"✓ Appuyez sur Ctrl+C pour arrêter")
    print("=" * 60)
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n✓ Serveur arrêté")
        sys.exit(0)
