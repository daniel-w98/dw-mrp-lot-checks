from odoo import _, api, fields, models
from odoo.tools import format_date


class MrpProduction(models.Model):
    _inherit = "mrp.production"

    dnw_expiry_note = fields.Char("Expiry Check", compute="_compute_dnw_expiry_note")

    def _dnw_finished_lots(self):
        """The lots of the finished product, before and after the order is done."""
        return self.lot_producing_ids | self.move_finished_ids.filtered(lambda move: move.product_id == self.product_id).move_line_ids.lot_id

    def _dnw_first_expiring_lot(self):
        """The lot used in this order that expires first."""
        lots = self.move_raw_ids.move_line_ids.filtered("quantity").lot_id.filtered("expiration_date")
        return lots.sorted("expiration_date")[:1]

    def _dnw_day(self, lot):
        """The expiry day in the time zone of the user, as on the screen."""
        return fields.Datetime.context_timestamp(self, lot.expiration_date).date()

    def _dnw_late_lots(self):
        """Finished lots that expire on a later day than the first ingredient."""
        first = self._dnw_first_expiring_lot()
        if not first or not self.product_id.dnw_limit_expiry:
            return self.env["stock.lot"]
        return self._dnw_finished_lots().filtered(lambda lot: lot.expiration_date and self._dnw_day(lot) > self._dnw_day(first))

    @api.depends(
        "product_id.dnw_limit_expiry", "move_raw_ids.move_line_ids.quantity", "move_raw_ids.move_line_ids.lot_id.expiration_date",
        "move_finished_ids.move_line_ids.lot_id.expiration_date",
        "lot_producing_ids.expiration_date",
    )
    def _compute_dnw_expiry_note(self):
        for order in self:
            late = order._dnw_late_lots()
            first = order._dnw_first_expiring_lot()
            order.dnw_expiry_note = _(
                "%(finished)s expires on %(late)s, but %(product)s lot %(lot)s expires on %(early)s.",
                finished=", ".join(late[:3].mapped("name")) + (", ..." if len(late) > 3 else ""),
                late=format_date(self.env, max(order._dnw_day(lot) for lot in late)),
                product=first.product_id.display_name, lot=first.name, early=format_date(self.env, order._dnw_day(first))) if late else False

    def action_dnw_use_earlier_expiry(self):
        """Move the best before, removal and alert dates by the same time. Odoo does that only for changes on screen."""
        for order in self:
            date = order._dnw_first_expiring_lot().expiration_date
            for lot in order._dnw_late_lots():
                change = date - lot.expiration_date
                others = {name: lot[name] + change for name in ("use_date", "removal_date", "alert_date") if lot[name]}
                lot.write({"expiration_date": date, **others})
