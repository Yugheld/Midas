"""
Simple web server to view MIDAS conversations locally.
Run: python server.py
Then open: http://localhost:8000
"""

import http.server
import socketserver
import json
import os
from pathlib import Path
from treasury import get_treasury_status, get_ledger_summary, add_transaction

PORT = 8000
CONVERSATIONS_DIR = Path(__file__).parent / "conversations"

class MidasHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(Path(__file__).parent / "website"), **kwargs)

    def do_GET(self):
        # API endpoint for conversations
        if self.path == "/api/conversations":
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()

            conversations = []
            if CONVERSATIONS_DIR.exists():
                for f in sorted(CONVERSATIONS_DIR.glob("*.json"), reverse=True):
                    try:
                        with open(f) as file:
                            conversations.append(json.load(file))
                    except:
                        pass

            self.wfile.write(json.dumps(conversations).encode())
            return

        # API endpoint for treasury balance
        if self.path == "/api/treasury":
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()

            try:
                treasury = get_treasury_status()
            except Exception as e:
                treasury = {"error": str(e)}

            self.wfile.write(json.dumps(treasury).encode())
            return

        # API endpoint for ledger/spending
        if self.path == "/api/ledger":
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()

            try:
                ledger = get_ledger_summary()
            except Exception as e:
                ledger = {"error": str(e)}

            self.wfile.write(json.dumps(ledger).encode())
            return

        # Serve static files
        super().do_GET()

if __name__ == "__main__":
    with socketserver.TCPServer(("", PORT), MidasHandler) as httpd:
        print(f"\nMIDAS Viewer running at http://localhost:{PORT}")
        print("Press Ctrl+C to stop\n")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")
