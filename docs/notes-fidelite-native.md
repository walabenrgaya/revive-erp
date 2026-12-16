# Tâche 5 — Étude du module Fidélité natif (Nada)

## Test réalisé
- Programme « Points ReVive (test) », type Cartes de fidélité
- Règle : 0,1 point par $ dépensé (= 1 point par 10)
- Récompense : 10 $ de remise sur la commande pour 100 points
- Commande S00037 (1 350 $) pour Joel Willis → 135 points
- Solde modifié à la main → 250 points
- Connecté en portail (Joel Willis) : la réduction -10 $ apparaît dans le panier ✅

## Modèles utiles
- loyalty.card : partner_id, program_id, points (float, modifiable), history_ids, order_id
- loyalty.history : card_id (requis), description (requis), issued, used, order_id, order_model
- loyalty.card.update.balance (assistant) : card_id, old_balance, new_balance, description (requis)
- loyalty.program / loyalty.rule / loyalty.reward : programme, règle de gain, récompense

## Conclusion pour revive_loyalty (tâche 17)
- Ajouter des points sur loyalty.card les rend utilisables dans le panier.
- Chaque mouvement natif crée une ligne loyalty.history.
- credit_points devra créer aussi une ligne loyalty.history (ou passer par l'assistant).