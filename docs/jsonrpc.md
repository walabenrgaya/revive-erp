# Test JSON-RPC entre n8n et Odoo

## Objectif
Ce workflow permet de tester la communication entre n8n et Odoo à travers JSON-RPC.

## Workflow n8n
Le workflow contient deux nœuds :
- **Manual Trigger** : démarre le workflow manuellement.
- **HTTP Request** : envoie une requête POST à Odoo.

## Configuration HTTP Request
- Method : POST
- URL : `http://odoo:8069/jsonrpc`
- Authentication : None
- Content-Type : `application/json`

## Requête JSON-RPC
La requête utilise le service `object` et la méthode `execute_kw` pour appeler `search_read` sur le modèle `product.template`.

Les champs demandés sont `name` et `list_price`, avec une limite de 5 produits.

## Résultat attendu
Odoo retourne une liste contenant jusqu'à 5 produits avec leurs noms et leurs prix.

## Conclusion
Ce test permet de vérifier la communication entre n8n et Odoo à travers JSON-RPC.