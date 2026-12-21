# ReVive — ERP de réparation, rachat et reconditionnement

Projet ERP de fin d'année — ISG Sousse (Mr. Wahbi Saied), Groupe 5.
Stack : **Odoo 19 Community**, **PostgreSQL 16** et **n8n**, lancés avec Docker Compose.

## Structure

```
revive-erp/
├── docker-compose.yml   # db (PostgreSQL 16), odoo (Odoo 19), n8n, mailpit
├── .env.example         # variables à copier dans .env (jamais poussé)
├── config/odoo.conf.example  # à copier en config/odoo.conf (jamais poussé)
├── custom_addons/       # modules Odoo : revive_base, revive_passport, revive_loyalty, revive_website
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

2. Créer les deux fichiers de configuration à partir des modèles :

   ```bash
   cp .env.example .env
   cp config/odoo.conf.example config/odoo.conf
   ```

   Dans `.env`, remplir `POSTGRES_PASSWORD` (obligatoire) et les clés API.
   Dans `config/odoo.conf`, choisir son propre `admin_passwd`.
   Ces deux fichiers restent sur l'ordinateur : Git les ignore.

3. Démarrer les conteneurs :

   ```bash
   docker compose up -d
   docker ps        # db, odoo, n8n et mailpit doivent être « Up »
   ```

4. Créer la base Odoo sur http://localhost:8069 :
   - Master Password : la valeur de `admin_passwd` dans `config/odoo.conf`
   - Database Name : `db_projet`
   - Email : `admin@projet.com` — Password : `admin`
   - Language : French — Country : Tunisia
   - **Cocher « Demo data »** (nécessaire pour les données de démo de `revive_base`)

5. Installer le module `revive_website` : il installe tous les autres, règle la devise en
   dinars tunisiens (TND) et prépare la boutique.

   ```bash
   docker compose exec odoo odoo -d db_projet -i revive_website --stop-after-init --no-http
   ```

6. Créer son compte n8n local sur http://localhost:5678.

7. Relier les e-mails de n8n à Mailpit, la boîte mail de démonstration. Dans n8n, ouvrir
   l'identifiant SMTP du nœud « Envoyer e-mail » (workflow 1) et mettre :
   - Host : `mailpit` — Port : `1025`
   - User et Password : vides — SSL/TLS : désactivé

   Les e-mails s'affichent sur http://localhost:8025. Aucun ne part sur Internet.

## Sauvegarde et plan B

```powershell
powershell -ExecutionPolicy Bypass -File scripts\sauvegarde.ps1
```

Restauration sur un autre PC, contenu de la sauvegarde et plan B de la démo :
[docs/sauvegarde.md](docs/sauvegarde.md).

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
