
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
import dashboard_data

class DashboardHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            with open('dashboard.html', 'rb') as f:
                self.wfile.write(f.read())
        elif self.path == '/api/stats':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            data = dashboard_data.get_dashboard_data()
            self.wfile.write(json.dumps(data, default=str).encode())
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'Not found')

if __name__ == '__main__':
    server = HTTPServer(('localhost', 8000), DashboardHandler)
    print('Dashboard server running at http://localhost:8000')
    server.serve_forever()
