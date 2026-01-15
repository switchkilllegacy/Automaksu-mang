# 🚗 Automaksu Äraarvamise Mäng

Interaktiivne ja hariv veebimäng, mis paneb proovile sinu teadmised ja intuitsiooni uue automaksu osas. Mängija näeb etteantud aastamaksu ja registreerimistasu summat ning peab valikvastuste seast leidma õige auto.

## 🌟 Funktsionaalsus

* **3 Raskusastet:**
    * 🙂 **Lihtne:** Vali 2 auto vahel.
    * 🤔 **Keskmine:** Vali 3 auto vahel.
    * 🤯 **Raske:** Vali 4 auto vahel.
* **Dünaamiline andmete genereerimine:** Autod ja nende tehnilised näitajad (CO2, mass, võimsus) genereeritakse Pythonis juhuslikult, tagades, et iga mängukord on unikaalne.
* **Reaalajas tagasiside:** Kohene info õige/vale vastuse kohta koos detailse maksuinfoga kõigi valikus olnud autode kohta.
* **Punktisüsteem:** Jooksev skooriarvestus, mis salvestub brauserisse.
* **Responsive disain:** Mäng töötab mugavalt nii arvutis kui ka nutitelefonis.

## 🛠 Tehnoloogiad

Projekt on ehitatud lihtsa ja puhta arhitektuuriga:

* **Backend:** Python 3 + Flask (server ja loogika)
* **Frontend:** HTML5, CSS3, Vanilla JavaScript (DOM manipulatsioon ja AJAX päringud)
* **Andmevahetus:** JSON API (`/data.php` endpoint)

## 🚀 Paigaldus ja käivitamine

Järgi neid samme, et mäng oma arvutis tööle saada:

1.  **Klooni repositoorium:**
    ```bash
    git clone [https://github.com/SINU-KASUTAJA/repo-nimi.git](https://github.com/SINU-KASUTAJA/repo-nimi.git)
    cd repo-nimi
    ```

2.  **Paigalda vajalikud teegid:**
    Projekt vajab vaid Flaski.
    ```bash
    pip install Flask
    ```

3.  **Käivita server:**
    ```bash
    python start_game.py
    ```

4.  **Ava mäng:**
    Mine oma veebibrauseris aadressile: `http://127.0.0.1:5000`

## 📂 Failide struktuur

* `start_game.py` - Flask veebiserver ja loogika autode/maksude genereerimiseks.
* `game.html` - Mängu peamine vaade ja struktuur.
* `game.js` - Frontend loogika: suhtlus serveriga, punktiarvestus, kasutajaliidese uuendamine.
* `styles.css` - Kujundus ja animatsioonid.
* `analytics.js` - Google Analyticsi seadistus (valikuline).

## 📝 Märkused

* *Mängus kasutatavad maksuarvutused on simulatsioonid ja põhinevad lihtsustatud valemitel, et pakkuda ligikaudset ettekujutust maksude suurusjärgust.*

---
Loodud õppe- ja meelelahutuslikul eesmärgil. Head mängimist!
