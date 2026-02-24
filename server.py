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
import json
import uuid
import random
import email.parser
import re
from urllib.parse import parse_qs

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

    def do_POST(self):
        if self.path == '/api/finds':
            self._handle_create_find()
        else:
            self.send_response(404)
            self.end_headers()

    def _handle_create_find(self):
        try:
            content_type = self.headers.get('Content-Type', '')
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)

            if 'multipart/form-data' not in content_type:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b'{"error":"Expected multipart/form-data"}')
                return

            # Parse multipart manually
            boundary = content_type.split('boundary=')[1].strip()
            if boundary.startswith('"') and boundary.endswith('"'):
                boundary = boundary[1:-1]
            
            parts = body.split(f'--{boundary}'.encode())
            fields = {}
            file_data = None
            file_name = None

            for part in parts:
                if not part or part.strip() == b'' or part.strip() == b'--':
                    continue
                # Split headers from body
                if b'\r\n\r\n' in part:
                    header_bytes, part_body = part.split(b'\r\n\r\n', 1)
                elif b'\n\n' in part:
                    header_bytes, part_body = part.split(b'\n\n', 1)
                else:
                    continue
                
                # Strip trailing \r\n
                if part_body.endswith(b'\r\n'):
                    part_body = part_body[:-2]
                
                header_str = header_bytes.decode('utf-8', errors='replace')
                
                # Get field name
                name_match = re.search(r'name="([^"]*)"', header_str)
                if not name_match:
                    continue
                field_name = name_match.group(1)
                
                # Check if it's a file
                filename_match = re.search(r'filename="([^"]*)"', header_str)
                if filename_match and filename_match.group(1):
                    file_name = filename_match.group(1)
                    file_data = part_body
                else:
                    fields[field_name] = part_body.decode('utf-8', errors='replace')

            # Save image if provided
            image_path = ""
            if file_data and file_name:
                img_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'images', 'finds')
                os.makedirs(img_dir, exist_ok=True)
                ext = os.path.splitext(file_name)[1] or '.jpg'
                img_name = f"{uuid.uuid4().hex[:12]}{ext}"
                img_full = os.path.join(img_dir, img_name)
                with open(img_full, 'wb') as f:
                    f.write(file_data)
                image_path = f"images/finds/{img_name}"

            # Generate ID
            find_id = f"FIND-{random.randint(1000,9999)}"

            def val(key):
                return fields.get(key, '')

            def num(key, default=0):
                v = fields.get(key, '')
                try: return float(v)
                except: return default

            new_find = {
                "id": find_id,
                "type_id": "",
                "name": val('name'),
                "measurements": {
                    "weight_g": num('weight_g'),
                    "diameter_mm": num('diameter_mm'),
                    "thickness_mm": num('thickness_mm')
                },
                "die_axis": int(num('die_axis')),
                "condition": {
                    "wear_grade": val('wear_grade'),
                    "damage": "none",
                    "patina": "none"
                },
                "find_location": {
                    "site_name": val('site_name'),
                    "coordinates": {
                        "lat": num('lat'),
                        "lon": num('lon')
                    },
                    "country": val('country')
                },
                "denomination": val('denomination'),
                "material": val('material'),
                "excavation_date": "",
                "scientific_dating": None,
                "stratigraphy": "",
                "archaeological_context": "",
                "associated_finds": [],
                "imperfections": {
                    "off_centre": False,
                    "double_strike": False,
                    "die_crack": False,
                    "clipping": False,
                    "other": "none"
                },
                "current_location": "",
                "provenance": [],
                "image": image_path,
                "notes": val('notes')
            }

            # Append to finds.json
            finds_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'finds.json')
            with open(finds_path, 'r') as f:
                data = json.load(f)
            data['finds'].append(new_find)
            with open(finds_path, 'w') as f:
                json.dump(data, f, indent=2)

            resp = json.dumps(new_find).encode()
            self.send_response(201)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(resp)))
            self.end_headers()
            self.wfile.write(resp)

        except Exception as e:
            import traceback
            traceback.print_exc()
            self.send_response(500)
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode())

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
