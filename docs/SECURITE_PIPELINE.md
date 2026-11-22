# Sécurité des workflows YAML et portabilité du déploiement

Statut : exigences de conception. Aucun workflow exécutable ni protection GitHub n'est activé par ce document. Les outils et commandes seront sélectionnés avec la structure de l'application et les capacités du serveur.

## YAML : rôle et limites

Les workflows GitHub Actions sont des fichiers .yml ou .yaml dans .github/workflows/. Ils décrivent les événements, permissions, jobs, étapes et dépendances. YAML n'est pas une protection en soi : un workflow peut aussi exposer des secrets ou exécuter du code malveillant. La sécurité dépend du contenu, des paramètres GitHub, du code exécuté et du serveur.

Organisation envisagée : ci.yml pour les contrôles sans accès d'hébergement, et des workflows de déploiement limités aux branches et environnements de confiance. Les scripts de tests et de build sont également du code sensible à revoir.

## Contrôles à mettre en place et preuves attendues

| Frontière | Protection prévue | Vérification attendue |
| --- | --- | --- |
| Compte et dépôt | MFA pour les comptes, accès minimaux, retrait des accès inutiles; revue des fichiers de workflow, scripts et dépendances | Vérifier les paramètres sans exposer de secrets; documenter ce qui est réellement actif |
| Branches | PR vers production depuis staging, contrôles requis, restrictions de push et de contournement selon disponibilité | Une PR en échec ne peut pas être fusionnée par le flux normal; une branche non autorisée ne peut pas publier |
| Propriété des fichiers sensibles | CODEOWNERS envisagé sur workflows, scripts de déploiement et dépendances; approbation requise si disponible | Un simple fichier CODEOWNERS ne bloque rien sans règles de revue appliquées; vérifier leur effet réel |
| Événements | Tests sur pull_request; déploiements seulement sur événements de confiance de staging ou production | Aucun accès WHC dans les tests de PR; pas de déclencheur manuel acceptant arbitrairement une branche non fiable |
| Contexte privilégié | Ne pas construire ou tester une PR non fiable avec pull_request_target ou dans un workflow_run privilégié | Revue des événements, checkout, artefacts et appels de scripts |
| Token GitHub | permissions minimales, contents: read pour la CI; élévations explicites par job uniquement si indispensables | Aucun write-all; pas de droit de créer/approuver des PR pour un job de tests; credentials Git non persistants quand inutiles |
| Actions réutilisées | Épingler les actions à un SHA complet vérifié, limiter les actions admises et prévoir leur mise à jour | Pas de référence flottante main/master ou de simple tag comme garantie d'immuabilité; vérifier l'origine du SHA |
| Injection dans le shell | Ne pas interpoler directement titre de PR, branche, commentaire ou autre entrée non fiable dans run | Passer par des variables correctement citées et valider les valeurs; ne pas les exécuter avec eval |
| Runners | Runners hébergés éphémères pour les PR; pas de runner personnel exposé au code non fiable | Séparation des jobs et absence de secrets persistants sur une machine partagée |
| Dépendances et outils | Versions et fichiers verrouillés; revue des scripts d'installation; outils de SAST, audit de dépendances, secrets et analyse des workflows | Exécutions réelles, seuils bloquants définis et résultats conservés; pas d'exclusion silencieuse des erreurs |
| Caches | Éviter qu'un cache produit par du code non fiable soit utilisé comme source de confiance dans un déploiement privilégié | Revoir les clés et restaurations; ne stocker aucun secret dans un cache |
| Artefacts | Construire et identifier le paquet testé, conserver SHA et empreinte; sélectionner précisément sa provenance | Ne jamais publier simplement le dernier artefact portant un nom donné, surtout s'il vient d'une PR |
| Secrets | Identifiants séparés staging/production, droits limités, rotation et révocation; aucun secret dans code, logs, caches ou paquets | Vérifier l'absence de fichiers .env sensibles et de clés dans les livrables; accès limité aux jobs de confiance |
| Identité cloud | Préférer OIDC si le futur fournisseur le permet; limiter la confiance au dépôt, à la branche ou à l'environnement prévu | Ne pas ajouter id-token: write aux tests; vérifier les conditions côté fournisseur. Ne pas supposer que WHC accepte OIDC |
| Connexion au serveur | Transport chiffré, vérification de la clé d'hôte si SSH/SFTP, compte limité au produit | Pas de StrictHostKeyChecking=no; clés d'hôte validées par une source fiable, pas seulement collectées en direct |
| Publication | Artefact autorisé et vérifié, déploiements sérialisés par environnement, configuration indépendante | Aucun écrasement du site principal; échec du job en cas d'erreur de transfert ou de test après publication |
| Reprise | Version précédente conservée, sauvegarde si données durables, test de restauration et migration contrôlée | Preuve d'un retour arrière; distinguer retour du code et restauration des données |

