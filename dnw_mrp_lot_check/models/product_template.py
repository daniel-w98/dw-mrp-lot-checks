from odoo import _, api, fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    dnw_ignore_lot_trail = fields.Boolean(
        "No Lot Trail Needed", help="This product has no lot numbers on purpose. Lots used in it show no warning.")
    dnw_breaks_lot_trail = fields.Boolean(
        "Breaks the Lot Trail", compute="_compute_dnw_breaks_lot_trail", search="_search_dnw_breaks_lot_trail",
        help="This product has no lot numbers, but is made from components that have them.")
    dnw_limit_expiry = fields.Boolean(
        "Not Longer Than Ingredients", help="Warn on the manufacturing order when the finished lot expires later than one of the lots used in it.")

    def _dnw_trail_breakers(self):
        """Products and by-products without lot numbers that are made from a component with lot numbers, directly or in a kit."""
        Line = self.env["mrp.bom.line"].sudo()
        boms = Line.search([("bom_id.active", "=", True), ("product_id.tracking", "!=", "none")]).bom_id
        kits, seen = boms.filtered(lambda bom: bom.type == "phantom"), boms.browse()
        while kits:
            seen |= kits
            more = Line.search([("bom_id.active", "=", True), ("product_id.product_tmpl_id", "in", kits.product_tmpl_id.ids)]).bom_id
            boms |= more
            kits = more.filtered(lambda bom: bom.type == "phantom") - seen
        boms = boms.filtered(lambda bom: bom.type != "phantom")
        return (boms.product_tmpl_id | boms.byproduct_ids.product_id.product_tmpl_id).filtered(lambda template: template.tracking == "none")

    @api.depends("tracking", "bom_ids.active", "bom_ids.type", "bom_ids.bom_line_ids.product_id.tracking")
    def _compute_dnw_breaks_lot_trail(self):
        breakers = self._dnw_trail_breakers()
        for template in self:
            template.dnw_breaks_lot_trail = template._origin in breakers

    def _search_dnw_breaks_lot_trail(self, operator, value):
        positive = (operator in ("=", "in")) == bool(value if isinstance(value, bool) else True in value)
        return [("id", "in" if positive else "not in", self._dnw_trail_breakers().ids)]
