# Exercice pratique : rôles et parcours

Statut : cadrage fonctionnel; aucune interface ni autorisation encore implémentée.

## Diagramme du parcours des deux demandes

![Parcours de Laura et Hugo : création, affectation par Claudia, traitement par Marc et fermeture par Claudia](images/parcours-demandes-croquis.svg)

Les deux demandes restent distinctes. Le schéma décrit le parcours principal proposé pour chacune, avec les états et les contrôles essentiels; il ne représente pas encore toutes les transitions possibles.

## Contexte fictif

Entreprise Boréale compte 30 employés. CLAUD·IA prépare un portail pour remplacer le suivi des demandes informatiques par courriel. Toutes les personnes et les données de démonstration sont fictives.

## Répartition retenue pour l'exercice

| Personne | Poste | Périmètre de consultation |
| --- | --- | --- |
| Laura | Employée | Ses propres demandes, sans notes internes |
| Hugo | Employé | Ses propres demandes, sans notes internes |
| Marc | Agent informatique | Les demandes qui lui sont affectées |
| Claudia | Responsable de la gestion des demandes (superviseure) | Les demandes de l'équipe qu'elle supervise |

Un autre employé ne peut pas consulter la demande de Laura. L'appartenance à l'équipe et les affectations doivent être vérifiées côté serveur à partir de données de confiance. Le rôle seul ne donne pas accès à toutes les demandes de l'organisation.

## Poste de Claudia

**Intitulé : responsable de la gestion des demandes de service.**

Mission : organiser le travail de son équipe, attribuer les nouvelles demandes et contrôler leur clôture. Claudia est superviseure métier, sans être administratrice technique du système.

### Tâches

1. Consulter les nouvelles demandes de son équipe.
2. Lire leur contenu pour comprendre le besoin.
3. Affecter chaque demande à un agent de son équipe.
4. Suivre les demandes affectées, en cours et résolues.
5. Consulter ou ajouter des notes internes dans son périmètre, selon la permission explicite retenue pour la supervision.
6. Vérifier la résolution décrite par l'agent et fermer uniquement une demande RESOLVED.
7. Consulter les refus ou erreurs affichés et agir sans contourner les contrôles.

### Limites

- Aucun accès aux demandes d'une autre équipe par défaut.
- Impossible de fermer directement une demande NEW, ASSIGNED ou IN_PROGRESS.
- Aucun droit implicite de gestion des comptes, des secrets ou de la base de données.
- Les priorités, délais contractuels, notifications, pièces jointes et réaffectations ne sont pas définis à ce stade. Ils ne sont pas ajoutés implicitement au périmètre.

Le sujet exige que les notes internes soient réservées aux agents autorisés. Pour notre conception, la superviseure dispose aussi d'une permission interne explicite dans son équipe; confirmer cette interprétation avec l'enseignant si nécessaire. Les notes ne sont jamais envoyées aux employés dans les réponses API.

## Espace de gestion envisagé pour Claudia

Un tableau de demandes filtrable par état, limité à son équipe, puis une fiche de demande avec les informations utiles, l'agent affecté, les notes internes autorisées et les actions permises.

Actions initiales : consulter, filtrer, affecter une nouvelle demande, ajouter une note interne autorisée et fermer une demande résolue. Cet espace est une conception à implémenter; il n'existe pas encore.

## Parcours guidé : REQ-001

| Étape | Acteur | Action | Résultat attendu |
| --- | --- | --- | --- |
| 1 | Laura | Créer « Pas de connexion Internet » avec une description | Demande créée avec état initial proposé NEW et Laura comme demandeuse |
| 2 | Claudia | Consulter les nouvelles demandes de son équipe | REQ-001 est visible |
| 3 | Claudia | Affecter REQ-001 à Marc, agent de son équipe | Affectation enregistrée; état proposé ASSIGNED |
| 4 | Marc | Commencer le traitement | IN_PROGRESS, car une affectation existe |
| 5 | Marc | Ajouter une note interne sur son intervention | Note accessible seulement aux personnes autorisées |
| 6 | Marc | Déclarer le problème résolu | RESOLVED |
| 7 | Claudia | Vérifier la résolution puis fermer | CLOSED |
| 8 | Laura | Consulter le suivi | État CLOSED visible, sans note interne |

Ce parcours décrit le scénario principal retenu, pas un graphe complet des transitions. La consultation du suivi est prévue; aucune notification automatique ni validation obligatoire par Laura n'est ajoutée.

## Premiers critères d'acceptation

