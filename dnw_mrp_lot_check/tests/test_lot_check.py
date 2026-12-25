import re

from odoo import Command
from odoo.tests import TransactionCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestLotCheck(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.warehouse = cls.env["stock.warehouse"].search([("company_id", "=", cls.env.company.id)], limit=1)
        cls.stock = cls.warehouse.lot_stock_id
        cls.user = new_test_user(cls.env, login="dnw_mrp", groups="mrp.group_mrp_user,stock.group_stock_user")

    def _product(self, name, tracking="lot", **vals):
        kind = {"type": "product"} if "is_storable" not in self.env["product.template"]._fields else {"type": "consu", "is_storable": True}
        return self.env["product.product"].create({"name": name, "tracking": tracking, **kind, **vals})

    def _lot(self, product, name, quantity=0):
        lot = self.env["stock.lot"].create({"name": name, "product_id": product.id, "company_id": self.env.company.id})
        if quantity:
            self.env["stock.quant"]._update_available_quantity(product, self.stock, quantity, lot_id=lot)
        return lot

    def _bom(self, product, *components):
        return self.env["mrp.bom"].create({
            "product_tmpl_id": product.product_tmpl_id.id, "product_qty": 1,
            "bom_line_ids": [Command.create({"product_id": component.id, "product_qty": 1}) for component in components],
        })

    def _make(self, product, *components, lot=None, done=True, quantity=1):
        bom = product.bom_ids[:1] or self._bom(product, *components)
        order = self.env["mrp.production"].create({"product_id": product.id, "bom_id": bom.id, "product_qty": quantity})
        order.action_confirm()
        order.action_assign()
        if lot:
            order["lot_producing_ids" if "lot_producing_ids" in order._fields else "lot_producing_id"] = lot
        order.qty_producing = quantity
        order._set_qty_producing()
        order.move_raw_ids.picked = True
        if done:
            order.with_context(skip_expired=True, skip_backorder=True, skip_consumption=True).button_mark_done()
            self.assertEqual(order.state, "done")
        self.env.flush_all()
        self.env.invalidate_all()
        return order

    def _paper(self, order):
        html = self.env["ir.actions.report"]._render_qweb_html("mrp.report_mrporder", order.ids)[0].decode()
        return re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", html))

    # lot trail

    def test_complete_trail(self):
        flour, bread = self._product("Flour"), self._product("Bread")
        lot = self._lot(flour, "F1", 5)
        self._make(bread, flour, lot=self._lot(bread, "B1"))
        self.assertFalse(lot.with_user(self.user).dnw_trail_note)

    def test_gap(self):
        flour, dough, bread = self._product("Flour"), self._product("Dough", "none"), self._product("Bread")
        lot, other = self._lot(flour, "F1", 1), self._lot(flour, "F2")
        order = self._make(dough, flour)
        self._make(bread, dough, lot=self._lot(bread, "B1"))
        self.assertEqual(lot.with_user(self.user).dnw_trail_note, f"Dough ({order.name})")
        self.assertFalse(other.dnw_trail_note, "this lot was not used")

    def test_gap_behind_another_lot(self):
        flour, dough, bread = self._product("Flour"), self._product("Dough"), self._product("Bread", "none")
        lot = self._lot(flour, "F1", 1)
        self._make(dough, flour, lot=self._lot(dough, "D1"))
        order = self._make(bread, dough)
        self.assertEqual(lot.dnw_trail_note, f"Bread ({order.name})")

    def test_many_orders(self):
        flour, dough = self._product("Flour"), self._product("Dough", "none")
        lot = self._lot(flour, "F1", 5)
        for _i in range(5):
            self._make(dough, flour)
        self.assertIn("and 2 more", lot.dnw_trail_note)

    def test_ignored_product(self):
        flour, dough = self._product("Flour"), self._product("Dough", "none")
        lot = self._lot(flour, "F1", 1)
        self._make(dough, flour)
        dough.dnw_ignore_lot_trail = True
        self.env.invalidate_all()
        self.assertFalse(lot.dnw_trail_note)

    def test_open_order_is_no_gap(self):
        flour, dough = self._product("Flour"), self._product("Dough", "none")
        lot = self._lot(flour, "F1", 1)
        self._make(dough, flour, done=False)
        self.assertFalse(lot.dnw_trail_note)

    def test_list_of_products(self):
        flour, salt, dough, bread, kit = self._product("Flour"), self._product("Salt", "none"), self._product("Dough", "none"), self._product("Bread"), self._product("Kit", "none")
        self._bom(dough, flour, salt)
        self._bom(bread, flour)
        self._bom(kit, flour).type = "phantom"
        ours = (flour | salt | dough | bread | kit).product_tmpl_id
        Template = self.env["product.template"].with_user(self.user)
        self.assertEqual(Template.search([("dnw_breaks_lot_trail", "=", True), ("id", "in", ours.ids)]), dough.product_tmpl_id)
        self.assertEqual(Template.search([("dnw_breaks_lot_trail", "=", False), ("id", "in", ours.ids)]), ours - dough.product_tmpl_id)
        self.assertEqual(ours.filtered("dnw_breaks_lot_trail"), dough.product_tmpl_id)
        dough.tracking = "lot"
        self.assertFalse(Template.search([("dnw_breaks_lot_trail", "=", True), ("id", "in", ours.ids)]))

    def test_kits_and_byproducts_in_the_list(self):
        flour, mix, bread, husk = self._product("Flour"), self._product("Mix", "none"), self._product("Bread", "none"), self._product("Husk", "none")
        self._bom(mix, flour).type = "phantom"
        self._bom(bread, mix).byproduct_ids = [Command.create({"product_id": husk.id, "product_qty": 1})]
        ours = (flour | mix | bread | husk).product_tmpl_id
        self.assertEqual(ours.filtered("dnw_breaks_lot_trail"), (bread | husk).product_tmpl_id)

    # expiry dates

    def test_days_in_the_time_zone_of_the_user(self):
        cream, cake, _bom = self._cake()
        order = self._make(cake.product_id, lot=cake)
        cream.expiration_date, cake.expiration_date = "2027-01-05 15:00:00", "2027-01-05 18:00:00"
        self.env.invalidate_all()
        self.assertFalse(order.with_context(tz="UTC").dnw_expiry_note, "the same day")
        self.env.invalidate_all()
        self.assertTrue(order.with_context(tz="Asia/Jakarta").dnw_expiry_note, "5 and 6 January in Jakarta")

    def _cake(self, limit=True, **vals):
        cream = self._product("Cream", use_expiration_date=True, expiration_time=5)
        cake = self._product("Cake", use_expiration_date=True, expiration_time=90, use_time=10, removal_time=8, alert_time=20, dnw_limit_expiry=limit, **vals)
        return self._lot(cream, "CREAM-1", 5), self._lot(cake, "CAKE-1"), self._bom(cake, cream)

    def test_warning_and_button(self):
        for done in (False, True):
            cream, cake, _bom = self._cake()
            order = self._make(cake.product_id, lot=cake, done=done)
            self.assertIn("CAKE-1 expires on", order.dnw_expiry_note)
            self.assertIn("Cream lot CREAM-1 expires on", order.dnw_expiry_note)
            gap = cake.expiration_date - cake.removal_date
            order.with_user(self.user).action_dnw_use_earlier_expiry()
            self.env.invalidate_all()
            self.assertEqual(cake.expiration_date, cream.expiration_date)
            self.assertEqual(cake.expiration_date - cake.removal_date, gap, "the other dates move along")
            self.assertIs(order.dnw_expiry_note, False)

    def test_date_survives_closing_the_order(self):
        cream, cake, _bom = self._cake()
        order = self._make(cake.product_id, lot=cake, done=False)
        order.action_dnw_use_earlier_expiry()
        order.with_context(skip_expired=True, skip_backorder=True).button_mark_done()
        self.env.invalidate_all()
        self.assertEqual(cake.expiration_date, cream.expiration_date)

    def test_dates_are_never_changed_alone(self):
        _cream, cake, _bom = self._cake()
        before = cake.expiration_date
        self._make(cake.product_id, lot=cake)
        self.assertEqual(cake.expiration_date, before)

    def test_only_when_ticked(self):
        _cream, cake, _bom = self._cake(limit=False)
        self.assertFalse(self._make(cake.product_id, lot=cake).dnw_expiry_note)

    def test_finished_lot_expires_first(self):
        cream, cake, _bom = self._cake()
        cream.expiration_date = cake.expiration_date.replace(year=cake.expiration_date.year + 1)
        self.assertFalse(self._make(cake.product_id, lot=cake).dnw_expiry_note)

    def test_first_of_several_ingredients(self):
        milk = self._product("Milk", use_expiration_date=True, expiration_time=30)
        self._lot(milk, "MILK-1", 5)
        cream, cake, bom = self._cake()
        bom.bom_line_ids = [Command.create({"product_id": milk.id, "product_qty": 1})]
        order = self._make(cake.product_id, lot=cake)
        self.assertIn("CREAM-1", order.dnw_expiry_note)
        order.action_dnw_use_earlier_expiry()
        self.assertEqual(cake.expiration_date, cream.expiration_date)

    # paper

    def test_lots_on_paper(self):
        flour, bread = self._product("Flour"), self._product("Bread")
        self._lot(flour, "FLOUR-A", 2)
        self._lot(flour, "FLOUR-B", 5)
        order = self._make(bread, flour, lot=self._lot(bread, "BREAD-A"), quantity=3)
        paper = self._paper(order)
        for text in ("Lot/Serial: BREAD-A", "FLOUR-A ( 2.00", "FLOUR-B ( 1.00"):
            self.assertIn(text, paper)

    def test_paper_without_lots(self):
        nail, box = self._product("Nail", "none"), self._product("Box", "none")
        self.env["stock.quant"]._update_available_quantity(nail, self.stock, 5)
        self.assertNotIn("Lot/Serial", self._paper(self._make(box, nail)))
