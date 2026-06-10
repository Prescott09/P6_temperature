# ============================================
# INTERFACE PYTHON — Plateforme thermique P6
# Connexion Wokwi via RFC2217 TCP (port 4000)
# ============================================

import serial
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from collections import deque
from datetime import datetime
import csv

# --- Données ---
MAXPTS   = 200
times    = deque(maxlen=MAXPTS)
t_pt100  = deque(maxlen=MAXPTS)
t_ds18   = deque(maxlen=MAXPTS)
setpoint = deque(maxlen=MAXPTS)
pwm_vals = deque(maxlen=MAXPTS)
alarmes  = deque(maxlen=MAXPTS)

# --- Fichier CSV ---
timestamp_fichier = datetime.now().strftime("%Y%m%d_%H%M%S")
nom_csv = f"mesures_{timestamp_fichier}.csv"
csvfile = open(nom_csv, "w", newline="")
writer  = csv.writer(csvfile)
writer.writerow(["timestamp_ms","T_pt100","T_ds18b20","consigne","pwm","alarme"])

# --- Connexion Wokwi via RFC2217 ---
try:
    ser = serial.serial_for_url('rfc2217://localhost:4000', baudrate=9600)
    print("Connecté à Wokwi via RFC2217 port 4000")
except Exception as e:
    print(f"Erreur connexion : {e}")
    print("Vérifie que la simulation Wokwi est bien lancée dans VS Code !")
    exit()

# --- Figure matplotlib ---
fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(12, 8))
fig.suptitle("Interface PID — Plateforme thermique P6", fontsize=13)

def update(_):
    while ser.in_waiting:
        try:
            line = ser.readline().decode("utf-8", errors="ignore").strip()
            parts = line.split(",")
            if len(parts) == 6:
                t_ms = float(parts[0])
                T1   = float(parts[1])
                T2   = float(parts[2])
                sp   = float(parts[3])
                pwm  = float(parts[4])
                alm  = int(parts[5])
                times.append(t_ms / 1000)
                t_pt100.append(T1)
                t_ds18.append(T2)
                setpoint.append(sp)
                pwm_vals.append(pwm)
                alarmes.append(alm)
                writer.writerow([t_ms, T1, T2, sp, pwm, alm])
        except:
            pass

    if len(times) < 2:
        return

    t = list(times)

    # Graphe 1 : Températures
    ax1.clear()
    ax1.plot(t, list(t_pt100), color="#E8593C", linewidth=2, label="T PT100 (°C)")
    ax1.plot(t, list(t_ds18),  color="#3B8BD4", linewidth=1.5, linestyle="--", label="T DS18B20 (°C)")
    ax1.plot(t, list(setpoint),color="gray",    linewidth=1.5, linestyle=":", label="Consigne (°C)")
    ax1.axhline(75, color="red", linewidth=0.8, linestyle="--", label="Alarme 75°C")
    ax1.set_ylabel("Température (°C)")
    ax1.legend(loc="upper left", fontsize=9)
    ax1.grid(alpha=0.3)
    ax1.set_title(f"T={t_pt100[-1]:.1f}°C | Consigne={setpoint[-1]:.0f}°C | Alarme={'OUI' if alarmes[-1] else 'NON'}")

    # Graphe 2 : PWM
    ax2.clear()
    ax2.plot(t, list(pwm_vals), color="#EF9F27", linewidth=1.5)
    ax2.fill_between(t, list(pwm_vals), alpha=0.3, color="#EF9F27")
    ax2.set_ylabel("PWM (%)")
    ax2.set_ylim(-5, 105)
    ax2.grid(alpha=0.3)
    ax2.set_title(f"Commande PWM = {pwm_vals[-1]:.0f}%")

    # Graphe 3 : Alarme
    ax3.clear()
    ax3.fill_between(t, list(alarmes), color="red", alpha=0.5, label="Alarme active")
    ax3.set_ylabel("Alarme")
    ax3.set_xlabel("Temps (s)")
    ax3.set_ylim(-0.1, 1.5)
    ax3.grid(alpha=0.3)
    ax3.set_title("État alarme (0=OK, 1=ALARME)")

    plt.tight_layout(rect=[0, 0, 1, 0.96])

ani = animation.FuncAnimation(fig, update, interval=1000)

try:
    plt.show()
finally:
    csvfile.close()
    ser.close()
    print(f"\nDonnées sauvegardées : {nom_csv}")