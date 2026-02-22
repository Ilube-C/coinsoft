#!/usr/bin/env python3
"""
CoinSoft Web Server
Simple HTTP server with gzip, caching, and SO_REUSEADDR
"""
import http.server
import socketserver
import os
import socket
import gzip
import io

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception:
        return "localhost"

class CORSHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    # Static asset extensions for caching
    CACHEABLE = {'.js', '.css', '.png', '.jpg', '.jpeg', '.gif', '.svg', '.woff', '.woff2', '.ico'}
    COMPRESSIBLE = {'.html', '.css', '.js', '.json', '.svg', '.txt'}

    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*')
        # Cache headers for static assets
        ext = os.path.splitext(self.path)[1].split('?')[0]
        if ext in self.CACHEABLE:
            self.send_header('Cache-Control', 'public, max-age=86400')
        else:
            self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def do_GET(self):
        # Check if client accepts gzip
        accept_enc = self.headers.get('Accept-Encoding', '')
        ext = os.path.splitext(self.path)[1].split('?')[0]
        
        if 'gzip' in accept_enc and ext in self.COMPRESSIBLE:
            # Serve with gzip
            try:
                path = self.translate_path(self.path)
                if not os.path.isfile(path):
                    if os.path.isdir(path):
                        path = os.path.join(path, 'index.html')
                    if not os.path.isfile(path):
                        super().do_GET()
                        return
                
                with open(path, 'rb') as f:
                    content = f.read()
                
                buf = io.BytesIO()
                with gzip.GzipFile(fileobj=buf, mode='wb') as gz:
                    gz.write(content)
                compressed = buf.getvalue()
                
                ctype = self.guess_type(path)
                self.send_response(200)
                self.send_header('Content-Type', ctype)
                self.send_header('Content-Encoding', 'gzip')
                self.send_header('Content-Length', str(len(compressed)))
                self.end_headers()
                self.wfile.write(compressed)
            except Exception:
                super().do_GET()
        else:
            super().do_GET()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def log_message(self, format, *args):
        # Quieter logging
        pass

class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True

def main():
    PORT = 8080
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    try:
        with ReusableTCPServer(("", PORT), CORSHTTPRequestHandler) as httpd:
            local_ip = get_local_ip()
            print(f"🪙 CoinSoft Server Starting...")
            print(f"📱 Local access: http://localhost:{PORT}")
            print(f"🌐 Network access: http://{local_ip}:{PORT}")
            print(f"📁 Serving from: {os.getcwd()}")
            print(f"🛑 Press Ctrl+C to stop")
            print("-" * 50)
            httpd.serve_forever()
    except KeyboardInterrupt:
        print(f"\n🛑 Server stopped")
    except OSError as e:
        print(f"❌ Server error: {e}")
        raise

if __name__ == "__main__":
    main()
