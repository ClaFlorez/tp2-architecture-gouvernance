# TP2 · Architecture et gouvernance

Portail Boréale de suivi des demandes de service. Laura et Hugo ouvrent et suivent leurs demandes, Marc traite les demandes affectées, Claudia supervise l’affectation et la clôture. Le cœur Python est indépendant de FastAPI, de React et de la persistance.

## Démarrer sur Windows

Depuis la racine du projet, avec Python 3.12 et Node.js 24 installés, dans PowerShell :

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd ci --prefix frontend
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe -m portail
```

Ouvrir [le portail local](http://127.0.0.1:8000). Sélectionner Laura, Hugo, Marc ou Claudia, puis saisir `demo-tp2`. Les comptes et les données sont fictifs. Le serveur de démonstration écoute sur la boucle locale et conserve les données pendant la vie du processus.

Pour provoquer une seule panne de sauvegarde, démarrer le serveur avec `--fail-once`. La seconde tentative du formulaire réutilise la clé si les champs restent identiques. `--port 8001` permet de lancer une seconde instance indépendante.

## Livrables

| Livrable | Fichier ou dossier |
| --- | --- |
| 1. Fiche de conception | [Fiche de conception PDF](docs/TP2-Fiche-de-conception.pdf) |
| Diagrammes et tableaux | [Planches à tracer à la main](docs/TP2-Planches-a-tracer.pdf) |
| 2. Contrats | [Contrat HTTP](docs/CONTRATS.md) |
| 3. Implémentation | [Backend et cœur applicatif](portail), [interface React](frontend/src) |
| 4. Vérification | [Matrice et vérifications](docs/VERIFICATION.md), [tests Python](tests), [test navigateur](frontend/tests) |
| 5. Décision | [ADR 001](docs/ADR-001.md) |
| 6. Présentation | [Démonstration en classe et changement en direct](docs/DEMONSTRATION.md) |
| 7. Versionnement et pipeline | [Workflow GitHub Actions](.github/workflows/ci.yml), [résultats locaux](docs/RESULTATS-CI.txt) |

Les documents complémentaires restent disponibles : [sécurité](docs/SECURITE.md), [CI/CD](docs/PIPELINE_ET_DEPLOIEMENT.md), [sécurité des workflows](docs/SECURITE_PIPELINE.md) et [collaboration](docs/COLLABORATION_ET_CONTROLES.md). Ils présentent des exigences et des propositions de gouvernance ; ils ne prouvent pas que ces protections ou le déploiement sont configurés. Pour le comportement livré, consulter les contrats, les tests et la fiche de conception. Les anciens exercices de planification, de rôles et de permissions ainsi que leurs croquis restent consultables dans l’historique Git.

## Répéter les contrôles de la CI

Après installation, remplacer `python` par `.\.venv\Scripts\python.exe` sous Windows ou `.venv/bin/python` sous Linux/macOS si l’environnement virtuel est inactif. Sous PowerShell, `npm.cmd` et `npx.cmd` évitent de dépendre de la stratégie d’exécution des scripts PowerShell.

```text
python -m ruff format --check portail tests
npm --prefix frontend run format
python -m ruff check portail tests
npm --prefix frontend run lint
npm --prefix frontend audit --audit-level=high
python -m unittest discover -s tests -v
python -m compileall -q portail tests
npm --prefix frontend run build
cd frontend
npx --no-install playwright install chromium
npm test
```

Activer l’environnement virtuel avant `npm test`, ou définir `TP2_PYTHON` avec le chemin absolu de son exécutable. Sous Linux CI, Playwright installe aussi ses bibliothèques système via `--with-deps`. Un Chromium déjà installé peut être sélectionné avec `CHROMIUM_PATH`.
