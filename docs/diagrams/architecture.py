"""Schéma d'architecture ReVive (Docker Compose : Odoo 19, PostgreSQL 16, n8n + Gemini)."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

out = sys.argv[1]
plt.rcParams["font.family"] = "DejaVu Sans"
fig, ax = plt.subplots(figsize=(16.5, 10.4), dpi=150)
ax.set_xlim(0, 166); ax.set_ylim(0, 104); ax.axis("off")

INK, MUTED = "#1f2933", "#52606d"
ODOO, ODOO_BG = "#714b67", "#f6eff4"
DB, DB_BG = "#2f6f9f", "#eaf3fa"
N8N, N8N_BG = "#c2410c", "#fdf0e8"
EXT, EXT_BG = "#3f6212", "#f0f6e6"
USER_BG = "#f1f3f5"


def box(x, y, w, h, title, lines=(), edge=INK, face="white", title_size=13, lw=1.6, style="round,pad=0.4,rounding_size=1.6", ls="-", line_size=10.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=style, linewidth=lw, edgecolor=edge, facecolor=face, linestyle=ls))
    ax.text(x + w / 2, y + h - 2.6, title, ha="center", va="top", fontsize=title_size, fontweight="bold", color=edge)
    for i, line in enumerate(lines):
        ax.text(x + 2, y + h - 7.6 - i * 3.3, line, ha="left", va="top", fontsize=line_size, color=INK)


def arrow(p1, p2, label, color=INK, rad=0.0, lx=None, ly=None, both=False, size=9.6):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="<|-|>" if both else "-|>", mutation_scale=16,
                                 linewidth=1.8, color=color, connectionstyle=f"arc3,rad={rad}", shrinkA=2, shrinkB=2))
    if label:
        mx = lx if lx is not None else (p1[0] + p2[0]) / 2
        my = ly if ly is not None else (p1[1] + p2[1]) / 2
        ax.text(mx, my, label, ha="center", va="center", fontsize=size, color=color,
                bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="none"))


ax.text(83, 103, "Architecture technique de ReVive", ha="center", va="top", fontsize=18, fontweight="bold", color=INK)

# Utilisateurs
box(2, 54, 26, 27, "Client", ["Site et boutique", "Formulaire /diagnostic", "Portail /my/points", "Chatbot du site", "Scan du QR code"], edge=MUTED, face=USER_BG)
box(2, 16, 26, 27, "Personnel ReVive", ["Techniciens", "Gestionnaires", "Interface Odoo", "(réparations, stock,", "passeports, impact)"], edge=MUTED, face=USER_BG)

# Docker Compose
ax.add_patch(FancyBboxPatch((35, 4), 92, 84, boxstyle="round,pad=0.4,rounding_size=2", linewidth=1.6,
                            edgecolor="#9aa5b1", facecolor="#fbfcfd", linestyle=(0, (6, 4))))
ax.text(38, 86, "Docker Compose (un PC)", ha="left", va="top", fontsize=12, fontweight="bold", color=MUTED)

box(40, 40, 40, 42, "odoo : Odoo 19  (port 8069)", [
    "Modules ReVive :",
    "  • revive_base : socle, règles",
    "    d'automatisation, chatbot",
    "  • revive_passport : passeport,",
    "    QR, page publique, impact",
    "  • revive_loyalty : points,",
    "    niveaux, portail",
    "  • revive_website : habillage",
    "Modules natifs : site, CRM,",
    "ventes, réparation, stock…",
], edge=ODOO, face=ODOO_BG)

box(40, 8, 40, 22, "db : PostgreSQL 16", ["Base db_projet", "Volume odoo19-db-data", "(données conservées)"], edge=DB, face=DB_BG)

box(94, 40, 30, 42, "n8n  (port 5678)", [
    "Workflows :",
    "  • WF1 diagnostic IA",
    "  • WF1b acceptation",
    "  • WF2 reconditionnement",
    "  • Chatbot (3 outils)",
    "",
    "Utilisateur technique :",
    "  n8n@revive.local",
    "Clés : fichier .env et",
    "identifiants n8n",
], edge=N8N, face=N8N_BG)

# Services externes
box(136, 54, 28, 22, "Google Gemini", ["API d'IA (HTTPS)", "gemini-3.1-flash-lite", "photos, prix, fiche,", "chatbot"], edge=EXT, face=EXT_BG)
box(94, 8, 30, 20, "mailpit  (port 8025)", ["Boîte mail de démo :", "devis et offres de rachat,", "sans envoi sur Internet"], edge=EXT, face=EXT_BG)

# Flux
arrow((28, 72), (40, 72), "HTTP :8069", color=ODOO, ly=74.5)
arrow((28, 30), (40, 48), "Interface Odoo", color=ODOO, lx=30, ly=45.5)
arrow((15, 81.5), (109, 82.5), "Chatbot et lien d'acceptation (HTTP :5678)", color=N8N, rad=-0.2, lx=62, ly=94.5)
arrow((60, 40), (60, 30), "SQL :5432", color=DB, both=True, lx=66, ly=35)
arrow((80.5, 70), (94, 70), "", color=ODOO)
ax.text(87.2, 72.2, "webhooks", ha="center", va="bottom", fontsize=9.6, color=ODOO,
        bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="none"))
ax.text(87.2, 68, "WF1, WF2", ha="center", va="top", fontsize=8.6, color=ODOO)
arrow((94, 52), (80.5, 52), "", color=N8N)
ax.text(87.2, 54.2, "JSON-RPC", ha="center", va="bottom", fontsize=9.6, color=N8N,
        bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="none"))
ax.text(87.2, 50, "JSON-2", ha="center", va="top", fontsize=9.6, color=N8N,
        bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="none"))
arrow((124, 65), (136, 65), "HTTPS", color=EXT, ly=67.5)
arrow((109, 40), (109, 28), "SMTP", color=EXT, lx=114, ly=34)

# Légende
ax.text(134, 46, "Odoo → n8n : règles d'automatisation\nqui appellent les webhooks.\n\nn8n → Odoo : nœud Odoo (JSON-RPC)\net API JSON-2 d'Odoo 19.\nClé dans les identifiants n8n,\njamais dans un workflow.",
        ha="left", va="top", fontsize=9, color=MUTED, linespacing=1.6)

fig.savefig(out, bbox_inches="tight", facecolor="white")
print("ok", out)
