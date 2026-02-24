from flask import Flask, render_template, jsonify
import json
import threading
import os
import scraper

app = Flask(__name__)
DATA_FILE = "trend_data.json"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/data')
def get_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return jsonify(json.load(f))
    return jsonify({})

if __name__ == '__main__':
    crawler_thread = threading.Thread(target=scraper.run_crawler, daemon=True)
    crawler_thread.start()
    
    app.run(host='0.0.0.0', debug=True, port=5000, use_reloader=False)