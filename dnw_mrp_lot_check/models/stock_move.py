from collections import defaultdict

from odoo import models


class StockMove(models.Model):
    _inherit = "stock.move"

    def _dnw_lots_to_print(self):
        """[(lot, quantity, unit)] for the printed production order."""
        quantities = defaultdict(float)
        for line in self.move_line_ids:
            if line.lot_id and line.quantity:
                quantities[line.lot_id] += line.quantity_product_uom
        return [(lot, quantity, lot.product_id.uom_id) for lot, quantity in quantities.items()]
