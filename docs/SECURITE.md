# Plan de sécurité du portail

Statut : exigences et propositions de conception. Aucun contrôle décrit ici n'est encore implémenté ou vérifié. Une protection absolue contre toute intrusion ne peut pas être garantie.

## Objectifs et données à protéger

Protéger la confidentialité des demandes et notes internes, l'intégrité des états et affectations, et la disponibilité du portail. Protéger aussi les comptes, les sessions, les secrets et la chaîne de livraison GitHub/CI. Utiliser des données fictives pour le TP.

## Menaces et protections prévues

| Menace | Exemple dans le portail | Mesures à concevoir et vérifier |
| --- | --- | --- |
| Accès à la demande d'autrui (IDOR/BOLA) | Changer un identifiant pour lire une autre demande | Autorisation côté serveur pour chaque opération et chaque ressource; filtrage des listes; refus par défaut |
| Élévation de privilèges | Un agent se présente comme superviseur | Identité et rôles issus d'une source de confiance; ne pas accepter actor_id ou role du client comme preuve d'autorisation |
| Modification de champs protégés | Envoyer owner_id ou status lors d'une création | Schémas d'entrée explicites, champs autorisés limités, valeurs sensibles fixées par le serveur |
| Vol de compte | Mot de passe réutilisé ou tentatives automatisées | Choisir une authentification maintenue; si mots de passe locaux, hachage adapté avec Argon2id; limites de tentatives et réponses non révélatrices; MFA à prévoir pour les comptes privilégiés d'un déploiement réel |
| Vol ou fixation de session | Réutiliser une session après déconnexion | Sessions expirantes et révocables; rotation à la connexion; pour une solution par cookies, HttpOnly, Secure en HTTPS et SameSite adapté; tests de déconnexion |
| XSS | Une description est interprétée comme un script | Afficher les contenus en texte; éviter l'injection de HTML; encodage selon le contexte et CSP adaptée |
| Injection SQL ou de commandes | Un champ devient une instruction technique | Requêtes SQL paramétrées si SQL est ajouté; aucune exécution de commande construite à partir d'entrées utilisateur; validation serveur |
| CSRF | Un site tiers provoque une modification avec la session de la victime | Pour une authentification par cookies : protection CSRF, vérification d'origine et SameSite en défense complémentaire; aucune modification via GET |
| Interception réseau | Lecture des échanges sur le réseau | HTTPS pour tout déploiement réseau; configuration TLS au niveau de l'hébergement; aucun secret dans les URL |
| Saturation et déni de service | Multiplication de requêtes ou contenus énormes | Limites de taille, pagination, délais et quotas; limitation de débit; protection réseau complémentaire si exposition publique |
| Répétition et concurrence | Deux ordres identiques ou deux changements simultanés | Idempotence liée à l'acteur et l'opération, vérification du contenu; contrôle de concurrence; cohérence atomique entre mutation et résultat enregistré; réautoriser toute répétition |
| Fuite de données | Notes internes présentes dans une réponse masquée seulement à l'écran | Réponses filtrées côté serveur; erreurs sans détails internes; journaux sans mots de passe, jetons ou contenu confidentiel inutile |
| Dépendance ou pipeline compromis | Bibliothèque vulnérable ou secret exposé dans un workflow | Dépendances verrouillées et contrôlées; permissions CI minimales; actions tierces épinglées à un commit vérifié; secrets hors Git; vérification des alertes disponibles |
| Exploitation d'une panne | Échec du contrôle des permissions laissant passer une action | Refuser l'accès si l'autorisation ne peut pas être vérifiée; erreurs contrôlées; aucune sauvegarde partielle présentée comme réussie |
| Phishing ou poste compromis | Un utilisateur transmet ses accès | MFA et sensibilisation; mises à jour du poste; révocation de session; l'application seule ne supprime pas ce risque |

L'import d'URL et les pièces jointes ne sont pas prévus dans le périmètre initial. S'ils sont ajoutés, étudier explicitement SSRF, traversée de chemins et téléversements dangereux avant leur développement.

## Première étape : décisions à documenter

1. Définir précisément qui peut créer, lire, lister, affecter, changer un état et lire ou écrire une note.
2. Définir les droits sur chaque demande : propriété, affectation et rôle. Être connecté ne suffit pas.
3. Choisir le mécanisme d'authentification et de session avant l'implémentation. Un sélecteur de rôle dans la démonstration n'est pas une authentification réelle.
4. Définir la source de confiance de l'identité, l'emplacement de l'autorisation et les réponses aux refus.
5. Décrire la transaction, l'idempotence et les limites du stockage en mémoire, notamment après redémarrage ou avec plusieurs processus.
6. Prévoir les événements d'audit : acteur, opération, ressource, résultat, date et identifiant de corrélation; restreindre l'accès aux journaux.

## Vérifications de sécurité à ajouter pendant le développement

- Une personne non authentifiée ne peut pas utiliser une opération protégée.
- Un utilisateur ne peut pas consulter ou modifier une demande hors de son périmètre, y compris via liste ou répétition de commande.
- Un agent ne peut pas fermer une demande en forgeant son rôle ou l'identité d'un superviseur.
- Une note interne n'apparaît jamais dans la réponse API d'un utilisateur non autorisé.
- Les champs protégés ne peuvent pas être imposés par le client.
- Une description ressemblant à du code est affichée sans exécution.
- Les sessions expirées ou révoquées sont refusées, si des sessions sont retenues.
- Les requêtes sans protection CSRF valide sont refusées lorsque cette protection est requise.
- Les commandes répétées et concurrentes respectent les règles et les permissions.
- Un échec d'autorisation ou de persistance ne contourne pas les protections et ne divulgue pas de détails internes.
- Les limites de taille et de débit prévues sont testées; aucun secret n'est versionné.

## Avant une éventuelle mise en ligne

Vérifier HTTPS, configuration de production sans debug, origines CORS explicites, en-têtes de sécurité, permissions minimales des services, gestion des secrets, supervision et sauvegardes avec restauration testée si stockage durable. CORS limite certains accès des navigateurs : il ne remplace jamais l'authentification ni l'autorisation.

Ne pas annoncer MFA, protections de branche, alertes, analyse de secrets ou protection DDoS comme actifs avant vérification réelle de leur configuration et de leur disponibilité. Le déploiement n'est pas obligatoire pour le TP.

## Références

- [OWASP Top 10:2025](https://top10.owasp.org/)
- [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
