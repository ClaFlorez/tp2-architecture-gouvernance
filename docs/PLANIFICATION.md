# Planification du projet

![Parcours des sept livrables, en croquis orange](images/livrables-croquis.svg)

![Architecture proposée, en croquis orange](images/architecture-croquis.svg)

Les schémas illustrent la conception proposée. La transaction, la reprise et les permissions détaillées restent à préciser avant l'implémentation.

## 1. Cadrage

- Définir le contexte, les utilisateurs et la matrice des permissions.
- Examiner la [matrice proposée et les transitions d'état](PERMISSIONS_ET_ETATS.md) : distinguer les obligations du sujet des simplifications de la première version.
- Rôles retenus pour l'exercice : employé, agent et superviseur. Claudia est responsable de la gestion des demandes. Voir les [rôles et le parcours pratique](ROLES_ET_PARCOURS.md); les autres permissions restent à préciser.
- Identifier le module de demandes comme propriétaire des données.
- Confirmer les technologies autorisées avec l'enseignant.
- Définir les menaces, les permissions par ressource et l'authentification selon le [plan de sécurité](SECURITE.md). Intégrer les tests de sécurité pendant le développement.

### Fonctions obligatoires

- [ ] Créer une demande.
- [ ] Consulter une demande par identifiant.
- [ ] Lister selon un filtre.
- [ ] Affecter à un agent.
- [ ] Changer l'état.
- [ ] Ajouter une note interne.
- [ ] Refuser une action non autorisée.
- [ ] Répondre proprement à une dépendance indisponible.

### Invariants obligatoires

- Titre et description non vides.
- Une demande CLOSED ne peut plus être modifiée par un agent.
- Seul un superviseur peut fermer une demande.
- Affectation obligatoire avant IN_PROGRESS.
- État RESOLVED obligatoire avant CLOSED.
- Notes internes visibles seulement par les agents autorisés.
- Une commande répétée ne produit pas deux changements métier.
- Propriétaire des données clairement identifié.

États autorisés : NEW, ASSIGNED, IN_PROGRESS, RESOLVED, CLOSED. Le graphe complet des transitions reste à préciser; cette liste ne définit pas à elle seule les transitions permises.

## 2. Fiche de conception - livrable 1

Rédiger 2 à 4 pages : contexte et utilisateurs, cas d'utilisation, invariants, propriétaire des données, diagramme de frontières, ports et adaptateurs, contrats d'au moins deux opérations, autorisation, reprise et doublons, risques à faire approuver.

Le diagramme doit situer le contrat public, la persistance, l'autorisation, la frontière de transaction et le comportement en cas d'échec. Le domaine et les cas d'utilisation restent indépendants de React, HTTP, des frameworks et des clients de stockage concrets.

## 3. Contrats - livrable 2

Commencer par créer une demande et changer son état. Pour chaque opération : commande ou requête, champs obligatoires, réponses, erreurs de validation et d'autorisation, ressource inexistante, répétition et exemple JSON.

Définir la portée des clés d'idempotence, le traitement d'une même clé avec un contenu différent et la cohérence entre sauvegarde et enregistrement du résultat. L'identité de l'acteur doit provenir d'une source de confiance; un actor_id fourni par le client ne suffit pas à autoriser une action.

## 4. Décision architecturale - livrable 5

Rédiger un ADR comparant persistance en mémoire et SQL : contexte, décision, alternatives, conséquences positives et négatives, statut et responsable de l'approbation. La mémoire est une proposition; documenter notamment la perte des données au redémarrage et ses limites pour l'idempotence.

## 5. Implémentation progressive - livrable 3

1. Création et consultation par identifiant.
2. Liste filtrée.
3. Affectation et changements d'état.
4. Notes internes et contrôle d'accès.
5. Gestion des doublons et des indisponibilités.
6. États d'attente, d'erreur et d'accès refusé dans l'interface.

Chaque parcours relie interface, adaptateur de transport, cas d'utilisation, domaine, port et adaptateur de persistance. Prévoir au moins deux cas d'utilisation, un port de sortie et une composition explicite des dépendances. Protéger les règles côté application ou domaine.

## 6. Vérification - livrable 4

- [ ] Création valide.
- [ ] Création invalide.
- [ ] Transition interdite.
- [ ] Fermeture non autorisée.
- [ ] Lecture d'une demande inexistante.
- [ ] Répétition de la même commande.
- [ ] Échec de la persistance.
- [ ] Affichage d'une erreur dans l'interface.

Écrire les tests pendant l'implémentation et conserver les résultats. Vérifier des comportements observables.

## 7. Git et CI - livrable 7

Exigence complémentaire du projet : préparer le [flux CI/CD staging vers production sur WHC](PIPELINE_ET_DEPLOIEMENT.md), avec vérifications du code et du README avant publication. La compatibilité de l'hébergement et les protections GitHub restent à vérifier.

Conserver des commits compréhensibles. Configurer un pipeline avec installation, formatage, analyse statique ou lint, tests et build ou compilation. Un contrôle obligatoire en échec doit faire échouer le pipeline.

Documenter les déclencheurs, l'ordre des contrôles, les vérifications locales, la différence entre Git et CI et le mécanisme empêchant l'intégration d'un changement défectueux. Vérifier les protections disponibles avant de les présenter comme actives. Fournir une preuve réelle d'exécution réussie.

## 8. Démonstration et remise - livrable 6

Préparer une démonstration de 5 à 10 minutes. Répéter une modification concernant une panne, un doublon, une fermeture interdite, un champ supplémentaire ou la visibilité des notes. Expliquer le composant touché et les tests à modifier.

Réunir dépôt ou archive, fiche, diagramme, contrats, tests et résultats, ADR, configuration et preuve CI. Le déploiement réel n'est pas obligatoire.
