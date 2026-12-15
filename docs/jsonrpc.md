# JSON-RPC Odoo depuis n8n

**Nœud :** HTTP Request, `POST http://odoo:8069/jsonrpc`, corps de type JSON.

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

