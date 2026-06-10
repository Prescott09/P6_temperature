# P6 — Plateforme de contrôle en température à faible coût
## Mesure par fibre optique — Interféromètre de Sagnac
**ECE Paris — MSc — Juin 2026**

---

## Description
Conception et développement d'une plateforme low-cost de contrôle thermique 
(20–80°C, précision ±0,5°C) pour la calibration de capteurs à fibre optique 
basés sur l'interféromètre de Sagnac à fibres à maintien de polarisation (FMP).

## Spécifications
| Paramètre | Valeur |
|---|---|
| Plage de température | 20 – 80 °C |
| Précision | ±0,5°C (σ < 0,5°C) |
| Temps de réponse | < 5 min / 10°C |
| Budget | < 300€ |
| Microcontrôleur | Arduino Mega 2560 |
| Capteur principal | PT100 + MAX31865 (SPI) |
| Capteur secondaire | DS18B20 (1-Wire) |
| Actionneur | Tapis chauffant 100W/24V + SSR 25A |

## Coefficients PID validés
| Paramètre | Valeur | Méthode |
|---|---|---|
| Kp | 2.0 | Simulation Python |
| Ki | 0.05 | Simulation Python |
| Kd | 15.0 | Simulation Python |
| σ simulé | 0.0879°C | Jupyter Notebook |

## Résultats validation thermique
| Consigne | T moyenne | σ | Validé |
|---|---|---|---|
| 20°C | 20.0°C | 0.0000°C | ✓ |
| 30°C | 30.0°C | 0.0008°C | ✓ |
| 40°C | 40.0°C | 0.0016°C | ✓ |
| 50°C | 50.0°C | 0.0015°C | ✓ |
| 70°C | 70.0°C | 0.0006°C | ✓ |

## Structure du repo
## Installation
```bash
# Cloner le repo
git clone https://github.com/TON_USERNAME/P6_temperature.git

# Créer l'environnement virtuel
python -m venv venv_pid
venv_pid\Scripts\activate  # Windows

# Installer les dépendances
pip install numpy scipy matplotlib pandas pyserial jupyterlab

# Lancer l'interface Python
cd python
python interface_pid.py
```

## Équipe
- Brenda AGHOUKENG — Chef de projet
- Godefroy MBOUGNI — Électronique
- Michel TONGOUE — Firmware
- Prescott ADEGONONOUMEDEM — Mécanique
- Mélodie AKA — Validation

## Encadrant
Mohamed AAZI — ECE Paris — Domaine Photonique

## Licence
Open-source — MIT License