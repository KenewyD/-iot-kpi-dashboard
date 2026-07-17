# 📊 IoT KPI Dashboard — Indicateurs de performance d'une flotte connectée

Calcul et visualisation des **indicateurs de performance et de qualité** d'un parc IoT : disponibilité, taux de messages perdus, latence de remontée et santé des batteries.

> Projet personnel : construire les KPIs de référence d'un parc d'objets connectés et les rendre lisibles pour des équipes support et R&D.

## 🎯 KPIs calculés

| KPI | Définition | Pourquoi il compte |
|---|---|---|
| **Disponibilité du parc** | % d'objets ayant émis au moins une trame dans la journée | Mesure la santé globale de la flotte |
| **Taux de messages perdus** | 1 − (trames reçues / trames attendues), par modèle | Révèle les modèles de capteurs défaillants |
| **Latence de remontée** | Médiane et P95 quotidiennes (ms) | La P95 capte les dégradations que la moyenne masque |
| **Batteries** | Distribution des niveaux + objets sous le seuil de 15 % | Anticipe les interventions terrain |

## 📈 Le dashboard

### Disponibilité quotidienne du parc
![Disponibilité](charts/disponibilite.png)

### Taux de messages perdus par modèle
![Messages perdus](charts/messages_perdus.png)

➡️ *Lecture : le modèle ENV-50 dépasse le seuil qualité de 5 % — c'est le candidat idéal pour une campagne d'investigation ciblée.*

### Latence de remontée des trames
![Latence](charts/latence.png)

### Distribution des batteries
![Batteries](charts/batteries.png)

## 🔍 Choix méthodologiques

- **Journées incomplètes exclues** : la première et la dernière journée de la période sont écartées pour ne pas biaiser les taux calculés sur une base de 24 trames attendues/jour.
- **P95 plutôt que moyenne** pour la latence : la moyenne masque les pics, le 95e percentile reflète l'expérience réelle des cas dégradés.
- **Seuils explicites** (disponibilité 95 %, perte 5 %, batterie 15 %) matérialisés sur chaque graphique : un KPI sans seuil de référence ne permet pas de décider.

## 🚀 Lancer le projet

```bash
pip install -r requirements.txt

# 1. Générer les données de télémétrie (150 objets, 14 jours)
python src/generate_data.py

# 2. Calculer les KPIs et produire les graphiques
python src/compute_kpis.py
```

## 🛠️ Stack technique

- **Python** : Pandas, NumPy, Matplotlib
- **Données** : CSV (transposable vers PostgreSQL/BigQuery sans changer la logique)

## 🔗 Projets liés

- [iot-fleet-monitoring](https://github.com/KenewyD/iot-fleet-monitoring) — supervision quotidienne et météo du parc

## 👤 Auteur

**Kenewy Diallo** — Data Analyst spécialisée IoT & supervision de parcs connectés
Master 2 Statistiques & Sciences des Données, Université de Montpellier
