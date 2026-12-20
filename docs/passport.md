# Passeport produit : modèles et champs

Module : `revive_passport`
Responsables : Oussema (back-end), Mohamed Aziz (front-end)

Les noms ci-dessous ne changent plus sans l'accord de toute l'équipe.

## 1. `revive.device.category` : catégorie d'appareil

| Champ | Type | Description |
|---|---|---|
| `name` | Char | Smartphone, ordinateur portable, tablette |
| `co2_saved_kg` | Float | kg de CO₂ économisés par appareil sauvé |
| `waste_saved_kg` | Float | kg de déchets évités par appareil sauvé |
| `source` | Char | Source du chiffre (Base Empreinte, ADEME) |

## 2. `revive.passport` : passeport

| Champ | Type | Description |
|---|---|---|
| `name` | Char, lié à `lot_id.name` | Numéro de série |
| `lot_id` | Many2one `stock.lot`, obligatoire | Appareil concerné |
| `product_id` | Many2one `product.product`, lié à `lot_id.product_id` | Modèle |
| `category_id` | Many2one `revive.device.category` | Catégorie |
| `token` | Char, unique, lecture seule | Jeton aléatoire de la page publique |
| `grade` | Selection | `A`, `B`, `C` |
| `battery_health` | Integer | 0 à 100 (%) |
| `state` | Selection | Voir ci-dessous |
| `event_ids` | One2many `revive.passport.event` | Historique |
| `co2_saved_kg` | Float, calculé et stocké | CO₂ économisé |
| `waste_saved_kg` | Float, calculé et stocké | Déchets évités |
| `qr_url` | Char, calculé | Adresse de l'image du QR code |
| `saved_date` | Datetime, calculé et stocké | Date de la remise en vente ou de la réparation qui a sauvé l'appareil (tableau de bord d'impact, tâche 25) |

Valeurs de `state` :

| Valeur | Libellé |
|---|---|
| `in_repair` | En atelier |
| `for_sale` | En vente |
| `sold` | Vendu |
| `donor` | Donneur |
| `returned` | Rendu au client |

## 3. `revive.passport.event` : événement

| Champ | Type | Description |
|---|---|---|
| `passport_id` | Many2one `revive.passport`, obligatoire | Passeport |
| `date` | Datetime | Date de l'événement |
| `event_type` | Selection | Voir ci-dessous |
| `description` | Text | Ce qui a été fait (sans donnée personnelle) |
| `part_ids` | Many2many `product.product` | Pièces utilisées |
| `partner_id` | Many2one `res.partner` | Propriétaire (jamais affiché en public) |

Valeurs de `event_type` :

| Valeur | Libellé |
|---|---|
| `diagnostic` | Diagnostic |
| `repair` | Réparation |
| `test` | Test |
| `resale` | Remise en vente |
| `buyback` | Rachat (`partner_id` = client vendeur) |
| `donor` | Classé donneur |

## 4. Champ ajouté sur `stock.lot`

| Champ | Type |
|---|---|
| `x_passport_id` | Many2one `revive.passport` |

## 5. Méthodes appelées par n8n (workflow 2, Elaa)

### Trouver le passeport à partir de `lot_id`

Le webhook envoie `lot_id` (l'identifiant de la fiche stock.lot, par exemple 15), pas l'identifiant du passeport. Il faut donc 2 appels :

1. Lire `x_passport_id` sur `stock.lot` :
   `"stock.lot", "read", [[lot_id], ["x_passport_id"]]`
   Réponse : `[{"id": 15, "x_passport_id": [7, "SN-0001"]}]`. L'identifiant du passeport est `7`.
2. Appeler la méthode sur ce passeport :
   `"revive.passport", "get_passport_data", [[7]]`

Si `x_passport_id` vaut `false`, l'appareil n'a pas de passeport : le workflow passe par sa branche d'erreur.

### Méthodes

- `get_passport_data()` : renvoie les données du passeport
- `mark_for_sale(product_tmpl_id)` : état `for_sale` + événement `resale`
- `mark_as_donor()` : état `donor` + événement `donor`
- `wf2_publish(product_tmpl_id)` (tâche 26) : sort l'ancien numéro de série du stock, crée le nouveau (`<ancien>-R`) avec le même passeport et une quantité de 1, ajoute le QR code et le lien à la fiche, publie le produit et appelle `mark_for_sale`
- `wf2_donate(part_ids)` (tâche 26) : sort l'appareil du stock, ajoute 1 exemplaire de chaque pièce et appelle `mark_as_donor`

Le workflow 2 appelle `wf2_publish` ou `wf2_donate`. Chacune fait tout dans une seule transaction et refuse un appareil déjà traité depuis son dernier rachat.

### Exemple de réponse de `get_passport_data` (valeurs fictives)

```json
{
  "serial": "SN-0001",
  "model": "iPhone 12",
  "category": "Smartphone",
  "grade": "A",
  "battery": 89,
  "co2_saved_kg": 50.0,
  "waste_saved_kg": 0.2,
  "events": [
    {
      "date": "2026-12-16 10:00:00",
      "type": "buyback",
      "description": "Appareil racheté",
      "parts": []
    },
    {
      "date": "2026-12-17 15:30:00",
      "type": "repair",
      "description": "Écran remplacé",
      "parts": ["Écran iPhone 12"]
    }
  ],
  "public_url": "/passport/JETON",
  "qr_url": "/report/barcode/?barcode_type=QR&value=...",
  "seller_partner_id": 42
}
```

`seller_partner_id` sert uniquement à créditer les points. Il ne doit jamais apparaître sur la page publique ni dans le chatbot.

## 6. Décisions prises en réunion

- État du passeport quand un appareil **client** est réparé et rendu : `returned`
- États qui comptent dans le CO₂ économisé : `for_sale`, `sold` et `returned`
## 7. Champs visibles sur la page publique `/passport/<token>`

Accessible sans connexion, via le QR code collé sur l'appareil.

| Affiché | Champ source | Remarque |
|---|---|---|
| Numéro de série | `name` | Seulement les 4 derniers caractères (ex. ••••••3F2A) |
| Modèle | `product_id` | |
| Grade | `grade` | |
| Batterie (%) | `battery_health` | |
| Historique | `event_ids` : `date`, `event_type`, `description`, `part_ids` | **Sans** `partner_id` |
| CO₂ économisé | `co2_saved_kg` | |
| QR code | `qr_url` | |

Propriétaires : affichés comme « Propriétaire 1, 2… » si besoin, jamais avec nom ni e-mail.

Jamais affichés publiquement : `partner_id`, `seller_partner_id`, nom ou e-mail d'un client, et tout ce qui est renvoyé à n8n pour les points.

## 8. Création, rachat et tests (tâche 18)

- Un passeport est créé seulement pour un produit suivi par numéro de série **et** rangé dans une catégorie d'appareil (Smartphone, Ordinateur portable, Tablette). Une pièce détachée n'en a pas.
- Une réception déjà terminée n'est jamais traitée deux fois.
- Un appareil racheté revient à l'état `in_repair`, même s'il était `sold` ou `returned` : il ne compte plus dans le CO₂ économisé jusqu'à sa remise en vente.

Lancer les tests sur une base neuve (jamais sur `db_projet`) :

```bash
docker compose exec odoo odoo -d test_passport_t18 --load-language fr_FR --stop-after-init --no-http
docker compose exec odoo odoo -d test_passport_t18 --with-demo -i revive_website --stop-after-init --no-http
docker compose exec odoo odoo -d test_passport_t18 -u revive_passport --test-tags /revive_passport --stop-after-init --http-port 8070
```
