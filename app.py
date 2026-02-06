from flask import Flask, request, jsonify, render_template, redirect, url_for
import sqlite3
import os

app = Flask(__name__)

# Global connection for the challenge (Not thread-safe but fine for local CTF)
# check_same_thread=False is needed because Flask uses multiple threads
db_conn = sqlite3.connect(':memory:', check_same_thread=False)
cursor = db_conn.cursor()

# Create table
cursor.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT, password TEXT, role TEXT)")

# Insert Admin
cursor.execute("INSERT INTO users (email, password, role) VALUES ('admin@startup.io', 'super_secret_password_123', 'admin')")

# Insert Dev
cursor.execute("INSERT INTO users (email, password, role) VALUES ('dev@startup.io', 'dev_password', 'developer')")

db_conn.commit()

@app.route('/')
def home():
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email', '')
    password = data.get('password', '')

    print(f"[Attempt] Email: {email}, Password: {password}")

    # VULNERABILITY: Direct string injection
    # This allows ' OR 1=1 -- to work perfectly
    query = f"SELECT * FROM users WHERE email = '{email}' AND password = '{password}'"
    
    print(f"[SQL Executing] {query}")

    try:
        cur = db_conn.cursor()
        
        # Allows usage of ; to execute multiple statements (though fetchone gets the first result)
        # Using executescript would be for multiple statements but execute usually handles the injection fine for SELECT bypass
        cur.execute(query) 
        user = cur.fetchone()

        if user:
            print('[Success] User logged in')
            # user[1] is email, user[3] is role
            return jsonify({'success': True, 'redirect': '/dashboard', 'user': {'email': user[1], 'role': user[3]}})
        else:
            return jsonify({'success': False, 'error': 'Invalid email or password'}), 401
            
    except Exception as e:
        print(f"[Error] {e}")
        # In a real CTF, returning the error helps the attacker debug the injection
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
