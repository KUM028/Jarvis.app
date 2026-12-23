import os
import json
from datetime import datetime

# 1. Kreiranje HTML alata sa trajnim čuvanjem (localStorage)
html_sadrzaj = """<!DOCTYPE html>
<html lang="sr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>J.A.R.V.I.S. Dnevni Planer</title>
    <style>
        body {
            background-color: #121212;
            color: #d4af37;
            font-family: sans-serif;
            padding: 20px;
            margin: 0;
            display: flex;
            flex-direction: column;
            align-items: center;
        }
        h2 {
            border-bottom: 2px solid #d4af37;
            padding-bottom: 5px;
            width: 100%;
            max-width: 400px;
            text-align: center;
            font-size: 1.2rem;
        }
        .container {
            background-color: #1e1e1e;
            padding: 20px;
            border-radius: 15px;
            box-shadow: 0 4px 20px rgba(212, 175, 55, 0.2);
            width: 100%;
            max-width: 400px;
            box-sizing: border-box;
            margin-bottom: 20px;
        }
        input, button {
            width: 100%;
            padding: 12px;
            margin-top: 10px;
            background-color: #2a2a2a;
            color: #d4af37;
            border: 1px solid #d4af37;
            border-radius: 8px;
            font-size: 1rem;
            box-sizing: border-box;
        }
        input::placeholder {
            color: #8c7832;
        }
        button {
            background-color: #d4af37;
            color: #121212;
            font-weight: bold;
            cursor: pointer;
        }
        button:active {
            background-color: #b38f27;
        }
        #statusMsg {
            font-size: 0.85rem;
            margin-top: 8px;
            text-align: center;
            min-height: 20px;
        }
        ul {
            list-style: none;
            padding: 0;
            margin: 0;
        }
        li {
            background: #2a2a2a;
            margin-top: 8px;
            padding: 10px;
            border-radius: 6px;
            border-left: 4px solid #d4af37;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .task-info {
            font-size: 0.85rem;
        }
        .delete-btn {
            background: #331111;
            color: #ff5555;
            border: 1px solid #ff5555;
            padding: 5px 10px;
            width: auto;
            font-size: 0.8rem;
        }
    </style>
</head>
<body>

    <div class="container">
        <h2>JARVIS Planer</h2>
        <input type="text" id="taskText" placeholder="Šta imaš da uradiš, šefe?">
        <input type="text" id="taskDate" placeholder="Datum (npr. 2026-12-22)">
        <input type="text" id="taskTime" placeholder="Vreme (npr. 14:00)">
        <button type="button" onclick="dodajObavezu()">Sačuvaj Obavezu</button>
        <div id="statusMsg"></div>
    </div>

    <div class="container">
        <h2>Sve Obaveze</h2>
        <ul id="taskList"></ul>
    </div>

<script>
    var planovi = [];

    function ucitajPlaner() {
        try {
            var sacuvano = localStorage.getItem('jarvis_planer');
            if (sacuvano) {
                planovi = JSON.parse(sacuvano);
            }
        } catch (e) {
            console.log("Greška pri čitanju planera:", e);
        }
    }

    function snimiPlaner() {
        try {
            localStorage.setItem('jarvis_planer', JSON.stringify(planovi));
        } catch (e) {
            console.log("Greška pri čuvanju planera:", e);
        }
    }

    function prikaziStatus(tekst, boja) {
        var status = document.getElementById('statusMsg');
        if (status) {
            status.style.color = boja || '#d4af37';
            status.innerText = tekst;
            setTimeout(function() { status.innerText = ''; }, 3000);
        }
    }

    function prikaziListu() {
        var list = document.getElementById('taskList');
        if (!list) return;
        list.innerHTML = '';
        
        if (planovi.length === 0) {
            list.innerHTML = '<li style="justify-content:center;color:#888;">Nema sačuvanih obaveza</li>';
            return;
        }

        planovi.forEach(function(item, index) {
            list.innerHTML += '<li>' +
                '<span class="task-info"><b>' + item.date + ' u ' + item.time + '</b><br>' + item.text + '</span>' +
                '<button type="button" class="delete-btn" onclick="obrisiObavezu(' + index + ')">X</button>' +
            '</li>';
        });
    }

    function dodajObavezu() {
        var textElem = document.getElementById('taskText');
        var dateElem = document.getElementById('taskDate');
        var timeElem = document.getElementById('taskTime');

        var text = textElem.value.trim();
        var date = dateElem.value.trim();
        var time = timeElem.value.trim();

        if (!text || !date || !time) {
            prikaziStatus("Popuni sva polja, šefe!", "#ff5555");
            return;
        }

        planovi.push({
            text: text,
            date: date,
            time: time
        });

        snimiPlaner();
        prikaziListu();

        textElem.value = '';
        dateElem.value = '';
        timeElem.value = '';

        prikaziStatus("Obaveza uspešno sačuvana, šefe!", "#d4af37");
    }

    function obrisiObavezu(index) {
        planovi.splice(index, 1);
        snimiPlaner();
        prikaziListu();
        prikaziStatus("Obaveza obrisana.", "#ffaa00");
    }

    window.addEventListener('beforeunload', snimiPlaner);
    window.addEventListener('pagehide', snimiPlaner);

    ucitajPlaner();
    prikaziListu();
</script>

</body>
</html>
"""

# Upis u planer.html
with open("planer.html", "w", encoding="utf-8") as f:
    f.write(html_sadrzaj)

print("[JARVIS] Fajl planer.html je uspešno kreiran u projektu!")
