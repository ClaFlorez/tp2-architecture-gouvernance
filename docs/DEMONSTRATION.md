# Démonstration en classe · 8 minutes

Démarrer le portail depuis la racine avec `python -m portail`. Ouvrir `http://127.0.0.1:8000`. Les quatre profils utilisent le mot de passe fictif `demo-tp2`. Pour jouer la panne, démarrer une instance indépendante avec `python -m portail --port 8001 --fail-once`.

| Temps | Action | Observation à expliquer |
| --- | --- | --- |
| 0:00–1:00 | Présenter la planche des frontières. Pointer React, FastAPI, `Portal`, `Request` et `RequestStore`. | Le module des demandes est propriétaire. L’interface utilise le contrat HTTP. Le cœur contrôle l’accès et les invariants. |
| 1:00–2:15 | Laura crée « Pas de connexion Internet ». Copier l’identifiant. Hugo crée « Ordinateur bloqué : mot de passe oublié », puis tente de lire l’identifiant de Laura. | Les créations sont en NEW et distinctes. Hugo obtient un refus et son tableau reste limité à sa demande. |
| 2:15–3:30 | Claudia filtre les NEW, consulte les deux demandes et les affecte à Marc. | L’affectation enregistre l’agent et l’état ASSIGNED ensemble. |
| 3:30–5:00 | Marc ouvre la demande de Laura, commence le traitement, ajoute « Diagnostic fictif : Wi-Fi restauré », puis déclare la demande résolue. | L’état RESOLVED apparaît et la note reste interne. |
| 5:00–5:45 | Claudia ferme la demande de Laura. Laura filtre sur Fermée et ouvre la fiche. | CLOSED est visible et la note interne est absente de la réponse employée. |
| 5:45–7:00 | Sur le port 8001, Laura crée une demande, constate l’erreur, puis renvoie le même formulaire. | Première réponse 503, deuxième 201 avec la même clé. Une seule demande s’affiche. |
| 7:00–8:00 | Montrer les tests et la sortie de vérification. Présenter ADR 001. | Le verrou protège la transaction en mémoire. Un redémarrage efface les données et les reçus. |

Textes de démonstration : « Depuis 8 h 30, mon ordinateur ne peut plus accéder aux outils de travail. » et « Je ne peux plus ouvrir ma session professionnelle, car j’ai oublié mon mot de passe. » Le second ticket documente la demande d’assistance sans collecter de secrets.

## Changement en direct proposé

L’enseignant demande de retirer à Claudia l’accès aux notes internes. Dans `DemoDirectory` (`portail/http.py`), retirer `internal_notes=True` au profil Claudia. Le port `ActorDirectory` porte la capacité et le cas d’utilisation la vérifie à la lecture et à l’écriture. React obtient un objet sans `notes` et n’affiche plus le panneau. Ajuster le test de répétition de note pour vérifier le nombre de notes avec Marc, puis vérifier que `GET` pour Claudia exclut `notes`, que Claudia reçoit 403 sur `POST /notes` et que Marc conserve ses droits. Relancer `python -m unittest discover -s tests -v`.

Autre scénario : une panne à chaque sauvegarde se simule dans l’adaptateur `MemoryStore`. Vérifier dans l’API que chaque tentative renvoie 503, que la liste demeure vide et que l’interface conserve les champs saisis. Une demande de transition hors parcours se traite dans le domaine si le parcours change et dans le cas d’utilisation si les permissions changent.
