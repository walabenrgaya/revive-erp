# ReVive — ERP de réparation, rachat et reconditionnement

Projet ERP de fin d'année — ISG Sousse (Mr. Wahbi Saied), Groupe 5.
Stack : **Odoo 19 Community**, **PostgreSQL 16** et **n8n**, lancés avec Docker Compose.

## Structure

```
revive-erp/
├── docker-compose.yml   # db (PostgreSQL 16), odoo (Odoo 19), n8n
├── .env.example         # variables à copier dans .env (jamais poussé)
├── config/odoo.conf     # configuration d'Odoo
├── custom_addons/       # modules Odoo : revive_base, revive_passport, revive_loyalty
├── workflows/           # workflows n8n exportés (.json)
└── docs/                # diagrammes, notes techniques, captures
```

## Prérequis

- Docker Desktop (lancé et actif)
- Git
- VS Code avec les extensions Docker et Python

## Installation

1. Cloner le dépôt :

   ```bash
   git clone https://github.com/walabenrgaya/revive-erp.git
   cd revive-erp
   ```

2. Créer le fichier des secrets à partir du modèle :

   ```bash
   cp .env.example .env
   ```

3. Démarrer les conteneurs :

   ```bash
   docker compose up -d
   docker ps        # db, odoo et n8n doivent être « Up »
   ```

4. Créer la base Odoo sur http://localhost:8069 :
   - Master Password : `master_password_123`
   - Database Name : `db_projet`
   - Email : `admin@projet.com` — Password : `admin`
   - **Cocher « Demo data »** (nécessaire pour les données de démo de `revive_base`)

5. Créer son compte n8n local sur http://localhost:5678.

## Travailler en équipe

```bash
git pull origin main
git checkout -b feature/nom-de-ma-tache
# ... développer ...
git add .
git commit -m "feat: description claire"
git push origin feature/nom-de-ma-tache
```

Puis ouvrir une Pull Request vers `main`. Personne ne pousse directement sur `main`.

## Équipe

| Membre | Rôle |
|---|---|
| Wala | Chef de projet, intégration, chatbot IA |
| Israa | Fondations Odoo (`revive_base`), formulaire, diagrammes |
| Oussema | Module `revive_passport` (logique) |
| Mohamed Aziz | Passeport : vues, QR code, page publique, tableau de bord |
| Nada | Module `revive_loyalty` |
| Amal | Workflow n8n 1 : diagnostic IA |
| Elaa | Workflow n8n 2 : reconditionnement |
