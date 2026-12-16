# Modèles du passeport ReVive

## revive.device.category (catégorie d'appareil)
- name : Char
- co2_saved_kg : Float
- waste_saved_kg : Float
- source : Char (ex. Base Empreinte ADEME)

## revive.passport (passeport produit)
- name : Char (lié au numéro de série)
- lot_id : Many2one stock.lot
- product_id : Many2one product.product (lié)
- category_id : Many2one revive.device.category
- token : Char (unique, lien public et QR code)
- grade : Selection (A, B, C)
- battery_health : Integer (0 à 100)
- state : Selection (in_repair, for_sale, sold, donor)
- event_ids : One2many revive.passport.event
- co2_saved_kg : Float (calculé)
- waste_saved_kg : Float (calculé)
- qr_url : Char (calculé)

## revive.passport.event (événement)
- passport_id : Many2one revive.passport
- date : Datetime
- event_type : Selection (diagnostic, repair, test, resale, buyback, donor)
- description : Text
- part_ids : Many2many (pièces détachées)
- partner_id : Many2one res.partner (propriétaire concerné)

## Règles
- La page publique ne montre jamais de nom ni d'e-mail de propriétaire.
- Les champs partagés ne changent plus de nom sans accord de l'équipe.

## Points à valider avec Oussema
- [ ] Propriétaire d'un événement de rachat (le client vendeur)
- [ ] Champs visibles sur la page publique
