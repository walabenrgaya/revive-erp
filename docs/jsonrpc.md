# Appeler Odoo depuis n8n (JSON-RPC)

Modèle d'appel commun à tous les workflows ReVive. Rédigé par Amal et Elaa (tâche 6).

## Workflow de test

Fichier : `workflows/test-odoo.json` (n8n → Import from File).

Il contient deux nœuds :
- **Manual Trigger** : démarre le workflow à la main.
- **HTTP Request** : envoie la requête POST à Odoo.

## Configuration du nœud HTTP Request

- Method : `POST`
- URL : `http://odoo:8069/jsonrpc`
- Authentication : None
- Send Body : activé, Body Content Type : JSON, Specify Body : Using JSON

Dans Docker, on écrit toujours `odoo`, jamais `localhost` : n8n et Odoo sont dans deux conteneurs différents.

## Corps de la requête

```json
{
  "jsonrpc": "2.0",
  "method": "call",
  "params": {
    "service": "object",
    "method": "execute_kw",
    "args": ["db_projet", 2, "admin",
             "product.template", "search_read",
             [[]], {"fields": ["name", "list_price"], "limit": 5}]
  }
}
```

Les arguments de `args`, dans l'ordre :

1. la base de données (`db_projet`) ;
2. l'identifiant de l'utilisateur (`2`, l'administrateur) ;
3. son mot de passe (`admin`) ;
4. le modèle Odoo (`product.template`) ;
5. la méthode (`search_read`, `create`, `write`…) ;
6. les arguments positionnels (ici le filtre `[[]]`, qui veut dire « tout ») ;
7. les arguments nommés (ici les champs voulus et la limite).

Pour un autre appel, on ne change que les arguments 4 à 7.

## Résultat attendu

Odoo renvoie un objet avec une clé `result` qui contient jusqu'à 5 produits, chacun avec son `id`, son `name` et son `list_price`.

Si la réponse contient une clé `error` au lieu de `result`, l'appel a échoué : lire `error.data.message`.

## Identifiants

Pour l'instant, on utilise le compte administrateur local (utilisateur 2, mot de passe `admin`).
À la tâche 10, on passe à l'utilisateur `n8n@revive.local` et à sa clé d'API, rangée dans les identifiants n8n et dans `.env`.

Ne jamais écrire une vraie clé d'API dans ce fichier ni dans un workflow exporté.
