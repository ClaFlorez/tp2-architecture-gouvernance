# Vérification du TP2

| Comportement demandé | Vérification |
| --- | --- |
| Création valide et invalide | `test_creation_valid_and_invalid` |
| Transition interdite, fermeture refusée et demande fermée protégée | `test_transition_and_supervisor_only_closing` |
| Demande inexistante et restrictions de lecture | `test_read_missing_and_scope` |
| Doublon de création, de note et concurrence | `test_duplicate_creation_and_note`, `test_parallel_duplicate_has_one_effect` |
| Panne pendant la sauvegarde, aucun effet partiel et reprise | `test_storage_error_is_atomic_and_retryable` |
| Attachement à l’équipe et capacité explicite de notes | `test_team_and_explicit_internal_permission` |
| Contrôle d’affectation et identité fiable | `test_assign_requires_an_agent_and_supervisor`, `test_auth_and_client_fields` |
| Erreur 503 visible, accès refusé et parcours de bout en bout | `frontend/tests/portal.spec.js` |

Le workflow [CI du portail](../.github/workflows/ci.yml) est déclenché par push, pull request et lancement manuel. Il installe les dépendances, contrôle le format, exécute Ruff, ESLint et l’audit npm, vérifie l’API, compile Python, construit React, puis joue le scénario réel dans Chromium. L’échec d’une étape obligatoire fait échouer le job `verification`.

Git conserve les commits et l’historique. Le service CI exécute les contrôles sur une révision donnée. Pour bloquer effectivement la fusion d’une modification défectueuse dans GitHub, rendre `verification` obligatoire sur la branche cible et exiger une pull request. La configuration de protection du dépôt et de WHC est à confirmer par la responsable du dépôt. Le workflow du TP ne publie aucun site et n’utilise aucun secret d’hébergement.

La [sortie locale des contrôles](RESULTATS-CI.txt) enregistre les vérifications effectuées pour la remise. Le workflow GitHub Actions est prêt à exécuter après publication de la branche. La preuve locale et l’exécution hébergée sont deux preuves distinctes.
