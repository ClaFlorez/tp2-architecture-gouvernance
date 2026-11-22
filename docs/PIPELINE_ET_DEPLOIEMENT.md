# Pipeline CI/CD - staging et production

Statut : conception du pipeline demandée par le responsable du projet. Aucun workflow de déploiement, environnement WHC, secret ou protection de branche n'est encore configuré. La branche actuelle est master; staging et production restent à créer lors de la mise en place du flux.

## Objectif

Conserver le code, le README, les contrats et les tests dans GitHub. Vérifier chaque changement, publier une version de test sur WHC après un push valide vers staging, puis publier la version de démonstration après fusion contrôlée de staging vers production. La compatibilité du plan WHC avec le backend, notamment FastAPI/ASGI, reste à vérifier avant de choisir la méthode de déploiement.

## Branches et environnements

- Branches de travail codex/* : modifications isolées, puis pull request vers staging.
- staging : intégration et déploiement automatique dans un environnement de test dédié après succès des contrôles.
- production : version de démonstration validée; alimentée par pull request depuis staging, sans push direct dans le flux normal.
- Environnements WHC séparés : sous-domaines, répertoires, données et identifiants distincts. Adresses proposées, non créées : staging-demo.claud-ai.ca et demo.claud-ai.ca.
- Utiliser uniquement des données fictives dans cette démonstration. Ne pas partager une base de données entre staging et production.

## Déclencheurs

| Événement | Contrôles | Déploiement |
| --- | --- | --- |
| Push sur une branche de travail codex/* | Contrôles du code, des tests, de la documentation et des workflows, sans secrets d'hébergement | Aucun |
| Pull request vers staging | Format, lint, analyse statique, tests, build, documentation et contrôles de sécurité retenus | Aucun; aucun secret de déploiement transmis au code de PR |
| Push sur staging | Même suite sur le commit exact poussé; production d'un artefact identifié par son SHA | Staging uniquement si tous les contrôles obligatoires réussissent |
| Pull request de staging vers production | Vérifications sur le résultat de fusion proposé; vérifier aussi la branche source autorisée | Aucun |
| Push sur production après fusion | Vérifications du commit effectivement fusionné, puis build de ce même commit | Production uniquement après succès et contrôle de provenance de la fusion |

Les contrôles automatiques ne bloquent pas à eux seuls une fusion : configurer et vérifier les contrôles requis et les restrictions de branche disponibles dans le forfait GitHub. Vérifier également les limites des environnements et protections pour notre dépôt privé; aucune protection indisponible ne doit être présentée comme active.

Éviter les filtres de chemins qui empêcheraient un contrôle requis de s'exécuter sur une modification de documentation. Une modification uniquement du README doit être vérifiée. La protection de production et la vérification de provenance doivent empêcher qu'un simple push direct déclenche une publication non autorisée.

## Ordre des contrôles

1. Récupérer le commit à vérifier et installer les versions d'outils définies.
2. Installer les dépendances à partir des fichiers verrouillés applicables à la technologie choisie.
3. Vérifier le formatage, y compris Markdown et YAML.
4. Exécuter lint et analyse statique.
5. Exécuter les tests du domaine, des cas d'utilisation, des adaptateurs et de l'interface.
6. Vérifier les comportements de sécurité et les dépendances avec des outils adaptés; préciser les seuils bloquants et les éventuelles exceptions documentées.
7. Vérifier le README : liens relatifs, fichiers référencés et exécution des commandes documentées dans un environnement propre lorsque possible. Une analyse automatique ne prouve pas à elle seule la qualité des explications; prévoir une revue humaine.
8. Compiler la version et produire un artefact sans secrets, lié au commit testé.
9. Déployer cet artefact dans l'environnement correspondant, sans reconstruire une autre version sur WHC.
10. Exécuter un test de disponibilité et un parcours minimal avec des données fictives; enregistrer le résultat et le SHA publié.

Tout contrôle obligatoire en échec interdit le déploiement. Un pipeline ne doit pas être vert si le transfert ou les tests après déploiement ont échoué. Ne pas ajouter de contrôles factices ou de commandes qui réussissent sans tester l'application.

## Première publication

1. Confirmer les exigences de l'enseignant et la technologie acceptée.
2. Vérifier les fonctions réellement disponibles dans le plan WHC : exécution du backend, accès SSH/SFTP ou autre transfert chiffré, redémarrage de l'application, stockage durable et certificats HTTPS.
3. Créer les deux espaces WHC avec permissions minimales; conserver les données et secrets hors des fichiers publics.
4. Configurer les accès de déploiement séparés dans les secrets GitHub et vérifier les protections disponibles. Vérifier la clé d'hôte si SSH/SFTP est retenu; ne pas désactiver cette vérification.
5. Créer les branches, les workflows et les protections réellement utilisables. Les commandes de test et build dépendront de l'application implémentée.
6. Déployer d'abord staging, essayer les deux demandes et vérifier les refus d'accès.
7. Ouvrir une PR staging vers production, revoir les changements, fusionner seulement si les contrôles requis sont réussis.
8. Publier la production et conserver le lien de démonstration et la preuve d'exécution.

## Mises à jour et retour arrière

- Reprendre le même parcours de vérification et promotion pour chaque mise à jour.
- Sérialiser les déploiements par environnement pour éviter deux transferts concurrents. Ne pas interrompre arbitrairement un déploiement en cours de bascule.
- Préférer des répertoires de versions et une bascule atomique si WHC le permet, afin de ne pas mélanger les ressources de deux builds.
- Ne jamais synchroniser avec suppression l'ensemble de public_html; limiter toute opération au répertoire dédié du produit. Préserver le site principal, les autres applications et les configurations qui ne font pas partie du paquet.
- Conserver la dernière version fonctionnelle et tester la procédure de retour arrière. Un retour de code ne restaure pas automatiquement les données.
- Si une migration de stockage est nécessaire, prévoir sauvegarde, compatibilité et procédure de reprise avant publication. Le stockage en mémoire du TP ne convient pas à une démonstration durable nécessitant conservation des données.

## Sécurité du pipeline

Le [scénario de collaboration et de contrôle des changements](COLLABORATION_ET_CONTROLES.md) précise le comportement attendu pour chaque développeur, les conflits, les nouveaux commits après approbation et les restrictions à configurer.

Les [contrôles détaillés des workflows YAML et la portabilité du déploiement](SECURITE_PIPELINE.md) complètent ce plan. Ils couvrent événements, permissions, secrets, actions, runners, injection, caches, artefacts et serveur cible.

Permissions GitHub minimales, actions tierces épinglées à des commits vérifiés, absence de secrets dans les logs et artefacts, secrets limités aux déploiements de confiance. Ne pas exécuter du code de pull request non fiable avec des accès WHC. Tout déploiement de production doit correspondre au commit effectivement vérifié, pas à une branche mobile récupérée plus tard.

## Preuves à fournir

- Workflow versionné et README permettant de reproduire les vérifications localement.
- Exécution réussie et démonstration d'un contrôle qui échoue sur une erreur introduite dans une branche de travail.
- Historique des déploiements avec environnement, commit, résultat et URL.
- Vérification des restrictions réellement actives; distinguer convention d'équipe et blocage technique.

## Références officielles

- [GitHub : contrôles de statut](https://docs.github.com/en/pull-requests/reference/status-checks)
- [GitHub : environnements de déploiement](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [GitHub : disponibilité des protections de déploiement](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/review-deployments)
- [WHC : spécifications techniques](https://help.whc.ca/en/articles/627459-what-are-your-server-s-technical-specifications)
