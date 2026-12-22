# Scénario de démonstration (tâche 29)

Durée : environ 12 minutes. Joué en entier le 20/12/2026 sur une copie de la base, avec les vrais workflows n8n et l'IA.
La répartition des rôles est une proposition, à valider par l'équipe.

## Avant de commencer (15 minutes avant)

1. Lancer `docker compose up -d`, puis ouvrir `http://localhost:8069` et `http://localhost:5678`.
2. Dans n8n, vérifier que les 4 workflows sont publiés : diagnostic, acceptation, reconditionnement, chatbot.
3. Envoyer une demande de diagnostic d'échauffement : le premier appel après le démarrage de n8n peut être perdu.
4. Vérifier que l'e-mail du devis arrive dans Mailpit, `http://localhost:8025` : il contient le bouton « J'accepte ». Garder cet onglet ouvert.
5. Garder les photos prêtes. Ouvrir les liens des e-mails sur le même ordinateur (adresses en `localhost`).
6. Préparer avant la démo un iPhone 12 racheté et reçu (numéro de série `SN-DEMO-1`), pour l'étape 5.

## Déroulé

| # | Qui | À faire | À voir | Attente |
|---|---|---|---|---|
| 1 | Wala | Présenter ReVive, l'accueil du site, la boutique | Prix en dinars, bloc « Notre impact » | - |
| 2 | Israa | `/diagnostic` : iPhone 12, 1 à 2 ans, « écran cassé après une chute », une photo | Opportunité créée dans le CRM | 12 s |
| 3 | Amal | Ouvrir l'exécution dans n8n, puis l'e-mail dans Mailpit, cliquer « J'accepte » | Panne et pièce trouvées par l'IA, devis de réparation, puis étape « Accepté » | 3 s |
| 4 | Amal | Même formulaire : Galaxy A54 très abîmé, deux photos | Cette fois une offre de **rachat** : la réparation n'est pas rentable | 13 s |
| 5 | Elaa | Réparation de `SN-DEMO-1` : grade A, batterie 100, démarrer, terminer | Téléphone publié dans la boutique avec prix, fiche IA et photo | 9 s |
| 6 | Oussema | Passeport de l'appareil dans Odoo | Historique : rachat, réparation, remise en vente | - |
| 7 | Mohamed Aziz | Page publique du passeport (QR code), tableau de bord d'impact | CO₂ économisé, aucun nom de client | - |
| 8 | Nada | Compte client : panier, « Obtenir » 10 DT, page « Mes points ReVive » | Remise appliquée, niveau Bronze | - |
| 9 | Wala | Chatbot : état d'une réparation avec le bon e-mail, puis avec un mauvais | Réponse exacte, puis refus | 6 s |

## Pièges connus

- **Première livraison** : Odoo affiche une fenêtre « SMS ». Choisir de désactiver les SMS ; le faire avant la démo.
- **Réparation client** : saisir le numéro de série dans l'ordre de réparation avant de le terminer, sinon pas de passeport.
- **Livraison de la pièce du devis** (`WH/OUT/...`) : ne pas la valider. L'ordre de réparation sort déjà la pièce du stock ; la valider la compterait deux fois.
- **TVA** : le devis d'un client sans pays affiche 15 %, le taux du plan comptable de démonstration.

## Plan B

- L'IA ne répond pas : montrer une exécution réussie dans l'historique de n8n. Sans réponse fiable (photo floue, par exemple), la demande passe en « Diagnostic manuel ». Chaque appel à l'IA est limité à 20 secondes (`N8N_AI_TIMEOUT_MAX`), avec plusieurs essais. Pour le reconditionnement, le téléphone est alors publié avec le prix de secours, environ 2 min 30 après la fin de la réparation : passer à l'étape suivante en attendant.
- Pas de connexion internet : le diagnostic, la fiche IA et le chatbot ne marchent pas ; tout le reste d'Odoo marche. Prévoir un partage de connexion.
- Une étape cassée ou un PC en panne : restaurer la sauvegarde de la veille, en 2 minutes. Le détail est dans [sauvegarde.md](sauvegarde.md).

## Résultats du test

| Parcours | Résultat |
|---|---|
| iPhone 12, écran cassé | Devis de 368 DT, pièce « Écran iPhone 12 », e-mail, acceptation |
| Galaxy A54 très abîmé | Offre de rachat de 153 DT, e-mail, acceptation |
| Photo floue | « Diagnostic manuel », aucun devis |
| Réparation terminée | Passeport « Rendu au client », points crédités |
| Reconditionnement terminé | Produit publié à 950 DT, 100 points au vendeur |
| Appareil irréparable | « Donneur », 4 pièces en stock, 30 points |
| Achat avec 100 points | 950 DT, puis 940 DT |
| Livraison | Passeport « Vendu » (corrigé pendant ce test) |
| Chatbot | État, points, passeport ; refus avec un mauvais e-mail |
