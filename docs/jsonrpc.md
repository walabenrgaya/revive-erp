# Odoo JSON-RPC from n8n

**Node:** HTTP Request, `POST http://odoo:8069/jsonrpc`, body type JSON.
(Inside Docker use `odoo`, never `localhost`.)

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

Args, in order: database, user id, password, model, method, positional args, keyword args.

For now the user id is 2 and the password is admin (the admin account).
After Task 10 we switch to the `n8n@revive.local` user and its API key.
Never write a real API key in this file.

If the response has an `error` key instead of `result`, the call failed.