#!/usr/bin/env python3
"""
Simple Web Server for Kolam Web App
"""

import http.server
import socketserver
import webbrowser
import threading
import time
import os
import json
from urllib.parse import urlparse, parse_qs

class KolamHandler(http.server.SimpleHTTPRequestHandler):
    """Simple handler for serving the Kolam web app"""
    
    def do_GET(self):
        """Handle GET requests"""
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/':
            # Serve the main HTML file
            self.serve_html_file()
        elif parsed_path.path == '/api/generate':
            # Handle pattern generation API
            self.handle_generate_api()
        elif parsed_path.path == '/api/health':
            # Health check
            self.send_json_response({'status': 'healthy', 'message': 'Kolam web app is running'})
        else:
            # Try to serve other files
            super().do_GET()
    
    def do_POST(self):
        """Handle POST requests"""
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/api/generate':
            self.handle_generate_api_post()
        else:
            self.send_error(404, "Not Found")
    
    def serve_html_file(self):
        """Serve the enhanced Kolam web app HTML file"""
        try:
            html_file = 'enhanced_web_app.html'
            if os.path.exists(html_file):
                with open(html_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                self.wfile.write(content.encode('utf-8'))
            else:
                self.send_error(404, f"File not found: {html_file}")
        except Exception as e:
            print(f"Error serving HTML: {e}")
            self.send_error(500, "Internal Server Error")
    
    def handle_generate_api(self):
        """Handle pattern generation API (GET)"""
        try:
            parsed_path = urlparse(self.path)
            query_params = parse_qs(parsed_path.query)
            
            # Extract parameters
            grid_size = query_params.get('grid_size', ['8x8'])[0]
            symmetry_type = query_params.get('symmetry_type', ['radial'])[0]
            complexity_level = query_params.get('complexity_level', ['intermediate'])[0]
            density = float(query_params.get('density', ['0.5'])[0])
            name = query_params.get('name', ['Generated Pattern'])[0]
            
            # Generate mock pattern
            pattern_data = self.generate_mock_pattern(grid_size, symmetry_type, complexity_level, density)
            
            response = {
                'success': True,
                'pattern': {
                    'name': name,
                    'grid_size': grid_size,
                    'symmetry_type': symmetry_type,
                    'complexity_level': complexity_level,
                    'density': density,
                    'pattern_data': pattern_data['pattern_data'],
                    'generation_time': pattern_data['generation_time'],
                    'complexity_score': pattern_data['complexity_score'],
                    'symmetry_score': pattern_data['symmetry_score'],
                    'quality_score': pattern_data['quality_score'],
                    'timestamp': time.time(),
                    'active_points': pattern_data['active_points']
                }
            }
            
            self.send_json_response(response)
            
        except Exception as e:
            print(f"Error in generate API: {e}")
            self.send_json_response({
                'success': False,
                'error': str(e)
            }, status=500)
    
    def handle_generate_api_post(self):
        """Handle pattern generation API (POST)"""
        try:
            # Read request body
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            # Extract parameters
            grid_size = data.get('grid_size', '8x8')
            symmetry_type = data.get('symmetry_type', 'radial')
            complexity_level = data.get('complexity_level', 'intermediate')
            density = float(data.get('density', 0.5))
            name = data.get('name', 'Generated Pattern')
            
            # Generate mock pattern
            pattern_data = self.generate_mock_pattern(grid_size, symmetry_type, complexity_level, density)
            
            response = {
                'success': True,
                'pattern': {
                    'name': name,
                    'grid_size': grid_size,
                    'symmetry_type': symmetry_type,
                    'complexity_level': complexity_level,
                    'density': density,
                    'pattern_data': pattern_data['pattern_data'],
                    'generation_time': pattern_data['generation_time'],
                    'complexity_score': pattern_data['complexity_score'],
                    'symmetry_score': pattern_data['symmetry_score'],
                    'quality_score': pattern_data['quality_score'],
                    'timestamp': time.time(),
                    'active_points': pattern_data['active_points']
                }
            }
            
            self.send_json_response(response)
            
        except Exception as e:
            print(f"Error in generate API POST: {e}")
            self.send_json_response({
                'success': False,
                'error': str(e)
            }, status=500)
    
    def generate_mock_pattern(self, grid_size, symmetry_type, complexity_level, density):
        """Generate mock pattern data"""
        import random
        import math
        
        grid_dims = [int(x) for x in grid_size.split('x')]
        rows, cols = grid_dims
        
        # Generate pattern data
        pattern_data = []
        for i in range(rows):
            row = []
            for j in range(cols):
                value = random.random() < density
                
                # Apply symmetry
                if symmetry_type == 'radial':
                    center_x, center_y = cols / 2, rows / 2
                    distance = math.sqrt((i - center_y) ** 2 + (j - center_x) ** 2)
                    max_distance = math.sqrt((rows/2) ** 2 + (cols/2) ** 2)
                    value = distance < max_distance * density
                elif symmetry_type == 'bilateral':
                    mirror_j = cols - 1 - j
                    if j < cols / 2:
                        value = random.random() < density
                    else:
                        value = pattern_data[i][mirror_j] if j < len(pattern_data[i]) else random.random() < density
                
                row.append(value)
            pattern_data.append(row)
        
        # Calculate metrics
        active_points = sum(sum(row) for row in pattern_data)
        total_points = rows * cols
        
        complexity_score = min(0.3 + (active_points / total_points) * 0.7 + random.random() * 0.2, 1.0)
        symmetry_score = min(0.5 + random.random() * 0.5, 1.0)
        quality_score = (complexity_score + symmetry_score) / 2 + random.random() * 0.1
        quality_score = min(quality_score, 1.0)
        
        generation_time = 0.001 + random.random() * 0.002
        
        return {
            'pattern_data': pattern_data,
            'generation_time': generation_time,
            'complexity_score': complexity_score,
            'symmetry_score': symmetry_score,
            'quality_score': quality_score,
            'active_points': active_points
        }
    
    def send_json_response(self, data, status=200):
        """Send JSON response"""
        self.send_response(status)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        
        json_data = json.dumps(data, indent=2)
        self.wfile.write(json_data.encode('utf-8'))
    
    def log_message(self, format, *args):
        """Override to use print instead of stderr"""
        print(f"{self.address_string()} - {format % args}")


def start_server(port=8080, open_browser=True):
    """Start the simple web server"""
    try:
        with socketserver.TCPServer(("", port), KolamHandler) as httpd:
            print(f"🎨 Kolam Web App Server Starting...")
            print(f"🌐 Server running at: http://localhost:{port}")
            print(f"📁 Serving files from: {os.getcwd()}")
            
            if open_browser:
                # Open browser in a separate thread
                def open_browser():
                    time.sleep(1)  # Give server time to start
                    webbrowser.open(f'http://localhost:{port}')
                
                browser_thread = threading.Thread(target=open_browser)
                browser_thread.daemon = True
                browser_thread.start()
            
            print("✅ Server started successfully!")
            print("🎯 Features available:")
            print("   • Wireframe-style layout")
            print("   • Real-time pattern generation")
            print("   • Interactive parameter controls")
            print("   • CLI-style pattern visualization")
            print("\n⏹️  Press Ctrl+C to stop the server")
            
            httpd.serve_forever()
            
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")


def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Kolam Web Server')
    parser.add_argument('--port', type=int, default=8080, help='Port to run server on')
    parser.add_argument('--no-browser', action='store_true', help='Do not open browser automatically')
    
    args = parser.parse_args()
    
    start_server(port=args.port, open_browser=not args.no_browser)


if __name__ == '__main__':
    main()
