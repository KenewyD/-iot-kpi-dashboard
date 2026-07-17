"""
Dashboard de KPIs d'une flotte IoT.

Calcule les indicateurs de performance et de qualité du parc à partir
des télémétries, puis génère les graphiques du tableau de bord (PNG)
et une synthèse Markdown.

KPIs calculés :
- Taux de disponibilité quotidien du parc (% d'objets ayant émis dans la journée)
- Taux de messages perdus, global et par modèle de capteur
- Latence de remontée des trames (médiane et P95)
- Distribution des niveaux de batterie
- Nombre d'objets actifs par jour

Usage :
    python src/compute_kpis.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
DATA_DIR = BASE / "data"
CHARTS_DIR = BASE / "charts"

EXPECTED_MSG_PER_DAY = 24  # une trame par heure attendue

plt.rcParams.update({"figure.autolayout": True, "axes.grid": True, "grid.alpha": 0.3})


def load() -> tuple[pd.DataFrame, pd.DataFrame]:
    fleet = pd.read_csv(DATA_DIR / "fleet.csv")
    tel = pd.read_csv(DATA_DIR / "telemetry.csv", parse_dates=["ts"])
    tel["date"] = tel["ts"].dt.date
    # On exclut la première et la dernière journée (incomplètes) pour ne pas
    # biaiser les taux calculés sur une base de 24 trames attendues par jour.
    dates = sorted(tel["date"].unique())
    tel = tel[tel["date"].isin(dates[1:-1])]
    return fleet, tel


def kpi_availability(fleet: pd.DataFrame, tel: pd.DataFrame) -> pd.Series:
    """% d'objets du parc ayant émis au moins une trame chaque jour."""
    active = tel.groupby("date")["device_id"].nunique()
    return (100 * active / len(fleet)).round(1)


def kpi_message_loss(fleet: pd.DataFrame, tel: pd.DataFrame) -> pd.Series:
    """Taux de messages perdus par modèle : 1 - (trames reçues / trames attendues)."""
    days = tel["date"].nunique()
    received = tel.merge(fleet, on="device_id").groupby("model").size()
    expected = fleet["model"].value_counts() * days * EXPECTED_MSG_PER_DAY
    return (100 * (1 - received / expected)).round(2)


def kpi_latency(tel: pd.DataFrame) -> pd.DataFrame:
    """Latence quotidienne de remontée des trames : médiane et 95e percentile."""
    return tel.groupby("date")["latency_ms"].agg(
        mediane="median", p95=lambda s: s.quantile(0.95)
    )


def make_charts(fleet: pd.DataFrame, tel: pd.DataFrame) -> dict:
    CHARTS_DIR.mkdir(exist_ok=True)

    # 1. Disponibilité quotidienne du parc
    dispo = kpi_availability(fleet, tel)
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(dispo.index, dispo.values, marker="o", color="#2a7de1")
    ax.axhline(95, color="red", linestyle="--", linewidth=1, label="Objectif 95 %")
    ax.set_title("Disponibilité quotidienne du parc (%)")
    ax.set_ylabel("% d'objets actifs")
    ax.legend()
    fig.autofmt_xdate()
    fig.savefig(CHARTS_DIR / "disponibilite.png", dpi=120)
    plt.close(fig)

    # 2. Taux de messages perdus par modèle
    loss = kpi_message_loss(fleet, tel)
    fig, ax = plt.subplots(figsize=(7, 4))
    colors = ["#d9534f" if v > 5 else "#5cb85c" for v in loss.values]
    ax.bar(loss.index, loss.values, color=colors)
    ax.axhline(5, color="red", linestyle="--", linewidth=1, label="Seuil qualité 5 %")
    ax.set_title("Taux de messages perdus par modèle (%)")
    ax.set_ylabel("% de trames perdues")
    ax.legend()
    fig.savefig(CHARTS_DIR / "messages_perdus.png", dpi=120)
    plt.close(fig)

    # 3. Latence de remontée (médiane / P95)
    lat = kpi_latency(tel)
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(lat.index, lat["mediane"], marker="o", label="Médiane", color="#2a7de1")
    ax.plot(lat.index, lat["p95"], marker="s", label="P95", color="#f0ad4e")
    ax.set_title("Latence de remontée des trames (ms)")
    ax.set_ylabel("ms")
    ax.legend()
    fig.autofmt_xdate()
    fig.savefig(CHARTS_DIR / "latence.png", dpi=120)
    plt.close(fig)

    # 4. Distribution des niveaux de batterie (dernière trame de chaque objet)
    last = tel.sort_values("ts").groupby("device_id").tail(1)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(last["battery_pct"], bins=20, color="#5bc0de", edgecolor="white")
    ax.axvline(15, color="red", linestyle="--", linewidth=1, label="Seuil d'alerte 15 %")
    ax.set_title("Distribution des niveaux de batterie du parc")
    ax.set_xlabel("Batterie (%)")
    ax.set_ylabel("Nombre d'objets")
    ax.legend()
    fig.savefig(CHARTS_DIR / "batteries.png", dpi=120)
    plt.close(fig)

    return {
        "dispo_moy": round(dispo.mean(), 1),
        "loss_global": round(
            100 * (1 - len(tel) / (len(fleet) * tel["date"].nunique() * EXPECTED_MSG_PER_DAY)), 2
        ),
        "latence_med": int(tel["latency_ms"].median()),
        "batt_sous_seuil": int((last["battery_pct"] < 15).sum()),
    }


def main() -> None:
    fleet, tel = load()
    kpis = make_charts(fleet, tel)

    synthese = (
        f"## Synthèse des KPIs ({tel['date'].nunique()} jours, {len(fleet)} objets)\n\n"
        f"| KPI | Valeur |\n|---|---|\n"
        f"| Disponibilité moyenne du parc | {kpis['dispo_moy']} % |\n"
        f"| Taux global de messages perdus | {kpis['loss_global']} % |\n"
        f"| Latence médiane | {kpis['latence_med']} ms |\n"
        f"| Objets sous 15 % de batterie | {kpis['batt_sous_seuil']} |\n"
    )
    (BASE / "reports_synthese.md").write_text(synthese, encoding="utf-8")
    print(synthese)
    print(f"Graphiques générés dans {CHARTS_DIR}")


if __name__ == "__main__":
    main()
