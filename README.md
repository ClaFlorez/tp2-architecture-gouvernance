# TP2 - Architecture et gouvernance

Projet : portail de demandes de service.

## État du projet

Phase de planification. L'application, les tests et le pipeline CI ne sont pas encore implémentés.

Technologies envisagées : React et FastAPI, avec persistance en mémoire derrière un port remplaçable. Leur admissibilité doit être confirmée auprès de l'enseignant.

## Livrables

| Livrable | État |
| --- | --- |
| 1. Fiche de conception (2 à 4 pages) | À rédiger |
| 2. Contrats (au moins deux opérations) | À définir |
| 3. Implémentation | À réaliser |
| 4. Tests et résultats | À réaliser |
| 5. ADR | À rédiger |
| 6. Démonstration et changement en direct | À préparer |
| 7. Versionnement et pipeline CI avec preuve | Dépôt initial; CI à réaliser |

Voir [la planification](docs/PLANIFICATION.md).

Le [plan CI/CD staging vers production sur WHC](docs/PIPELINE_ET_DEPLOIEMENT.md) décrit les contrôles du code et du README, la première publication et les mises à jour. Il n'est pas encore configuré ni exécuté.

Les [exigences de sécurité des workflows YAML](docs/SECURITE_PIPELINE.md) définissent les protections prévues et le principe d'un déploiement adaptable à l'hébergement.

Le [guide de collaboration et de contrôle des changements](docs/COLLABORATION_ET_CONTROLES.md) explique le flux prévu pour plusieurs développeurs, les conflits et les cas de refus. Les protections restent à configurer et vérifier.

Les exercices définissent les [rôles de Laura, Hugo, Marc et Claudia et le parcours de deux demandes](docs/ROLES_ET_PARCOURS.md).

L'[exercice 3 détaille les permissions et les états proposés](docs/PERMISSIONS_ET_ETATS.md), avant rédaction des contrats et implémentation.

La sécurité est intégrée dès la conception : voir le [plan de sécurité et les menaces](docs/SECURITE.md). Ces protections sont planifiées, pas encore implémentées.

## Vue d'ensemble en croquis

Schémas de conception proposés, en style dessiné à la main et tons orange. Ils ne constituent pas une preuve d'implémentation.

![Parcours des sept livrables](docs/images/livrables-croquis.svg)

![Architecture proposée et dépendances vers le cœur](docs/images/architecture-croquis.svg)

## Vérifications locales

Les commandes d'installation, de formatage, de lint, de tests et de build seront documentées lorsque la structure technique sera définie. Aucune exécution CI réussie n'est revendiquée à ce stade.
