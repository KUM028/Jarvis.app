import os
import shutil
import subprocess

# Prilagodi putanju do tvog glavnog Jarvis projekta ako je drugačija
jarvis_projekat = os.path.expanduser("~/jarvis-app")
izvorni_fajl = "/storage/emulated/0/Download/planer.html"
ciljni_folder = os.path.join(jarvis_projekat, "alati")
ciljni_fajl = os.path.join(ciljni_folder, "planer.html")

print("[JARVIS] Pokrećem proces ažuriranja planera, šefe...")

if not os.path.exists(izvorni_fajl):
    print(f"[GREŠKA] Šefe, nisam našao planer.html u Downloads folderu: {izvorni_fajl}")
    exit(1)

if not os.path.exists(ciljni_folder):
    os.makedirs(ciljni_folder)

shutil.copy(izvorni_fajl, ciljni_fajl)
print(f"[JARVIS] Uspešno preuzet planer iz Downloads-a i smešten u {ciljni_fajl}")

try:
    print("[JARVIS] Prelazim u radni direktorijum projekta i šaljem na GitHub...")
    os.chdir(jarvis_projekat)
    
    subprocess.run(["git", "add", "alati/planer.html"], check=True)
    subprocess.run(["git", "commit", "-m", "Automatsko ažuriranje J.A.R.V.I.S. planera"], check=True)
    subprocess.run(["git", "push"], check=True)
    
    print("[JARVIS] Sistem je uspešno sinhronizovan sa GitHub-om, šefe!")
except Exception as e:
    print(f"[UPOZORENjE] Fajl je ubačen, ali git nije prošao: {e}")
