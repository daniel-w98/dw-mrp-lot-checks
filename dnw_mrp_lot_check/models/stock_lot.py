from odoo import _, fields, models


class StockLot(models.Model):
    _inherit = "stock.lot"

    dnw_trail_note = fields.Char("Broken Lot Trail", compute="_compute_dnw_trail_note")

    def _dnw_trail_gaps(self):
        """Production lines without a lot number that this lot went into, directly or through other lots."""
        lines = self.env["stock.move.line"].sudo()
        gaps, seen, queue = lines, self, self
        while queue:
            used = lines.search([("lot_id", "in", queue.ids), ("state", "=", "done"), ("move_id.raw_material_production_id", "!=", False)])
            made = used.produce_line_ids.filtered("quantity")
            gaps |= made.filtered(lambda line: not line.lot_id and not line.product_id.dnw_ignore_lot_trail)
            queue = made.lot_id - seen
            seen |= queue
        return gaps

    def _compute_dnw_trail_note(self):
        """For example: Dough (WH/MO/00007)."""
        for lot in self:
            parts = []
            for product, lines in lot._dnw_trail_gaps().grouped("product_id").items():
                orders = lines.move_id.production_id
                names = ", ".join(orders[:3].mapped("name"))
                if len(orders) > 3:
                    names = _("%(names)s and %(count)s more", names=names, count=len(orders) - 3)
                parts.append(f"{product.display_name} ({names})")
            lot.dnw_trail_note = ", ".join(parts)
