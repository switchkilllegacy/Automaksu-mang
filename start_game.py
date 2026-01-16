from flask import Flask, jsonify, send_from_directory, request
import random
from datetime import datetime
from enum import Enum

app = Flask(__name__, static_folder='.')

# Enums matching Estonian tax system
class AutoTyyp(Enum):
    SOIDUAUTO = 'SÕIDUAUTO'
    KAUBIK = 'KAUBIK'
    MOOTORRATAS = 'MOOTORRATAS'
    MAASTIKUSOIDUK = 'MAASTIKUSÕIDUK'
    RATASTRAKTOR = 'RATASTRAKTOR'

class MootoriTyyp(Enum):
    SISEPÕLEMISMOOTORIGA = 'SISEPÕLEMISMOOTORIGA'
    ELEKTRI = 'ELEKTRI'
    HYBRIID = 'HÜBRIID'

class CO2Tyyp(Enum):
    WLTP = 'WLTP'
    NEDC = 'NEDC'
    PUUDUB = 'PUUDUB'

def arvuta_aastamaks(vanus, auto_tyyp, mootor_tyyp, co2_tyyp, co2, mass, maht, voimsus):
    """Calculate annual tax according to Estonian tax law."""
    baastasu = 0
    lisatasud = 0
    
    if auto_tyyp == AutoTyyp.SOIDUAUTO:
        baastasu = 50
        
        if mootor_tyyp != MootoriTyyp.ELEKTRI:
            if co2_tyyp == CO2Tyyp.WLTP:
                if 118 <= co2 <= 150:
                    lisatasud += 3 * (co2 - 117)
                elif 150 < co2 <= 200:
                    lisatasud += (150 - 117) * 3 + 3.5 * (co2 - 150)
                elif co2 > 200:
                    lisatasud += (150 - 117) * 3 + (200 - 150) * 3.5 + 4 * (co2 - 200)
            elif co2_tyyp == CO2Tyyp.NEDC:
                lisatasud += co2 * 1.21
            else:  # PUUDUB
                lisatasud += voimsus * 0.29 + mass * 0.07 + vanus * 4.92
        
        # Mass tax
        if mootor_tyyp == MootoriTyyp.SISEPÕLEMISMOOTORIGA and mass > 2000:
            massitasu = min((mass - 2000) * 0.4, 400)
            lisatasud += massitasu
        elif mootor_tyyp == MootoriTyyp.ELEKTRI and mass > 2400:
            massitasu = min((mass - 2400) * 0.4, 440)
            lisatasud += massitasu
        elif mootor_tyyp == MootoriTyyp.HYBRIID and mass > 2200:
            massitasu = min((mass - 2200) * 0.4, 440)
            lisatasud += massitasu
        
        # Age discount
        if 1 <= vanus <= 15:
            vanuse_kordaja = (100 - (vanus - 1) * (90 / 15)) / 100
            lisatasud = lisatasud * vanuse_kordaja
        elif vanus > 15:
            lisatasud = lisatasud * 0.1
    
    elif auto_tyyp == AutoTyyp.KAUBIK:
        baastasu = 50
        
        if mootor_tyyp == MootoriTyyp.ELEKTRI:
            baastasu = 30
        else:
            if co2_tyyp == CO2Tyyp.WLTP:
                if 205 <= co2 <= 250:
                    lisatasud += 3 * (co2 - 204)
                elif 250 < co2 <= 300:
                    lisatasud += (250 - 204) * 3 + 3.5 * (co2 - 250)
                elif co2 > 300:
                    lisatasud += (250 - 204) * 3 + (300 - 250) * 3.5 + 4 * (co2 - 300)
            elif co2_tyyp == CO2Tyyp.NEDC:
                lisatasud = co2 * 1.3
            else:
                lisatasud += voimsus * 0.4 + mass * 0.07 + vanus * 5.16
            
            if 1 <= vanus <= 15:
                vanuse_kordaja = (100 - (vanus - 1) * (90 / 15)) / 100
                lisatasud = lisatasud * vanuse_kordaja
            elif vanus > 15:
                lisatasud = lisatasud * 0.1
    
    elif auto_tyyp in [AutoTyyp.RATASTRAKTOR, AutoTyyp.MOOTORRATAS, AutoTyyp.MAASTIKUSOIDUK]:
        if vanus < 10:
            if 50 < maht <= 125:
                lisatasud += 30
            elif 125 < maht <= 500:
                lisatasud += 45
            elif 500 < maht <= 1000:
                lisatasud += 60
            elif 1000 < maht <= 1500:
                lisatasud += 75
            elif maht > 1500:
                lisatasud += 90
        elif 10 <= vanus < 20:
            if 125 < maht <= 500:
                lisatasud += 30
            elif 500 < maht <= 1000:
                lisatasud += 45
            elif 1000 < maht <= 1500:
                lisatasud += 60
            elif maht > 1500:
                lisatasud += 75
    
    return baastasu + lisatasud

