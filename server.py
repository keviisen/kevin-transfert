#!/usr/bin/env python3
import http.server
import socketserver
import json
import os
import sqlite3
from urllib.parse import urlparse, parse_qs
from datetime import datetime
import threading

PORT = int(os.environ.get('PORT', 3000))
DB_FILE = 'fintech_data.db'
TRANSACTIONS = []

# Initialiser la base de données
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    # Table des transactions
    c.execute('''CREATE TABLE IF NOT EXISTS transactions
                 (id TEXT PRIMARY KEY, firstName TEXT, lastName TEXT, email TEXT, 
                  amount REAL, fees REAL, total REAL, country TEXT, mode TEXT, 
                  status TEXT, createdAt TEXT)''')
    
    # Table des visiteurs
    c.execute('''CREATE TABLE IF NOT EXISTS visitors
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, ip TEXT, userAgent TEXT, 
                  page TEXT, timestamp TEXT)''')
    
    # Table des clics/événements
    c.execute('''CREATE TABLE IF NOT EXISTS events
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, ip TEXT, eventType TEXT, 
                  eventData TEXT, timestamp TEXT)''')
    
    # Table des erreurs
    c.execute('''CREATE TABLE IF NOT EXISTS errors
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, ip TEXT, errorMessage TEXT, 
                  page TEXT, timestamp TEXT)''')
    
    conn.commit()
    conn.close()

