"""Tests de la logique du passeport (tâche 18).

À lancer sur une base de test, jamais sur db_projet (voir docs/passport.md).
Chaque test crée ses propres données et Odoo les annule à la fin.
"""
import json

from odoo.tests import HttpCase, TransactionCase, new_test_user, tagged


class PassportCommon(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.category = cls.env.ref("revive_passport.category_smartphone")
        # Le lien entre un produit et sa catégorie d'appareil se fait par le nom
        categ_phone = cls.env["product.category"].create({"name": cls.category.name})
        categ_part = cls.env["product.category"].create({"name": "Pièces de test"})
        cls.phone = cls.env["product.product"].create({
            "name": "Téléphone de test",
            "categ_id": categ_phone.id,
            "is_storable": True,
            "tracking": "serial",
        })
        cls.part = cls.env["product.product"].create({
            "name": "Écran de test",
            "categ_id": categ_part.id,
            "is_storable": True,
        })
        cls.serial_part = cls.env["product.product"].create({
            "name": "Carte mère de test",
            "categ_id": categ_part.id,
            "is_storable": True,
            "tracking": "serial",
        })
        cls.seller = cls.env["res.partner"].create({
            "name": "Vendeur Confidentiel",
            "email": "vendeur.confidentiel@example.com",
        })
        cls.stock = cls.env["stock.warehouse"].search(
            [("company_id", "=", cls.env.company.id)], limit=1).lot_stock_id
        cls.env["stock.quant"]._update_available_quantity(cls.part, cls.stock, 10)

    def _create_device(self, serial):
        return self.env["stock.lot"].create({"name": serial, "product_id": self.phone.id})

    def _receive(self, product, serial=None, lot=None):
        """Bon d'achat confirmé puis réceptionné, comme pour un vrai rachat."""
        order = self.env["purchase.order"].create({
            "partner_id": self.seller.id,
            "order_line": [(0, 0, {
                "product_id": product.id, "product_qty": 1, "price_unit": 100})],
        })
        order.button_confirm()
        picking = order.picking_ids
        move = picking.move_ids
        move.move_line_ids.unlink()
        move.move_line_ids = [(0, 0, {
            "product_id": product.id,
            "picking_id": picking.id,
            "location_id": move.location_id.id,
            "location_dest_id": move.location_dest_id.id,
            "quantity": 1,
            "lot_id": lot.id if lot else False,
            "lot_name": False if lot else serial,
        })]
        move.picked = True
        picking.button_validate()
        self.assertEqual(picking.state, "done")
        return picking

    def _repairs(self, lot):
        return self.env["repair.order"].search([("lot_id", "=", lot.id)])

    def _close_repair(self, repair, with_part=False):
        if with_part:
            repair.move_ids = [(0, 0, {
                "product_id": self.part.id,
                "product_uom_qty": 1,
                "repair_line_type": "add",
            })]
        repair._action_repair_confirm()
        repair.action_repair_start()
        for move in repair.move_ids:
            move.quantity = move.product_uom_qty
        repair.action_repair_end()
        self.assertEqual(repair.state, "done")

    def _client_repair(self, lot, **values):
        return self.env["repair.order"].create({
            "product_id": self.phone.id,
            "lot_id": lot.id,
            "product_qty": 1,
            "partner_id": self.seller.id,
            "x_intervention_type": "client",
            **values,
        })

    def _events(self, passport, event_type):
        return passport.event_ids.filtered(lambda e: e.event_type == event_type)


@tagged("post_install", "-at_install")
class TestPassportCreation(PassportCommon):

    def test_create_multi(self):
        """Deux appareils créés d'un coup : un passeport chacun."""
        lots = self.env["stock.lot"].create([
            {"name": "TEST-001", "product_id": self.phone.id},
            {"name": "TEST-002", "product_id": self.phone.id},
        ])
        self.assertEqual(len(lots.x_passport_id), 2)
        for lot in lots:
            self.assertEqual(lot.x_passport_id.lot_id, lot)
            self.assertEqual(lot.x_passport_id.name, lot.name)
            self.assertEqual(lot.x_passport_id.category_id, self.category)
            self.assertEqual(lot.x_passport_id.state, "in_repair")
        self.assertNotEqual(lots[0].x_passport_id.token, lots[1].x_passport_id.token)

    def test_no_passport_for_part(self):
        """Une pièce détachée n'a pas de passeport, même avec un numéro de série."""
        lot = self.env["stock.lot"].create(
            {"name": "PIECE-001", "product_id": self.serial_part.id})
        self.assertFalse(lot.x_passport_id)

    def test_stock_user_can_create(self):
        """Un magasinier sans droit ReVive peut quand même recevoir un appareil."""
        user = new_test_user(
            self.env, login="magasinier_test", groups="stock.group_stock_user")
        lot = self.env["stock.lot"].with_user(user).create(
            {"name": "TEST-003", "product_id": self.phone.id})
        self.assertTrue(lot.sudo().x_passport_id)

    def test_existing_passport_is_kept(self):
        """Produit reconditionné : le nouveau numéro reprend le passeport existant."""
        passport = self._create_device("TEST-004").x_passport_id
        new_lot = self.env["stock.lot"].create({
            "name": "TEST-004-R", "product_id": self.phone.id, "x_passport_id": passport.id})
        self.assertEqual(new_lot.x_passport_id, passport)
        self.assertEqual(passport.lot_id, new_lot)


@tagged("post_install", "-at_install")
class TestPassportBuyback(PassportCommon):

    def test_buyback(self):
        """Rachat : passeport, événement avec le vendeur, réparation de reconditionnement."""
        lot = self._receive(self.phone, serial="RACHAT-001").move_line_ids.lot_id
        event = self._events(lot.x_passport_id, "buyback")
        self.assertEqual(len(event), 1)
        self.assertEqual(event.partner_id, self.seller)
        repair = self._repairs(lot)
        self.assertEqual(len(repair), 1)
        self.assertEqual(repair.x_intervention_type, "refurbish")

    def test_no_duplicate(self):
        """La réception est relancée : toujours un seul événement et une seule réparation."""
        picking = self._receive(self.phone, serial="RACHAT-002")
        lot = picking.move_line_ids.lot_id
        picking.button_validate()
        picking._action_done()
        self.assertEqual(len(self._events(lot.x_passport_id, "buyback")), 1)
        self.assertEqual(len(self._repairs(lot)), 1)

    def test_second_buyback(self):
        """Un appareil déjà vendu puis racheté repasse en atelier et ne compte plus."""
        lot = self._receive(self.phone, serial="RACHAT-003").move_line_ids.lot_id
        passport = lot.x_passport_id
        passport.state = "sold"
        self.assertEqual(passport.co2_saved_kg, self.category.co2_saved_kg)
        passport._wf2_remove_from_stock(lot)

        self._receive(self.phone, lot=lot)
        self.assertEqual(lot.x_passport_id, passport)
        self.assertEqual(passport.state, "in_repair")
        self.assertEqual(passport.co2_saved_kg, 0)
        self.assertEqual(len(self._events(passport, "buyback")), 2)
        self.assertEqual(len(self._repairs(lot)), 2)

    def test_sold_on_delivery(self):
        """Un appareil en vente livré au client passe à « Vendu » et compte toujours."""
        lot = self._receive(self.phone, serial="VENTE-001").move_line_ids.lot_id
        passport = lot.x_passport_id
        passport.state = "for_sale"
        warehouse = self.env["stock.warehouse"].search(
            [("company_id", "=", self.env.company.id)], limit=1)
        customers = self.env.ref("stock.stock_location_customers")
        picking = self.env["stock.picking"].create({
            "picking_type_id": warehouse.out_type_id.id,
            "location_id": self.stock.id,
            "location_dest_id": customers.id,
            "move_ids": [(0, 0, {
                "product_id": self.phone.id,
                "product_uom_qty": 1,
                "location_id": self.stock.id,
                "location_dest_id": customers.id,
            })],
        })
        picking.action_confirm()
        picking.action_assign()
        picking.move_ids.picked = True
        picking._action_done()
        self.assertEqual(picking.state, "done")
        self.assertEqual(passport.state, "sold")
        self.assertEqual(passport.co2_saved_kg, self.category.co2_saved_kg)

    def test_part_is_not_a_buyback(self):
        """Réception d'une pièce avec numéro de série : ni passeport ni réparation."""
        lot = self._receive(self.serial_part, serial="PIECE-002").move_line_ids.lot_id
        self.assertTrue(lot)
        self.assertFalse(lot.x_passport_id)
        self.assertFalse(self._repairs(lot))


@tagged("post_install", "-at_install")
class TestPassportRepair(PassportCommon):

    def test_refurbish(self):
        """Clôture : événement avec les pièces, grade et batterie copiés."""
        lot = self._receive(self.phone, serial="REPAR-001").move_line_ids.lot_id
        passport = lot.x_passport_id
        repair = self._repairs(lot)
        repair.write({"x_grade": "A", "x_battery_health": 91})
        self._close_repair(repair, with_part=True)
        event = self._events(passport, "repair")
        self.assertEqual(len(event), 1)
        self.assertEqual(event.part_ids, self.part)
        self.assertEqual(passport.grade, "A")
        self.assertEqual(passport.battery_health, 91)
        # Pas encore en vente : c'est le workflow 2 qui le décide
        self.assertEqual(passport.state, "in_repair")

    def test_irreparable(self):
        lot = self._receive(self.phone, serial="REPAR-002").move_line_ids.lot_id
        repair = self._repairs(lot)
        repair.x_irreparable = True
        self._close_repair(repair)
        self.assertEqual(lot.x_passport_id.state, "donor")
        self.assertEqual(lot.x_passport_id.co2_saved_kg, 0)

    def test_client_repair(self):
        """L'appareil d'un client est réparé puis rendu : il compte dans l'impact."""
        lot = self._create_device("REPAR-003")
        self._close_repair(self._client_repair(lot), with_part=True)
        passport = lot.x_passport_id
        self.assertEqual(passport.state, "returned")
        self.assertEqual(passport.co2_saved_kg, self.category.co2_saved_kg)
        self.assertEqual(self._events(passport, "repair").partner_id, self.seller)


@tagged("post_install", "-at_install")
class TestPassportImpact(PassportCommon):

    def test_impact_by_state(self):
        """Seuls les états en vente, vendu et rendu comptent."""
        passport = self._create_device("CO2-001").x_passport_id
        for state, counts in (
            ("in_repair", False), ("for_sale", True), ("sold", True),
            ("donor", False), ("returned", True),
        ):
            with self.subTest(state=state):
                passport.state = state
                self.assertEqual(
                    passport.co2_saved_kg, self.category.co2_saved_kg if counts else 0)
                self.assertEqual(
                    passport.waste_saved_kg, self.category.waste_saved_kg if counts else 0)

    def test_qr_url(self):
        passport = self._create_device("QR-001").x_passport_id
        self.assertTrue(passport.qr_url.startswith("/report/barcode/?barcode_type=QR"))
        self.assertIn(passport.token, passport.qr_url)


@tagged("post_install", "-at_install")
class TestPassportN8n(PassportCommon):

    def setUp(self):
        super().setUp()
        self.lot = self._receive(self.phone, serial="N8N-001").move_line_ids.lot_id
        # Mêmes droits que les workflows n8n
        self.passport = self.lot.x_passport_id.with_user(self.env.ref("revive_base.user_n8n"))

    def _assert_no_none(self, value, path="réponse"):
        self.assertIsNotNone(value, path)
        if isinstance(value, dict):
            for key, item in value.items():
                self._assert_no_none(item, f"{path}.{key}")
        elif isinstance(value, list):
            for index, item in enumerate(value):
                self._assert_no_none(item, f"{path}[{index}]")

    def test_get_passport_data(self):
        data = self.passport.get_passport_data()
        # Clés de docs/passport.md, partie 5
        self.assertEqual(set(data), {
            "serial", "model", "category", "grade", "battery", "co2_saved_kg",
            "waste_saved_kg", "events", "public_url", "qr_url", "seller_partner_id"})
        self.assertEqual(data["serial"], "N8N-001")
        self.assertEqual(data["seller_partner_id"], self.seller.id)
        self.assertEqual(data["public_url"], f"/passport/{self.passport.token}")
        self.assertEqual(set(data["events"][0]), {"date", "type", "description", "parts"})
        self._assert_no_none(data)
        json.dumps(data)  # échoue si une valeur n'est pas un type simple

    def test_get_passport_data_empty(self):
        """Passeport sans grade, sans événement et sans vendeur : jamais None."""
        self._assert_no_none(self._create_device("N8N-002").x_passport_id.get_passport_data())

    def test_mark_for_sale(self):
        template = self.phone.product_tmpl_id
        self.assertIs(self.passport.mark_for_sale(template.id), True)
        self.assertEqual(self.passport.state, "for_sale")
        self.assertEqual(len(self._events(self.passport, "resale")), 1)

    def test_mark_as_donor(self):
        self.assertIs(self.passport.mark_as_donor(), True)
        self.assertEqual(self.passport.state, "donor")
        self.assertEqual(len(self._events(self.passport, "donor")), 1)


@tagged("post_install", "-at_install")
class TestPassportPrivacy(PassportCommon, HttpCase):

    def _assert_private(self, content):
        self.assertNotIn(self.seller.name, content)
        self.assertNotIn(self.seller.email, content)
        self.assertNotIn("seller_partner_id", content)
        self.assertNotIn("partner_id", content)

    def test_public_page_and_chatbot(self):
        """Le vendeur n'apparaît ni sur la page publique ni dans le chatbot."""
        lot = self._receive(self.phone, serial="PRIVE-001").move_line_ids.lot_id
        passport = lot.x_passport_id
        self.assertEqual(self._events(passport, "buyback").partner_id, self.seller)

        response = self.url_open(f"/passport/{passport.token}")
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.phone.name, response.text)
        self._assert_private(response.text)

        answer = self.env["revive.passport"].chatbot_passport("PRIVE-001")
        self.assertTrue(answer["found"])
        self._assert_private(json.dumps(answer, ensure_ascii=False))