- Claudia voit les demandes de son équipe et peut affecter une nouvelle demande à un agent de cette équipe.
- Marc ne voit pas REQ-001 avant son affectation et peut la consulter après.
- Laura peut suivre REQ-001 sans obtenir de notes internes, y compris dans la réponse API.
- Un autre employé ne peut pas lire REQ-001 en changeant son identifiant.
- Claudia ne peut pas fermer REQ-001 avant RESOLVED.
- Marc ne peut pas fermer une demande, même RESOLVED.
- Claudia ne peut pas consulter ou affecter une demande d'une autre équipe.

Ces critères guideront les contrats puis les tests. L'authentification, les autres permissions et le graphe complet des transitions restent à détailler.

## Exercice 2 : deux demandes, de la création à l'affectation

Objectif pédagogique : distinguer les données saisies, les valeurs déterminées par le serveur et les permissions. Les identifiants ci-dessous sont des exemples de démonstration, pas un format définitif.

| Champ | REQ-001 | REQ-002 |
| --- | --- | --- |
| Demandeur | Laura | Hugo |
| Titre | Pas de connexion Internet | Ordinateur bloqué : mot de passe oublié |
| Description | Depuis 8 h 30, mon ordinateur ne peut plus accéder aux outils de travail. | Je ne peux plus ouvrir ma session sur mon ordinateur professionnel, car j'ai oublié mon mot de passe. |
| Équipe | Équipe supervisée par Claudia | Même équipe |
| État initial proposé | NEW | NEW |
| Agent initial | Aucun | Aucun |

Laura et Hugo sont les demandeurs. Le module de demandes reste le propriétaire des données au sens architectural : il définit les règles et contrôle les modifications.

### A. Créer

L'employé saisit le titre et la description. Le serveur obtient son identité et son équipe depuis une source de confiance, attribue l'identifiant et l'état initial, puis enregistre la demande. Dans cet exercice, chaque employé appartient à une seule équipe; le traitement de plusieurs équipes reste hors du scénario initial.

La création nécessite une personne authentifiée et autorisée, un titre et une description non vides après suppression des espaces de début et de fin. Une entrée invalide ne produit aucune demande. Un échec d'enregistrement ne doit jamais être annoncé comme un succès. Le contrat précisera les limites de taille et les réponses.

### B. Consulter

| Acteur | Avant affectation | Après affectation des deux demandes à Marc |
| --- | --- | --- |
| Laura | REQ-001 uniquement | REQ-001 uniquement |
| Hugo | REQ-002 uniquement | REQ-002 uniquement |
| Marc | Aucune de ces demandes | REQ-001 et REQ-002 |
| Claudia | Les deux, car elles appartiennent à son équipe | Les deux |

Le serveur applique ces limites aux consultations individuelles et aux listes. Les notes internes sont exclues des réponses destinées aux employés.

### C. Affecter

Claudia ouvre chaque demande NEW et sélectionne Marc. Le serveur vérifie son rôle, son périmètre, l'appartenance de Marc à l'équipe et l'état de la demande. Pour le parcours initial, une affectation réussie enregistre ensemble l'agent et le nouvel état ASSIGNED. Ce changement doit rester cohérent même en cas d'échec.

Affecter REQ-002 à Marc ne constitue pas une preuve d'identité d'Hugo ni une autorisation automatique de réinitialiser un compte. Marc doit suivre la procédure de vérification d'identité approuvée par l'organisation avant toute récupération d'accès. Le ticket ne doit contenir aucun mot de passe, code de récupération ou lien de réinitialisation secret, même dans les notes internes. Le portail suit l'intervention; il n'implémente pas de réinitialisation Windows ou d'annuaire.

Pour rendre l'exercice cohérent, Hugo dispose d'un autre appareil autorisé depuis lequel il peut s'authentifier au portail avec un moyen encore accessible. L'oubli concerne la session de son ordinateur, pas ses identifiants du portail. Si ce moyen n'existe pas, une procédure d'assistance alternative devra être définie; aucun accès anonyme n'est ajouté implicitement.

### D. Vérifier la compréhension

1. Hugo essaie de lire REQ-001 : accès refusé selon la politique retenue, sans divulgation de son contenu.
2. Marc essaie de lire REQ-002 avant son affectation : accès refusé.
3. Claudia affecte les deux demandes à Marc : les deux deviennent ASSIGNED si les vérifications et l'enregistrement réussissent.
4. Laura envoie un titre composé uniquement d'espaces : création refusée, aucune demande ajoutée.

L'[exercice 3 : permissions et états](PERMISSIONS_ET_ETATS.md) propose maintenant une matrice détaillée et les transitions de la première version. Étape suivante : revoir ces choix puis rédiger les contrats. Aucune application fonctionnelle n'est créée par ces exercices de conception.