def log_visitor(ip, userAgent, page):
    """Enregistrer la visite d'un utilisateur"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('INSERT INTO visitors (ip, userAgent, page, timestamp) VALUES (?, ?, ?, ?)',
              (ip, userAgent, page, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def log_event(ip, eventType, eventData):
    """Enregistrer un événement (clic, remplissage de formulaire, etc.)"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('INSERT INTO events (ip, eventType, eventData, timestamp) VALUES (?, ?, ?, ?)',
              (ip, eventType, eventData, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def log_error(ip, errorMessage, page):
    """Enregistrer une erreur"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('INSERT INTO errors (ip, errorMessage, page, timestamp) VALUES (?, ?, ?, ?)',
              (ip, errorMessage, page, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def save_transaction(data):
    """Sauvegarder une transaction"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    transaction_id = str(datetime.now().timestamp())
    c.execute('''INSERT INTO transactions 
                 (id, firstName, lastName, email, amount, fees, total, country, mode, status, createdAt)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
              (transaction_id, data.get('firstName'), data.get('lastName'), data.get('email'),
               data.get('amount'), data.get('fees'), data.get('total'), 
               data.get('country'), data.get('mode'), 'pending', datetime.now().isoformat()))
    conn.commit()
    conn.close()
    return transaction_id

def get_statistics():
    """Récupérer les statistiques"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    # Nombre de visiteurs uniques
    c.execute('SELECT COUNT(DISTINCT ip) FROM visitors')
    unique_visitors = c.fetchone()[0]
    
    # Nombre total de visites
    c.execute('SELECT COUNT(*) FROM visitors')
    total_visits = c.fetchone()[0]
    
    # Nombre de transactions
    c.execute('SELECT COUNT(*) FROM transactions')
    total_transactions = c.fetchone()[0]
    
    # Montant total collecté
    c.execute('SELECT SUM(total) FROM transactions WHERE status="pending"')
    total_amount = c.fetchone()[0] or 0
    
    # Nombre d'erreurs
    c.execute('SELECT COUNT(*) FROM errors')
    total_errors = c.fetchone()[0]
    
    # Top 5 pays
    c.execute('SELECT country, COUNT(*) as count FROM transactions GROUP BY country ORDER BY count DESC LIMIT 5')
    top_countries = c.fetchall()
    
    # Top 5 modes de réception
    c.execute('SELECT mode, COUNT(*) as count FROM transactions GROUP BY mode ORDER BY count DESC LIMIT 5')
    top_modes = c.fetchall()
    
    # Visiteurs par heure
    c.execute('''SELECT strftime('%Y-%m-%d %H:00:00', timestamp) as hour, COUNT(*) as count 
                 FROM visitors GROUP BY hour ORDER BY hour DESC LIMIT 24''')
    hourly_data = c.fetchall()
    
    conn.close()
    
    return {
        'uniqueVisitors': unique_visitors,
        'totalVisits': total_visits,
        'totalTransactions': total_transactions,
        'totalAmount': float(total_amount),
        'totalErrors': total_errors,
        'topCountries': top_countries,
        'topModes': top_modes,
        'hourlyData': hourly_data
    }

def get_all_transactions():
    """Récupérer toutes les transactions"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('SELECT * FROM transactions ORDER BY createdAt DESC')
    transactions = c.fetchall()
    conn.close()
    return transactions

def get_all_visitors():
    """Récupérer tous les visiteurs"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('SELECT * FROM visitors ORDER BY timestamp DESC LIMIT 100')
    visitors = c.fetchall()
    conn.close()
    return visitors

class TransactionHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path)
        client_ip = self.client_address[0]
        
        # Logger la visite
        if parsed_path.path in ['/', '/index.html']:
            log_visitor(client_ip, self.headers.get('User-Agent', 'Unknown'), parsed_path.path)
        
        if parsed_path.path == '/api/transactions':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(TRANSACTIONS).encode())
        
        elif parsed_path.path == '/api/statistics':
            stats = get_statistics()
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(stats).encode())
        
        elif parsed_path.path == '/api/all-transactions':
            transactions = get_all_transactions()
            trans_list = [{'id': t[0], 'firstName': t[1], 'lastName': t[2], 'email': t[3],
                          'amount': t[4], 'fees': t[5], 'total': t[6], 'country': t[7],
                          'mode': t[8], 'status': t[9], 'createdAt': t[10]} for t in transactions]
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(trans_list).encode())
        
        elif parsed_path.path == '/api/all-visitors':
            visitors = get_all_visitors()
            visitor_list = [{'id': v[0], 'ip': v[1], 'userAgent': v[2], 'page': v[3], 'timestamp': v[4]} 
                           for v in visitors]
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(visitor_list).encode())
        
        else:
            # Servir les fichiers statiques
            if parsed_path.path == '/' or parsed_path.path == '':
                self.path = '/index.html'
            super().do_GET()
    
    
    def do_POST(self):
        parsed_path = urlparse(self.path)
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode()
        client_ip = self.client_address[0]
        
        if parsed_path.path == '/api/transactions':
            try:
                data = json.loads(body)
                transaction_id = save_transaction(data)
                log_event(client_ip, 'transaction_created', json.dumps(data))
                
                transaction = {
                    'id': transaction_id,
                    **data,
                    'status': 'pending',
                    'createdAt': datetime.now().isoformat()
                }
                TRANSACTIONS.append(transaction)
                
                self.send_response(201)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps(transaction).encode())
            except Exception as e:
                log_error(client_ip, str(e), '/api/transactions')
                self.send_response(400)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode())
        
        elif parsed_path.path == '/api/process-payment':
            try:
                data = json.loads(body)
                log_event(client_ip, 'payment_processed', json.dumps(data))
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({'success': True, 'message': 'Payment processed successfully'}).encode())
            except Exception as e:
                log_error(client_ip, str(e), '/api/process-payment')
                self.send_response(400)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode())
        
        elif parsed_path.path == '/api/log-event':
            try:
                data = json.loads(body)
                log_event(client_ip, data.get('type'), data.get('data', ''))
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({'success': True}).encode())
            except Exception as e:
                self.send_response(400)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode())
        
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
        super().end_headers()

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    init_db()
    
    with socketserver.TCPServer(("", PORT), TransactionHandler) as httpd:
        print(f"✅ Serveur FinTech Transfer lancé!")
        print(f"🚀 Accédez à http://localhost:{PORT}")
        print(f"📊 Dashboard admin: http://localhost:{PORT}/admin.html")
        print(f"📝 Appuyez sur Ctrl+C pour arrêter le serveur")
        httpd.serve_forever()
