import os
import subprocess
import pytz
from datetime import datetime
import requests
from bs4 import BeautifulSoup

belgrade_tz = pytz.timezone('Europe/Belgrade')

def prikazi_status():
    vreme = datetime.now(belgrade_tz)
    os.system('clear')
    print("=" * 50)
    print("       J.A.R.V.I.S. KOMANDNI CENTAR (v5.0 - DEV REŽIM)")
    print("=" * 50)
    print(f" Šef: Kum | Vreme: {vreme.strftime('%H:%M:%S')} | Srbija")
    print(f" Folder: {os.getcwd()}")
    print("-" * 50)

def pretrazi_internet(upit):
    print(f"\nPretražujem internet za: '{upit}'...")
    try:
        url = f"https://html.duckduckgo.com/html/?q={upit}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            rezultati = soup.find_all('a', class_='result__snippet', limit=3)
            
            if rezultati:
                print("\n--- REZULTATI PRETRAGE ---")
                for i, r in enumerate(rezultati, 1):
                    print(f"{i}. {r.get_text().strip()}")
                print("-" * 30)
            else:
                print("Nisam pronašao relevantne rezultate.")
        else:
            print(f"Greška pri konekciji: Status {response.status_code}")
    except Exception as e:
        print(f"Došlo je do greške pri pretrazi: {e}")

def kreiraj_fajl(naziv_fajla):
    print(f"\nUnesi sadržaj za fajl '{naziv_fajla}'.")
    print("Kada završiš, u novom redu ukucaj tačno reč: KRAJ")
    print("-" * 40)
    
    linije = []
    while True:
        try:
            linija = input()
            if linija.strip() == "KRAJ":
                break
            linije.append(linija + "\n")
        except EOFError:
            break
            
    try:
        with open(naziv_fajla, 'w', encoding='utf-8') as f:
            f.writelines(linije)
        print(f"\n[USPEH] Fajl '{naziv_fajla}' je uspešno sačuvan u projektu, šefe!")
    except Exception as e:
        print(f"\n[GREŠKA] Nisam uspeo da sačuvam fajl: {e}")

def izvrsi_komandu(komanda):
    if komanda.lower().startswith('search '):
        upit = komanda[7:]
        pretrazi_internet(upit)
    elif komanda.lower().startswith('make '):
        naziv_fajla = komanda[5:].strip()
        if naziv_fajla:
            kreiraj_fajl(naziv_fajla)
        else:
            print("Greška: Moraš uneti naziv fajla (npr. 'make test.js').")
    else:
        try:
            rezultat = subprocess.run(komanda, shell=True, capture_output=True, text=True)
            if rezultat.stdout:
                print(rezultat.stdout)
            if rezultat.stderr:
                print("GREŠKA:", rezultat.stderr)
        except Exception as e:
            print(f"Došlo je do greške pri izvršavanju: {e}")

def main():
    prikazi_status()
    print("Komande: 'search [pojam]', 'make [naziv_fajla]' za kreiranje fajla, 'exit' za izlaz.")
    print("-" * 50)
    
    while True:
        komanda = input("Kum@Jarvis:~$ ")
        if komanda.lower() in ['exit', 'quit']:
            print("Gašenje sistema. Vidimo se, šefe!")
            break
        elif komanda.strip() == "":
            continue
        else:
            izvrsi_komandu(komanda)

if __name__ == "__main__":
    main()
