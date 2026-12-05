# Contrat HTTP du portail

Les routes sont sous `/api`. Le client envoie `Authorization: Basic …` avec les identifiants de démonstration. L’annuaire serveur détermine le rôle, l’équipe et la capacité de notes. Les commandes POST exigent `Content-Type: application/json` et `Idempotency-Key` (1 à 128 caractères utiles). Un champ JSON inconnu ou une valeur de type incorrect produit 422. Les champs textuels métier sont normalisés par suppression des espaces périphériques.

En succès, une demande contient `id`, `requester_id`, `team_id`, `title`, `description`, `status` et `assignee_id` (éventuellement nul). Elle expose `notes` seulement avec l’autorisation requise. Chaque note contient `author_id` et `text`. Les erreurs applicatives renvoient un objet JSON `{"code":"…","message":"…"}`.

## 1. Créer une demande

`POST /api/requests`

| Élément | Contrat |
| --- | --- |
| Corps | `title` (1 à 120 caractères), `description` (1 à 2 000 caractères) |
| Succès | 201 et demande en `NEW`. Le serveur produit l’identifiant et fixe le demandeur, l’équipe et l’absence d’affectation. |
| Validation | 422 `INVALID_INPUT` si champ exigé vide, trop long, manquant, inconnu ou de type invalide, ou clé absente/invalide. |
| Accès | 401 `UNAUTHENTICATED` si justificatif absent/invalide. 403 `FORBIDDEN` si le rôle authentifié ne peut pas créer. |
| Ressource inexistante | Aucune demande préexistante n’est requise. Une identité inconnue reçoit 401. |
| Répétition | Même acteur, même clé et même corps normalisé donnent 201 avec l’instantané initial et le même identifiant. Réutiliser la clé pour une autre commande autorisée donne 409 `IDEMPOTENCY_CONFLICT`. |
| Dépendance | 503 `DEPENDENCY_UNAVAILABLE` lorsque la sauvegarde échoue. Réessayer avec la même clé et le même corps. |

Exemple avec `Idempotency-Key: laura-internet-01` :

```json
{"title":"Pas de connexion Internet","description":"Wi-Fi absent depuis 8 h 30."}
```

```json
{
  "id":"REQ-62ac120903fa4ff8842b5c188a7aff62",
  "requester_id":"laura",
  "team_id":"boreale",
  "title":"Pas de connexion Internet",
  "description":"Wi-Fi absent depuis 8 h 30.",
  "status":"NEW",
  "assignee_id":null
}
```

## 2. Changer l’état

`POST /api/requests/{request_id}/status`

| Élément | Contrat |
| --- | --- |
| Corps | `new_status`, valeur de l’énumération `NEW`, `ASSIGNED`, `IN_PROGRESS`, `RESOLVED`, `CLOSED`. |
| Succès | 200 et demande mise à jour. L’agent affecté peut commencer ou résoudre. La superviseure de l’équipe peut fermer. |
| Validation | 422 `INVALID_INPUT` pour une valeur inconnue, un champ absent/inattendu ou une clé absente/invalide. |
| Accès | 401 si identité invalide. 403 si le rôle ne permet pas l’action ou si la demande est hors périmètre. Par exemple, seul un superviseur peut demander `CLOSED`. |
| Ressource inexistante | Une commande admissible avec identifiant inconnu reçoit 404 `REQUEST_NOT_FOUND`. Les contrôles de rôle et de forme peuvent rejeter plus tôt. |
| Transition | 409 `INVALID_TRANSITION` si le rôle permet l’action mais l’état courant bloque la transition. Une nouvelle commande vers le même état suit cette règle. |
| Répétition | 200 avec l’instantané du premier succès après réautorisation, même si l’état a avancé. 409 `IDEMPOTENCY_CONFLICT` si la clé désigne une autre commande. |
| Dépendance | 503 `DEPENDENCY_UNAVAILABLE`, même clé pour reprendre. |

Exemple avec l’identité de Marc, une demande `ASSIGNED` à Marc et `Idempotency-Key: marc-internet-start-01` :

```json
{"new_status":"IN_PROGRESS"}
```

Exemple de réponse 409 pour une demande encore en cours lorsque Claudia demande sa fermeture :

```json
{"code":"INVALID_TRANSITION","message":"Transition IN_PROGRESS vers CLOSED interdite."}
```

## Autres opérations

| Route | Succès et autorisation | Erreurs propres |
| --- | --- | --- |
| `GET /api/me` | 200, identifiant, rôle et capacité de notes de l’appelant | 401 |
| `GET /api/requests/{id}` | 200 dans le périmètre autorisé | 403 hors périmètre, 404 inconnue |
| `GET /api/requests?status=NEW` | 200 et liste filtrée par état et périmètre. Filtre facultatif. | 422 pour un état inconnu |
| `POST /api/requests/{id}/assign` | 200, `{"assignee_id":"marc"}`, superviseure de l’équipe. `NEW` devient `ASSIGNED`. | 422 si cible non admissible, 403, 404, 409 |
| `POST /api/requests/{id}/notes` | 200, `{"text":"Diagnostic fictif"}`, 1 à 2 000 caractères. Agent affecté ou superviseure avec capacité explicite. | 422, 403, 404, 409 après clôture |

La portée des clés est le couple **identité authentifiée + clé**, partagé entre toutes les commandes. La comparaison inclut opération, identifiant cible et arguments normalisés. La demande sauvegardée et son reçu sont enregistrés ensemble. Les erreurs n’enregistrent aucun reçu. En cas de réponse perdue ou de 503, la nouvelle tentative doit reprendre la même clé. Les reçus durent autant que le processus. Pour lire l’état courant après une répétition tardive, utiliser GET.
