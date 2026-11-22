# Exercice 3 - Permissions et états

Statut : proposition détaillée de conception pour la première version, à revoir avant implémentation. Aucun contrôle n'est encore implémenté. Les exigences du sujet sont distinguées des choix de simplification.

## 1. Trois vérifications différentes

- Authentification : qui effectue l'action ? Identité provenant d'une source de confiance.
- Autorisation : cette personne peut-elle effectuer cette action sur cette demande ? Vérifier le rôle et le périmètre sur le serveur, pour chaque requête.
- Règle métier : l'action est-elle compatible avec l'état et les invariants de la demande ?

Exemple : Claudia peut fermer une demande de son équipe, mais pas tant qu'elle est IN_PROGRESS. Être superviseure ne permet pas de contourner cette règle.

## 2. Matrice proposée pour la version initiale

Les permissions sont refusées par défaut. « Sa demande » désigne le demandeur enregistré côté serveur; « son équipe » désigne une relation d'appartenance vérifiée, pas un champ libre envoyé par le navigateur.

| Opération | Employé : Laura / Hugo | Agent : Marc | Superviseure : Claudia |
| --- | --- | --- | --- |
| Créer | Oui, pour soi-même | Non dans le périmètre initial | Non dans le périmètre initial |
| Consulter / lister / filtrer | Ses demandes, sans notes internes | Ses demandes affectées | Demandes de son équipe |
| Affecter | Non | Non | Demande NEW de son équipe à un agent de cette équipe |
| Commencer le traitement | Non | Sa demande affectée, depuis ASSIGNED | Non |
| Déclarer résolue | Non | Sa demande affectée, depuis IN_PROGRESS | Non |
| Lire les notes internes | Non | Sa demande affectée | Demande de son équipe, avec permission interne explicite |
| Ajouter une note interne | Non | Sa demande affectée en ASSIGNED, IN_PROGRESS ou RESOLVED | Demande de son équipe en NEW, ASSIGNED, IN_PROGRESS ou RESOLVED |
| Fermer | Non | Non | Demande RESOLVED de son équipe |

Le sujet réserve les notes aux agents autorisés. Notre proposition accorde à la superviseure une capacité explicite de consultation et d'ajout des notes dans son équipe, déjà identifiée dans le cadrage; confirmer cette interprétation avec l'enseignant si nécessaire.

Cette version utilise un rôle par compte de démonstration. Elle n'empêche pas d'étudier ultérieurement des personnes avec plusieurs rôles. L'absence d'une action dans une interface ne remplace pas le refus côté serveur.

## 3. États et transitions proposés

| État actuel | Action | Acteur et condition | État après succès |
| --- | --- | --- | --- |
| Aucune demande | Créer | Employé authentifié et autorisé; titre et description non vides | NEW |
| NEW | Affecter | Claudia, même équipe pour la demande et Marc; affectation et état enregistrés ensemble | ASSIGNED |
| ASSIGNED | Commencer | Marc, agent affecté | IN_PROGRESS |
| IN_PROGRESS | Déclarer résolue | Marc, agent affecté | RESOLVED |
| RESOLVED | Fermer | Claudia, superviseure de l'équipe | CLOSED |

L'affectation utilise son propre cas d'utilisation : on ne permet pas de passer à ASSIGNED par un changement d'état qui oublierait d'enregistrer un agent.

Pour cette première version, toute autre transition est refusée. Ajouter une note ou consulter ne change pas l'état. Une nouvelle commande demandant l'état déjà présent est refusée; la répétition exacte d'une commande déjà exécutée sera traitée séparément par le contrat d'idempotence, après contrôle des permissions.

## 4. Exigences du sujet et décisions de conception

### Exigences

- Titre et description non vides.
- Affectation obligatoire avant IN_PROGRESS.
- RESOLVED obligatoire avant CLOSED.
- Seul un superviseur peut fermer.
- Une demande CLOSED ne peut plus être modifiée par un agent.
- Notes internes réservées aux personnes autorisées, conformément au sujet.
- Une même commande ne doit pas produire deux changements métier.
- Propriétaire des données identifié : module de demandes de service.

### Simplifications proposées

- Parcours linéaire sans retour arrière ni saut d'état.
- Aucun changement, ajout de note ou réouverture après CLOSED, y compris par la superviseure. C'est une restriction supplémentaire de cette version, pas une interdiction explicitement imposée à tous les rôles par le sujet.
- Pas de réaffectation, suppression ni modification du texte après création dans le périmètre initial.
- Seuls les employés créent et seuls les agents traitent; la superviseure coordonne et ferme.

Une évolution de ces choix demandera une mise à jour de la conception, des contrats et des tests.

## 5. Application aux deux demandes

| Situation | Résultat attendu | Motif |
| --- | --- | --- |
| Hugo ouvre REQ-001 | Refus sans divulgation du contenu | Il n'est pas le demandeur |
| Marc tente de consulter REQ-002 avant affectation | Refus | Il n'est pas affecté |
| Claudia affecte REQ-002 à Marc, dans son équipe | ASSIGNED après sauvegarde réussie | Rôle, périmètre et transition valides |
| Marc commence REQ-002 depuis ASSIGNED | IN_PROGRESS | Affectation et transition valides |
| Marc tente de fermer une demande RESOLVED | Refus | Il n'est pas superviseur |
| Claudia tente de fermer REQ-002 en IN_PROGRESS | Refus | La demande n'est pas RESOLVED |
| Claudia ferme REQ-002 après résolution | CLOSED après sauvegarde réussie | Conditions réunies |
| Marc tente d'ajouter une note après fermeture | Refus | Demande CLOSED |

Pour le mot de passe oublié, le traitement réel reste soumis à la procédure de vérification d'identité de l'entreprise. La progression du ticket ne constitue pas une autorisation de réinitialiser un compte externe.

## 6. Où protéger ces règles ?

- Adaptateur d'authentification : vérifier la session ou le justificatif choisi et fournir une identité fiable. Le mécanisme reste à sélectionner.
- Cas d'utilisation : vérifier l'autorisation sur la demande et coordonner les ports, l'idempotence et la sauvegarde.
- Domaine : vérifier les invariants et transitions sans dépendre d'HTTP, React ou SQL.
- Interface : afficher uniquement les actions pertinentes et expliquer les refus; elle ne constitue pas la barrière de sécurité.

Les futures preuves seront des tests de comportement. La politique de réponse aux ressources inexistantes ou inaccessibles, les codes de réponse, les limites de taille et les détails d'idempotence seront définis dans les contrats.
