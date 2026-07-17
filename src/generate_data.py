"""
Générateur de données de télémétrie d'une flotte IoT (format CSV).

Produit deux fichiers dans data/ :
- fleet.csv     : référentiel du parc (device_id, modèle, site)
- telemetry.csv : trames horaires sur 14 jours (batterie, RSSI, latence, statut)

Chaque trame attendue mais non reçue est absente du fichier : c'est ce qui
permet ensuite de calculer un taux de messages perdus réaliste.

Usage :
    python src/generate_data.py
"""

import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
N_DEVICES = 150
DAYS = 14

MODELS = {
    "TRK-100": {"loss": 0.03, "latency_ms": 800},
    "TRK-200": {"loss": 0.01, "latency_ms": 500},
    "ENV-50": {"loss": 0.08, "latency_ms": 1500},  # modèle moins fiable
}
SITES = ["Montpellier", "Lyon", "Nantes", "Lille", "Bordeaux"]


def main() -> None:
    random.seed(42)  # résultats reproductibles
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    fleet = []
    for i in range(1, N_DEVICES + 1):
        model = random.choices(list(MODELS), weights=[0.45, 0.35, 0.20])[0]
        fleet.append({"device_id": f"DEV-{i:04d}", "model": model, "site": random.choice(SITES)})
    pd.DataFrame(fleet).to_csv(DATA_DIR / "fleet.csv", index=False)

    rows = []
    start = datetime.now() - timedelta(days=DAYS)
    for device in fleet:
        cfg = MODELS[device["model"]]
        battery = random.uniform(60, 100)
        for h in range(DAYS * 24):
            ts = start + timedelta(hours=h)
            # Trame perdue : elle n'apparaît pas dans le fichier
            if random.random() < cfg["loss"]:
                continue
            battery = max(0, battery - random.uniform(0.005, 0.02))
            rows.append(
                {
                    "device_id": device["device_id"],
                    "ts": ts.strftime("%Y-%m-%d %H:%M:%S"),
                    "battery_pct": round(battery, 2),
                    "rssi_dbm": round(random.uniform(-100, -60), 1),
                    "latency_ms": max(50, round(random.gauss(cfg["latency_ms"], 250))),
                    "status": "DEGRADED" if battery < 12 else "OK",
                }
            )

    pd.DataFrame(rows).to_csv(DATA_DIR / "telemetry.csv", index=False)
    print(f"{N_DEVICES} objets, {len(rows)} trames sur {DAYS} jours -> {DATA_DIR}")


if __name__ == "__main__":
    main()
