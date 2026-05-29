from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
from ocr_engine import process_plate

app = Flask(__name__)
CORS(app)

# Database Setup (SQLite - No Install Required)
def init_db():
    conn = sqlite3.connect('toll_system.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS vehicles 
        (plate TEXT PRIMARY KEY, owner TEXT, type TEXT, balance REAL, city TEXT, is_blacklisted INTEGER)''')
    
    # Add dummy data if empty
    cursor.execute("SELECT COUNT(*) FROM vehicles")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO vehicles VALUES ('GJ05AB1234', 'John Wick', 'Car', 500.0, 'SURAT', 0)")
        cursor.execute("INSERT INTO vehicles VALUES ('MH01BB9999', 'Tony Stark', 'Truck', 1200.0, 'MUMBAI', 0)")
        cursor.execute("INSERT INTO vehicles VALUES ('DL01CC1111', 'Bruce Wayne', 'Car', 50.0, 'DELHI', 1)")
    conn.commit()
    conn.close()

init_db()

@app.route('/scan', methods=['POST'])
def scan_vehicle():
    if 'image' not in request.files:
        return jsonify({"error": "No image"}), 400
    
    file = request.files['image'].read()
    plate_text = process_plate(file)

    if not plate_text:
        return jsonify({"error": "Plate not recognized"}), 404

    conn = sqlite3.connect('toll_system.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM vehicles WHERE plate=?", (plate_text,))
    vehicle = cursor.fetchone()
    conn.close()

    if vehicle:
        # Toll Logic
        toll_fee = 0 if vehicle[4] == "SURAT" else 100 # Local exemption
        status = "ALLOWED"
        if vehicle[5] == 1: status = "BLACKLISTED"
        elif vehicle[3] < toll_fee: status = "LOW_BALANCE"

        return jsonify({
            "plate": vehicle[0],
            "owner": vehicle[1],
            "type": vehicle[2],
            "balance": vehicle[3],
            "fee": toll_fee,
            "status": status
        })
    
    return jsonify({"plate": plate_text, "status": "UNKNOWN_VEHICLE"}), 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)