Une action compromise peut voler les secrets réellement accessibles à son job. Il faut donc limiter à la fois les permissions, les actions exécutées et le moment où les secrets sont transmis. Le masquage des logs ne garantit pas qu'un secret ne puisse pas être exfiltré.

## Sens de quelques clés YAML

| Clé | Rôle |
| --- | --- |
| on | Déclencheurs : push, pull_request et éventuellement lancement manuel contrôlé |
| permissions | Droits du GITHUB_TOKEN; ne contrôle pas à elle seule les droits d'une clé SSH ou d'un secret fournisseur |
| jobs / steps | Groupes de tâches et opérations à exécuter |
| needs | Dépendance entre jobs : empêcher un déploiement si ses contrôles obligatoires n'ont pas réussi |
| if | Condition d'exécution; utile mais insuffisante si le workflow lui-même peut être modifié sans contrôle |
| environment | Environnement GitHub ciblé, avec secrets et protections réellement disponibles/configurés |
| concurrency | Contrôle des exécutions concurrentes; ne pas interrompre une publication en pleine bascule |
| timeout-minutes | Durée maximale d'un job pour éviter les exécutions sans fin |

## Application portable, livraison adaptée au fournisseur

Conserver un contrat de livraison commun : commit source, paquet ou image, configuration requise, procédure de démarrage, test de santé, migrations et retour arrière. Les secrets et données durables ne font pas partie du paquet.

Le pipeline commun vérifie et construit. L'adaptateur de déploiement publie sur le fournisseur choisi. Un changement d'hébergement doit surtout modifier cet adaptateur et les variables/secrets, sans réécrire le domaine ni les tests. Un conteneur est une option si le fournisseur l'accepte, pas une garantie de compatibilité universelle.

Pour WHC, vérifier avant développement : support réel du backend retenu (notamment ASGI pour FastAPI), accès de déploiement, redémarrage, chemins autorisés et HTTPS. Pour tout nouveau fournisseur, valider le même contrat et refaire les tests de publication et de reprise.

## Sécurité du code applicatif

La sécurité du pipeline ne remplace pas celle du portail : autorisation par ressource, entrées validées, affichage sûr, protection des sessions, CSRF selon l'authentification choisie, requêtes paramétrées si SQL, contrôle de concurrence, idempotence, erreurs contrôlées et journaux sans secrets. Voir le [plan de sécurité applicatif](SECURITE.md).

## Critères de validation avant première publication

- Les contrôles code, documentation, YAML et sécurité s'exécutent réellement et bloquent la livraison en cas d'échec.
- Les PR non fiables ne reçoivent aucun accès d'hébergement et ne peuvent pas produire un artefact considéré comme autorisé pour la production.
- La branche et le commit publiés sont ceux autorisés et vérifiés; production ne reçoit pas un artefact provenant d'un push direct non autorisé.
- Staging et production ont des accès et des données distincts.
- La procédure de transfert, le test après publication et le retour arrière sont vérifiés dans un espace dédié.
- La disponibilité et l'activation des protections GitHub du dépôt privé sont vérifiées; ne pas annoncer une protection active si elle repose uniquement sur une convention.

## Sources officielles

- [GitHub Actions : utilisation sécurisée](https://docs.github.com/en/actions/reference/security/secure-use)
- [GitHub Actions : risques de pull_request_target](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target)
- [GitHub Actions : injections dans les scripts](https://docs.github.com/en/actions/concepts/security/script-injections)
- [GitHub Actions : syntaxe des workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