def arvuta_registreerimismaks(vanus, auto_tyyp, mootor_tyyp, co2_tyyp, co2, mass, maht, voimsus):
    """Calculate registration fee according to Estonian tax law."""
    baastasu = 0
    lisatasud = 0
    
    if auto_tyyp == AutoTyyp.SOIDUAUTO:
        baastasu = 150
        
        if mootor_tyyp != MootoriTyyp.ELEKTRI:
            if co2_tyyp == CO2Tyyp.WLTP:
                if co2 != 0:
                    if 1 <= co2 <= 117:
                        lisatasud += 5 * co2
                    elif 118 <= co2 <= 150:
                        lisatasud += 5 * 117 + 10 * (co2 - 117)
                    elif 150 < co2 <= 200:
                        lisatasud += 5 * 117 + (150 - 117) * 10 + 30 * (co2 - 150)
                    elif co2 > 200:
                        lisatasud += 5 * 117 + (150 - 117) * 10 + (200 - 150) * 30 + 50 * (co2 - 200)
            elif co2_tyyp == CO2Tyyp.NEDC:
                lisatasud += co2 * 1.21
            else:
                lisatasud += voimsus * 0.29 + mass * 0.07 + vanus * 4.92
        
        # Mass tax
        if mootor_tyyp == MootoriTyyp.SISEPÕLEMISMOOTORIGA and mass > 2000:
            massitasu = min((mass - 2000) * 2, 2000)
            lisatasud += massitasu
        elif mootor_tyyp == MootoriTyyp.ELEKTRI and mass > 2400:
            massitasu = min((mass - 2400) * 2, 2200)
            lisatasud += massitasu
        elif mootor_tyyp == MootoriTyyp.HYBRIID and mass > 2200:
            massitasu = min((mass - 2200) * 2, 2000)
            lisatasud += massitasu
    
    elif auto_tyyp == AutoTyyp.KAUBIK:
        if mootor_tyyp != MootoriTyyp.ELEKTRI:
            baastasu = 300
            if co2_tyyp == CO2Tyyp.WLTP:
                if 1 <= co2 <= 204:
                    lisatasud += 2 * co2
                elif 205 <= co2 <= 250:
                    lisatasud += 30 * (co2 - 204)
                elif 250 < co2 <= 300:
                    lisatasud += (250 - 204) * 30 + 35 * (co2 - 250)
                elif co2 > 300:
                    lisatasud += (250 - 204) * 30 + (300 - 250) * 35 + 40 * (co2 - 300)
            elif co2_tyyp == CO2Tyyp.NEDC:
                lisatasud += co2 * 1.3
            else:
                lisatasud += voimsus * 0.4 + mass * 0.07 + vanus * 5.16
        else:
            baastasu = 200
    
    # Age discount
    if 1 < vanus <= 15:
        vanuse_kordaja = (100 - (vanus - 1) * (90 / 15)) / 100
        lisatasud = lisatasud * vanuse_kordaja
    elif 15 < vanus <= 20:
        vanuse_kordaja = (10 - (vanus - 15) * (5 / 5)) / 100
        lisatasud = lisatasud * vanuse_kordaja
    elif vanus > 20:
        lisatasud = lisatasud * 0.05
    
    return baastasu + lisatasud

