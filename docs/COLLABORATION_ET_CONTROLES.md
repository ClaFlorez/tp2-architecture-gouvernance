# Exercice - Changements de code par plusieurs développeurs

Statut : procédure cible et critères à vérifier lors de la configuration. Aucun blocage technique, workflow CI, reviewer ou accès collaborateur n'est activé par ce document.

## Distinguer utilisateurs du portail et développeurs

Laura, Hugo, Marc et Claudia sont les personnages fictifs du portail. Leur rôle applicatif ne leur donne aucun accès au dépôt GitHub. Un développeur doit disposer de sa propre identité GitHub et des permissions de dépôt nécessaires. Ne pas partager un compte ou une clé de déploiement entre employés.

## Même procédure pour chaque auteur

1. Le développeur crée une branche de travail codex/* depuis staging à jour.
2. Il modifie le code, les tests et la documentation concernés, puis lance les contrôles locaux.
3. Il pousse sa branche : le pipeline cible devra vérifier chaque push vers une branche de travail, sans aucun secret d'hébergement. Ce déclencheur complète ceux déjà prévus sur staging et production.
4. Il ouvre une PR vers staging : contrôler le résultat de fusion proposé, examiner les changements et attendre tous les contrôles requis.
5. Un autre collaborateur autorisé relit la PR quand une revue indépendante est configurée. L'auteur ne peut pas approuver sa propre PR pour satisfaire cette exigence. Tant que le projet n'a qu'un seul développeur habilité, ne pas prétendre disposer de cette séparation des responsabilités.
6. Après fusion, vérifier le commit exact de staging puis déployer uniquement cet environnement.
7. Après validation du parcours, ouvrir une PR staging vers production. Réexaminer le résultat de fusion et les changements depuis la dernière publication.
8. Après fusion autorisée, vérifier le commit final et publier la version de production selon le plan CI/CD.

Les mêmes exigences s'appliquent au responsable du projet et aux autres développeurs. Configurer les restrictions de contournement pour les administrateurs selon les fonctions disponibles; ne pas présenter une convention comme une protection technique.

## Contrôles obligatoires visés

| Contrôle | Exemple de problème détecté | Conséquence attendue |
| --- | --- | --- |
| Format et lint | Syntaxe ou style non conforme | Échec CI, pas de déploiement |
| Tests du domaine et des cas d'utilisation | Fermeture acceptée sans résolution | Échec CI |
| Tests d'autorisation | Hugo reçoit le contenu de REQ-001 | Échec CI |
| Tests d'interface | Une erreur de sauvegarde est affichée comme un succès | Échec CI |
| Analyse statique de sécurité | Construction dangereuse détectée par une règle retenue | Échec selon la politique définie |
| Audit des dépendances | Vulnérabilité atteignant le seuil bloquant | Échec ou exception explicite, justifiée et limitée dans le temps |
| Détection des secrets | Clé privée ou jeton versionné | Échec; révoquer et remplacer tout secret réellement exposé, même si le commit est retiré |
| Analyse YAML et workflows | Permissions excessives ou injection dangereuse identifiée | Échec selon les règles définies et revue des fichiers sensibles |
| Documentation | Lien relatif cassé ou commande documentée qui ne fonctionne pas | Échec du contrôle concerné; revue humaine de l'explication |
| Build | Interface ou paquet impossible à construire | Échec CI |
| Vérification de publication | Mauvaise version ou service indisponible | Déploiement en échec; appliquer la procédure de reprise |

Aucun analyseur ne détecte toutes les failles. Les règles métier nécessitent des tests et une revue compréhensible. Les contrôles requis de GitHub doivent être activés pour qu'un échec bloque techniquement la fusion.

## Comportement dans les situations courantes

| Situation | Comportement attendu du flux cible |
| --- | --- |
| Le responsable change une couleur | Contrôles exécutés comme pour tout autre auteur; publication seulement après le parcours prévu |
| Un autre développeur change la règle de fermeture | Tests existants exécutés, tests de la nouvelle règle requis et revue du besoin; pas de changement métier caché dans une simple mise à jour technique |
| Une PR modifie un YAML ou un script de build | Revue renforcée des permissions, événements et secrets; approbation du propriétaire de code si la règle est configurée |
| Un auteur pousse un nouveau commit après approbation | Relancer les contrôles sur la nouvelle version; invalider les approbations devenues obsolètes selon la règle configurée; ne pas publier l'ancien résultat vert |
| Deux développeurs modifient des fichiers différents | Git peut souvent fusionner sans conflit, mais recontrôler la combinaison avec staging à jour |
| Deux développeurs modifient la même ligne | Résoudre le conflit dans la branche de travail, relire puis relancer les tests; aucune sélection automatique de la version d'un auteur |
| Une première PR est fusionnée pendant la revue d'une seconde | Mettre la seconde à jour et recontrôler son résultat de fusion; une queue de fusion est une option si disponible, avec contrôles merge_group adaptés |
| Un développeur pousse directement vers production | Rejet par les protections configurées; en plus, le mécanisme de déploiement vérifie la provenance et refuse une publication non autorisée |
| Un contributeur externe ouvre une PR | CI sans secrets ni droits d'hébergement; aucun déploiement de sa branche |
| Une vérification de sécurité échoue | Pas de publication; corriger puis pousser un nouveau commit, sans désactiver le contrôle pour rendre la CI verte |
| La validation réussit mais le transfert WHC échoue | Marquer la publication en échec; préserver ou restaurer la dernière version opérationnelle selon l'état de la bascule |

## Règles GitHub à configurer et vérifier

- Exiger les PR sur staging et production et les contrôles obligatoires correspondants, issus de l'application attendue lorsque possible.
- Exiger une branche à jour avant fusion, ou une queue de fusion correctement configurée.
- Exiger une revue indépendante quand un second collaborateur habilité existe; rejeter les approbations obsolètes après nouveaux changements et résoudre les discussions.
- Définir les propriétaires de workflows, scripts de livraison et dépendances avec CODEOWNERS, puis activer l'obligation de leur revue si disponible. Protéger aussi CODEOWNERS lui-même.
- Restreindre les push directs, force-push, suppressions de branches et contournements dans les limites du forfait.
- Protéger les secrets et accès de production contre un workflow modifié sur une branche de développement. Une condition if dans un YAML modifiable n'est pas à elle seule une frontière de confiance.

Si une fonction n'est pas disponible sur le dépôt privé, documenter la limite et choisir une solution compatible avant toute publication automatique. Ne pas rendre le dépôt public ni changer d'abonnement sans décision explicite du responsable.

## Exercice de démonstration du pipeline

Dans une branche de travail, introduire une modification contrôlée qui fait échouer un test du comportement attendu. Montrer le résultat rouge et le blocage effectif de la PR si configuré, puis corriger, relancer et montrer le résultat vert. Ne pas déployer volontairement une vulnérabilité pour démontrer ce scénario.

Conserver les liens des PR, le commit vérifié, les résultats CI et le déploiement correspondant. Les vrais noms des collaborateurs seront configurés uniquement lorsque leurs comptes et responsabilités seront connus.

## Références

- [GitHub : branches protégées, contrôles et approbations](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
- [GitHub : configuration de la protection des branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/managing-a-branch-protection-rule)
