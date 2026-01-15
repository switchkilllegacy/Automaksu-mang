from flask import Flask, jsonify, send_from_directory, request
import random
import os

app = Flask(__name__, static_folder='.')

# --- ABIFUNKTSIOONID ANDMETE GENEREERIMISEKS ---
def generate_random_car():
    mark_mudelid = [
        ("Toyota", "Avensis"), ("Honda", "Civic"), ("Volkswagen", "Passat"), 
        ("Audi", "A6"), ("BMW", "530d"), ("Skoda", "Octavia"), 
        ("Kia", "Sportage"), ("Volvo", "XC60"), ("Mercedes-Benz", "E 220"),
        ("Subaru", "Outback"), ("Ford", "Focus"), ("Renault", "Megane"),
        ("Peugeot", "3008"), ("Nissan", "Qashqai"), ("Hyundai", "Tucson")
    ]
    valik = random.choice(mark_mudelid)
    
    # Genereerime suvalised tehnilised andmed
    aasta = random.randint(2010, 2024)
    voimsus = random.randint(80, 250)
    mass = random.randint(1200, 2500)
    co2 = random.randint(100, 250)
    
    # Lihtsustatud automaksu arvutus loogika
    aastamaks = (co2 * 0.5) + (mass * 0.1) + (voimsus * 0.2)
    reg_tasu = aastamaks * 2.5
    
    return {
        "mark": valik[0],
        "mudel": valik[1],
        "esmane_reg": f"01.01.{aasta}",
        "mootori_voimsus": voimsus,
        "mootori_maht": random.randint(1400, 3000),
        "kytuse_tyyp": random.choice(["Bensiin", "Diisel", "Hübriid"]),
        "taismass": mass,
        "kere_nimetus": random.choice(["Sedaan", "Universaal", "Maastur"]),
        "co2": co2,
        "aastamaks": round(aastamaks, 2),
        "registreerimistasu": round(reg_tasu, 2)
    }

# --- MARSRUUDID (ROUTES) ---

@app.route('/')
def index():
    # Serveerib mängu pealehte
    return send_from_directory('.', 'game.html')

@app.route('/data.php', methods=['GET'])
def get_game_data():
    # Loeb URL-ist parameetrit ?count=X (vaikimisi 3)
    try:
        count = int(request.args.get('count', 3))
    except ValueError:
        count = 3
    
    # Piirame vahemiku (2 kuni 4)
    if count < 2: count = 2
    if count > 4: count = 4

    # Genereerime vastava arvu autosid
    cars = [generate_random_car() for _ in range(count)]
    
    # Valime ühe õigeks vastuseks
    correct_index = random.randint(0, count - 1)
    target_car = cars[correct_index]
    
    response_data = {
        "target": {
            "aastamaks": target_car["aastamaks"],
            "registreerimistasu": target_car["registreerimistasu"]
        },
        "cars": cars,
        "correctIndex": correct_index
    }
    
    return jsonify(response_data)

@app.route('/<path:path>')
def serve_static(path):
    # Serveerib style.css, game.js jm faile
    return send_from_directory('.', path)

if __name__ == '__main__':
    print("Mäng käivitus! Ava brauseris: http://127.0.0.1:5000")
    app.run(debug=True, port=5000)