# Sample Estonian car database (you should replace this with real data)
# Format: (mark, mudel, year_range, co2_range, mass_range, engine_range, power_range, fuel_type, co2_type)
ESTONIAN_CARS = [
    # Toyota
    ("Toyota", "Avensis", (2009, 2018), (119, 165), (1400, 1650), (1600, 2000), (90, 130), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    ("Toyota", "Corolla", (2013, 2024), (87, 140), (1300, 1500), (1200, 1800), (72, 125), [MootoriTyyp.SISEPÕLEMISMOOTORIGA, MootoriTyyp.HYBRIID], CO2Tyyp.WLTP),
    ("Toyota", "RAV4", (2013, 2024), (127, 175), (1600, 1900), (1800, 2500), (110, 180), [MootoriTyyp.SISEPÕLEMISMOOTORIGA, MootoriTyyp.HYBRIID], CO2Tyyp.WLTP),
    ("Toyota", "Yaris", (2011, 2024), (85, 120), (1000, 1200), (1000, 1500), (51, 92), [MootoriTyyp.SISEPÕLEMISMOOTORIGA, MootoriTyyp.HYBRIID], CO2Tyyp.WLTP),
    
    # Volkswagen
    ("Volkswagen", "Passat", (2010, 2023), (109, 155), (1450, 1750), (1400, 2000), (88, 140), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    ("Volkswagen", "Golf", (2012, 2024), (95, 135), (1200, 1450), (1000, 2000), (63, 110), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    ("Volkswagen", "Tiguan", (2016, 2024), (139, 185), (1600, 1950), (1400, 2000), (110, 150), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    ("Volkswagen", "ID.4", (2021, 2024), (0, 0), (2100, 2300), (0, 0), (125, 150), [MootoriTyyp.ELEKTRI], CO2Tyyp.WLTP),
    
    # BMW
    ("BMW", "320d", (2012, 2023), (108, 145), (1500, 1700), (1995, 1995), (140, 190), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    ("BMW", "530d", (2017, 2024), (127, 155), (1750, 1950), (2993, 2993), (195, 210), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    ("BMW", "X3", (2017, 2024), (139, 178), (1850, 2150), (1995, 2993), (140, 210), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    ("BMW", "i3", (2013, 2022), (0, 0), (1300, 1400), (0, 0), (125, 135), [MootoriTyyp.ELEKTRI], CO2Tyyp.WLTP),
    
    # Mercedes-Benz
    ("Mercedes-Benz", "E 220", (2016, 2024), (118, 150), (1700, 1950), (1950, 1950), (143, 194), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    ("Mercedes-Benz", "C 200", (2014, 2024), (119, 148), (1500, 1750), (1497, 1991), (115, 150), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    ("Mercedes-Benz", "GLC", (2019, 2024), (139, 175), (1850, 2150), (1950, 2987), (145, 190), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    
    # Audi
    ("Audi", "A4", (2015, 2024), (112, 152), (1450, 1700), (1395, 1984), (110, 140), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    ("Audi", "A6", (2018, 2024), (127, 165), (1700, 1950), (1968, 2995), (140, 210), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    ("Audi", "Q5", (2017, 2024), (139, 180), (1800, 2100), (1968, 2995), (140, 210), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    ("Audi", "e-tron", (2019, 2024), (0, 0), (2490, 2650), (0, 0), (230, 300), [MootoriTyyp.ELEKTRI], CO2Tyyp.WLTP),
    
    # Škoda
    ("Škoda", "Octavia", (2013, 2024), (102, 145), (1300, 1550), (1197, 1968), (81, 110), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    ("Škoda", "Superb", (2015, 2024), (115, 158), (1500, 1800), (1395, 1984), (110, 140), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    ("Škoda", "Kodiaq", (2017, 2024), (139, 175), (1700, 2000), (1395, 1984), (110, 140), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    
    # Volvo
    ("Volvo", "V60", (2018, 2024), (119, 155), (1650, 1900), (1477, 1969), (110, 145), [MootoriTyyp.SISEPÕLEMISMOOTORIGA, MootoriTyyp.HYBRIID], CO2Tyyp.WLTP),
    ("Volvo", "XC60", (2017, 2024), (135, 185), (1850, 2200), (1477, 1969), (140, 183), [MootoriTyyp.SISEPÕLEMISMOOTORIGA, MootoriTyyp.HYBRIID], CO2Tyyp.WLTP),
    ("Volvo", "XC90", (2015, 2024), (145, 220), (2050, 2400), (1969, 1969), (165, 225), [MootoriTyyp.SISEPÕLEMISMOOTORIGA, MootoriTyyp.HYBRIID], CO2Tyyp.WLTP),
    
    # Nissan
    ("Nissan", "Qashqai", (2014, 2024), (119, 155), (1400, 1650), (1197, 1598), (85, 103), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    ("Nissan", "Leaf", (2018, 2024), (0, 0), (1580, 1730), (0, 0), (110, 160), [MootoriTyyp.ELEKTRI], CO2Tyyp.WLTP),
    ("Nissan", "X-Trail", (2014, 2024), (127, 170), (1600, 1900), (1598, 1997), (110, 130), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    
    # Ford
    ("Ford", "Focus", (2011, 2024), (98, 135), (1250, 1500), (998, 1499), (74, 92), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    ("Ford", "Mondeo", (2014, 2022), (109, 148), (1500, 1750), (1499, 1997), (110, 132), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    ("Ford", "Kuga", (2016, 2024), (125, 165), (1600, 1900), (1499, 1997), (110, 140), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    
    # Honda
    ("Honda", "Civic", (2012, 2024), (99, 135), (1250, 1500), (998, 1498), (95, 110), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    ("Honda", "CR-V", (2017, 2024), (127, 170), (1600, 1900), (1498, 1993), (120, 142), [MootoriTyyp.SISEPÕLEMISMOOTORIGA, MootoriTyyp.HYBRIID], CO2Tyyp.WLTP),
    
    # Mazda
    ("Mazda", "3", (2013, 2024), (104, 138), (1250, 1450), (1496, 1998), (66, 90), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    ("Mazda", "CX-5", (2017, 2024), (127, 165), (1600, 1850), (1998, 2488), (121, 143), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
    ("Mazda", "6", (2012, 2024), (108, 145), (1450, 1700), (1998, 2488), (107, 143), [MootoriTyyp.SISEPÕLEMISMOOTORIGA], CO2Tyyp.WLTP),
]

def generate_random_car():
    """Generate a random car from Estonian database with realistic specs."""
    mark, mudel, year_range, co2_range, mass_range, engine_range, power_range, fuel_types, co2_type = random.choice(ESTONIAN_CARS)
    
    year = random.randint(year_range[0], year_range[1])
    vanus = 2025 - year
    
    mootor_tyyp = random.choice(fuel_types)
    
    # Generate specs within realistic ranges
    if mootor_tyyp == MootoriTyyp.ELEKTRI:
        co2 = 0
        maht = 0
    else:
        co2 = random.randint(co2_range[0], co2_range[1])
        maht = random.randint(engine_range[0], engine_range[1])
    
    mass = random.randint(mass_range[0], mass_range[1])
    voimsus = random.randint(power_range[0], power_range[1])
    
    # Calculate taxes using Estonian formulas
    aastamaks = arvuta_aastamaks(vanus, AutoTyyp.SOIDUAUTO, mootor_tyyp, co2_type, co2, mass, maht, voimsus)
    registreerimismaks = arvuta_registreerimismaks(vanus, AutoTyyp.SOIDUAUTO, mootor_tyyp, co2_type, co2, mass, maht, voimsus)
    
    # Generate random registration date
    month = random.randint(1, 12)
    day = random.randint(1, 28)
    
    return {
        "mark": mark,
        "mudel": mudel,
        "esmane_reg": f"{day:02d}.{month:02d}.{year}",
        "mootori_voimsus": voimsus,
        "mootori_maht": maht,
        "kytuse_tyyp": mootor_tyyp.value,
        "taismass": mass,
        "kere_nimetus": "Sedaan" if "Sedan" not in mudel else "Sedaan",
        "co2": co2,
        "co2_tyyp": co2_type.value,
        "aastamaks": round(aastamaks, 2),
        "registreerimistasu": round(registreerimismaks, 2)
    }

def generate_distinct_cars(count):
    """Generate cars with noticeably different tax amounts."""
    cars = []
    attempts = 0
    max_attempts = 100
    
    while len(cars) < count and attempts < max_attempts:
        car = generate_random_car()
        tax_total = car["aastamaks"] + car["registreerimistasu"]
        
        # Ensure at least 150€ difference
        is_distinct = all(abs(tax_total - (c["aastamaks"] + c["registreerimistasu"])) >= 150 for c in cars)
        
        if is_distinct or len(cars) == 0:
            cars.append(car)
        
        attempts += 1
    
    # Fill remaining slots if needed
    while len(cars) < count:
        cars.append(generate_random_car())
    
    return cars

@app.route('/')
def index():
    """Serve the main game page."""
    return send_from_directory('.', 'game.html')

@app.route('/data.php', methods=['GET'])
def get_game_data():
    """Generate game data with specified number of car options."""
    try:
        count = int(request.args.get('count', 3))
        count = max(2, min(4, count))
    except ValueError:
        count = 3
    
    cars = generate_distinct_cars(count)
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
    """Serve static files."""
    return send_from_directory('.', path)

if __name__ == '__main__':
    print("=" * 60)
    print("🚗 Automaksu mäng - Eesti maksusüsteemiga")
    print("=" * 50)
    print("Ava brauseris: http://127.0.0.1:5000")
    print("Sulgemiseks vajuta Ctrl+C")
    print("=" * 50)
    app.run(debug=True, port=5000, host='127.0.0.1')