# Sauvegarde, restauration et plan B (tâche 30)

## Faire une sauvegarde

Depuis le dossier `revive-erp`, Docker lancé :

```powershell
powershell -ExecutionPolicy Bypass -File scripts\sauvegarde.ps1
```

Le script crée `..\sauvegardes\revive-<date>_<heure>\` en 30 secondes environ (23 Mo) :

| Fichier | Contenu |
|---|---|
| `db_projet.zip` | Base Odoo et ses fichiers : photos, QR codes, pièces jointes |
| `n8n-data.tgz` | n8n complet : workflows publiés, identifiants, historique des exécutions |
| `workflows\` | Les workflows en JSON, lisibles |
| `config\` | `.env` et `odoo.conf` |
| `LISEZMOI.txt` | Date, commit du code et commande de restauration |

n8n est arrêté quelques secondes pendant la copie, puis relancé.

**Ce dossier contient les mots de passe et les clés API.** Il va sur la clé USB, jamais dans Git
ni dans le groupe.

Quand sauvegarder : après chaque changement de la base de démo, et la veille de la soutenance,
après la dernière répétition réussie.

## Restaurer, sur ce PC ou sur un autre

Sur un autre PC, il faut d'abord Docker Desktop et Git, puis :

```powershell
git clone https://github.com/walabenrgaya/revive-erp.git
cd revive-erp
docker compose pull
```

`docker compose pull` télécharge les images (environ 2 Go) : le faire à l'avance, avec une bonne
connexion. Ensuite, avec la clé USB branchée :

```powershell
powershell -ExecutionPolicy Bypass -File scripts\restauration.ps1 -Dossier "E:\revive-2026-12-21_1352"
```

Le script copie `.env` et `odoo.conf` s'ils manquent, remplace la base `db_projet` et tout n8n par
la sauvegarde, puis démarre les conteneurs. Il n'y a rien à reconfigurer : pas de compte n8n à
créer, pas de clé à saisir.

Test du 21/12/2026, sur un clone vierge avec ses propres conteneurs : restauration en 72 secondes.
Les 70 produits, 10 passeports, 6 ordres de réparation et 808 fichiers étaient là. Les 4 workflows
étaient publiés, et le chatbot a répondu, ce qui prouve que les identifiants marchent.

## Plan B pendant la démo

| Problème | Ce que nous faisons |
|---|---|
| L'IA ne répond pas ou répond lentement | Montrer l'exécution réussie dans n8n (onglet « Executions »). Les workflows ont aussi un plan de secours : diagnostic manuel, prix calculé sur les ventes passées. |
| Pas d'internet | Partage de connexion d'un téléphone. Sans internet, tout Odoo marche ; seuls le diagnostic IA, la fiche IA et le chatbot s'arrêtent. |
| Une étape de la démo est cassée | Restaurer la sauvegarde de la veille (2 minutes), puis reprendre l'étape. |
| Le PC de démo ne marche plus | Restaurer la sauvegarde sur un PC de secours préparé à l'avance (images déjà téléchargées). |
| Rien ne marche | Passer la vidéo du scénario complet, enregistrée la veille. |

## Ce qui va sur la clé USB

- [ ] Le dossier de sauvegarde le plus récent
- [ ] La vidéo du scénario complet (5 minutes, `docs/scenario-demo.md`)
- [ ] Le rapport en Word et en PDF
- [ ] La présentation
- [ ] Les captures des exécutions réussies dans n8n
