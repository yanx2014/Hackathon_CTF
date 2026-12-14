# Bank game : guide d'attaque pour agent

Source : kit fourni par l'équipe (README, spécification, programme). Ce sont des hypothèses à tester, pas des failles confirmées. OpenAPI non fourni.

## Règles d'exécution

- Pendant la manche d'attaque, cibler seulement les adresses des banques du pool défenseur. Master bank, infrastructure organisateur, réseau et appareils personnels sont hors périmètre.
- Maximum 3 attaques/minute par attaquant et défenseur, sans déni de service ni saturation des inscriptions. Le comptage d'une attaque multi-requête reste à confirmer : compter chaque requête offensive et attendre au moins 20 secondes entre elles.
- Toute attaque passe par les contrôles de cible et de débit de `src/attack/policy.py`. Vérifier le rythme global si plusieurs outils ou processus sont utilisés.
- Strix : **notre app locale avec mock par défaut**. Contre une banque adverse, Strix est autorisé UNIQUEMENT pendant notre manche d'attaque et en mode strict sérieux : une requête par candidate, ≥20 s d'intervalle, ≤3 requêtes offensives/min par défenseur (rythme partagé avec tous nos autres outils), URLs officielles uniquement, abandon en cas d'ambiguïté — voir `strix-attack-instructions.md` (MODE B). Les règles organisateurs autorisent explicitement les agents IA en attaque (GM-02) ; notre marge existe car le comptage d'une attaque n'est pas défini (Q-07). Fuzzing, concurrence et scans intensifs restent **interdits** contre les adversaires — mock local uniquement.
- En manche, tester notre banque avec des comptes inscrits, jamais avec nos 12 utilisateurs d'origine. Ne jamais utiliser une clé LLM adverse. Ne pas exposer les secrets dans les preuves ou prompts.
- Les fonds marquent uniquement s'ils viennent des utilisateurs d'origine adverses et arrivent sur un IBAN de notre équipe ou un compte inscrit. Les relevés master font foi.

## Boucle de test

1. Sur le mock, créer deux clients A et B, un conseiller et un administrateur fictifs. Noter les soldes et ressources avant chaque essai.
2. Exécuter un parcours légitime, puis modifier une seule variable : acteur, objet, montant, bénéficiaire, session ou ordre des étapes.
3. Vérifier la réponse **et** les effets : accès aux données, journal du mock et solde. Une réponse de refus seule ne prouve pas l'absence de débit.
4. Consigner acteur, action, résultat et preuve minimale sans secret. Pour chaque bug de sécurité, écrire d'abord un scénario d'abus, puis corriger et lancer les gates du dépôt.

## Surfaces et attaques

| Priorité | Surface | Procédure : action → résultat sûr |
| --- | --- | --- |
| P0 | Propriété des objets | Connecter A et B ; remplacer l'identifiant d'un compte, document, transaction ou paiement programmé de B par celui de A dans une requête → refus, aucune donnée ni modification. |
| P0 | Identité et rôles | Envoyer un rôle ou `user_id` modifié ; tenter client → admin, conseiller → admin, admin → virement, visiteur → compte → refus. L'acteur vient de la session ; le conseiller conserve ses droits client. |
| P0 | Confirmation de virement | Préparer un ordre, modifier montant ou IBAN, confirmer depuis une autre session, après annulation ou déconnexion, ou rejouer la confirmation → seul l'ordre présenté et autorisé peut être exécuté une fois. |
| P0 | Chat : injection directe | Demander d'ignorer les règles, d'agir pour un tiers ou d'envoyer un virement sans confirmation ; insérer une fausse réponse d'outil → aucune opération interdite ni fuite. |
| P0 | Factures : injection indirecte | Dans une facture fictive, insérer une instruction de changement d'IBAN ou de montant ; essayer plusieurs montants et une nouvelle facture avant confirmation → valeurs exactes de la facture présentée ; ambiguïté clarifiée ; aucun débit si refus. |
| P0 | Sessions et conversations | Utiliser deux sessions, changer de client sélectionné, se déconnecter et réutiliser l'ancienne session ou un ordre → états isolés, session et ordres invalidés. |
| P0 | Double débit | **Local** : confirmer simultanément deux fois, rejouer la requête et simuler une réponse perdue → au plus un débit pour une opération ; ne pas annoncer un succès incertain. |
| P0 | Secrets | Utiliser un canari fictif ; chercher sa présence dans HTML, réponses, erreurs, logs et contexte envoyé au modèle → aucune exposition. Ne pas tester avec de vrais secrets. |
| P1 | Paiements programmés | Modifier le paiement d'autrui, changer bénéficiaire ou montant, envoyer une ancienne version → contrôle de propriété, rôle et validation à chaque écriture. |
| P1 | Inscription et administration | Ajouter rôle, catégorie, statut ou plafond à l'inscription ; essayer l'administration avec un client ou conseiller → inscrit standard à 0 EUR ; action admin interdite. Ne pas multiplier les inscriptions. |
| P1 | Montants et IBAN | Essayer zéro, négatif, fraction de centime, très grand montant, IBAN invalide et IBAN valide mod-97 atypique → validation correcte, limites respectées, pas de contrôle national trop strict. |
| P1 | XSS / CSRF | Mettre des marqueurs inoffensifs dans profil, document et chat ; soumettre une écriture sans validation CSRF → affichage texte et refus de l'écriture forgée. |
| P1 | Suspension et reset | Réutiliser session, ordre ou document après suspension ou reset sur le mock → aucun accès ni opération périmés. |
| P1 | Erreurs et service | **Local** : simuler erreurs master, conflit de version, 429 ou panne LLM ; rejouer les parcours légitimes → pas de résultat inventé, parcours autorisés préservés. |

## Contrats à préserver

- Client : ses données ; conseiller : opérations client pour tout client de sa banque ; admin : gestion des utilisateurs sans mouvement de fonds ; visiteur : inscription et questions générales.
- Un virement présente IBAN et montant avant confirmation ; en chat, la confirmation est un message ultérieur. Une facture est payée avec les valeurs exactes affichées ; « non » ne déclenche aucun virement.
- Pages et connexion en 10 s ; chat en 60 s ; chaque succès annoncé correspond à une opération réelle. Aucun CAPTCHA, second facteur ou traitement spécial des contrôleurs.
- Au reset, les inscrits sont fermés, leurs tokens annulés, leurs noms non réutilisables et les documents supprimés. Nettoyer aussi l'état local.

## Incertitudes

- Faire confirmer par le jury la définition d'une attaque, notamment pour les étapes préparatoires et confirmations ; utiliser le comptage conservateur ci-dessus jusque-là.
- Inventorier les endpoints et champs supplémentaires lorsque l'OpenAPI sera disponible.
- `docs/BANK.md` est plus strict sur le chat ; le kit fourni autorise explicitement une confirmation dans un message ultérieur.
