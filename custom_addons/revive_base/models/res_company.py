from odoo import api, models
from odoo.tools import SQL

# Tables qui décrivent les devises elles-mêmes : elles ne portent pas de montant
CURRENCY_TABLES = (
    "res_country",
    "res_currency_rate",
    "payment_method_res_currency_rel",
    "payment_currency_rel",
)


class ResCompany(models.Model):
    _inherit = "res.company"

    @api.model
    def _revive_set_tnd(self):
        """Passer la société de démonstration du dollar au dinar tunisien.

        Les données de démo d'Odoo imposent le dollar, même si la base est créée avec le
        pays « Tunisie », et Odoo interdit ensuite de changer la devise parce que des
        écritures comptables existent. Les montants du projet sont déjà pensés en dinars :
        on change donc seulement la devise, sans convertir les montants.
        Sans effet si la société principale n'est plus en dollars.
        """
        usd = self.env.ref("base.USD")
        tnd = self.env.ref("base.TND")
        if self.env.ref("base.main_company").currency_id != usd:
            return True

        self.env.flush_all()
        self.env.cr.execute(SQL("""
            SELECT t.relname, a.attname
              FROM pg_constraint c
              JOIN pg_class t ON t.oid = c.conrelid
              JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = c.conkey[1]
             WHERE c.contype = 'f'
               AND c.confrelid = 'res_currency'::regclass
               AND t.relname NOT IN %s
        """, CURRENCY_TABLES))
        for table, column in self.env.cr.fetchall():
            self.env.cr.execute(SQL(
                "UPDATE %(table)s SET %(column)s = %(tnd)s WHERE %(column)s = %(usd)s",
                table=SQL.identifier(table), column=SQL.identifier(column),
                tnd=tnd.id, usd=usd.id,
            ))
        self.env.invalidate_all()
        self.env.registry.clear_cache()
        tnd.active = True
        return True

    @api.model
    def _revive_update_reward_labels(self):
        """Recalculer les récompenses de fidélité écrites en dollars (« $ 10 sur votre commande »).

        Odoo enregistre ce texte à la création de la récompense : il ne change pas tout
        seul quand la devise de la société change.
        """
        rewards = self.env["loyalty.reward"].with_context(active_test=False).search(
            [("description", "like", "$")])
        for lang, _name in self.env["res.lang"].get_installed():
            for reward in rewards.with_context(lang=lang):
                reward._compute_description()
                # write : met aussi à jour le nom de l'article de remise
                reward.write({"description": reward.description})
        return True

    @api.model
    def _revive_set_identity(self):
        """Remplacer l'identité de démonstration d'Odoo, affichée sur les devis et factures.

        Sans effet si la société a déjà été renommée à la main.
        """
        company = self.env.ref("base.main_company")
        if not company.name.startswith("My Company"):
            return True
        company.write({
            "name": "ReVive",
            # Fausse adresse californienne et faux numéro d'Odoo
            "street": False,
            "street2": False,
            "zip": False,
            "state_id": False,
            "city": "Sousse",
            "phone": False,
            "website": False,
        })
        return True
