# Manufacturing Lot Checks for Odoo 18

Warns when a lot trail is broken or a product outlives its ingredients, and prints lots on the production order. Free and open source.

![The flour lot shows where the trail stops](dnw_mrp_lot_check/static/description/01_lot_ee.png)

## The problem

A flour lot goes into dough, and the dough goes into bread that you deliver. If the dough has no lot number, Odoo 18 shows no delivery for the flour lot, and no warning. Expiry dates are not compared either: a cake can get a later date than the cream inside.

## What it does

- A lot shows a warning when it was used in a product without lot numbers, directly or further down the trail.
- The list **Broken Lot Trails** shows every product that is made from tracked components but has no lot numbers itself.
- Tick **Not Longer Than Ingredients** on a product, and the manufacturing order warns when the finished lot expires later than an ingredient.
- The button **Use Earlier Date** takes over the earlier date and moves the best before, removal and alert dates along.
- The printed production order shows the lots of the components and of the finished product.

## Install

1. Download this repository, branch `18.0`, and add its folder to `addons_path`.
2. Restart Odoo. Turn on developer mode and choose **Apps > Update Apps List**.
3. Remove the **Apps** filter, search for **Manufacturing Lot Checks** and press **Activate**.

It needs: Manufacturing and Expiration Dates. Try new modules on a copy of your database first.

## Good to know

- This branch is for Odoo 18. Branches `19.0` and `17.0` are for Odoo 19 and 17.
- The module cannot tell which customer received the goods. It shows where the trail stops.
- Dates are never changed without a click. Cooking or freezing can make a product last longer, so it is a choice per product.
- This is a help for your checks, not a proof for food or medicine rules.

## Documents

- [User guide](docs/user-guide.md)
- [Requirements](docs/requirements.md)
- [Test report](docs/test-report.md)

## Help and contact

Found a problem or missing something? Write to [hello@danielwidjojo.dev](mailto:hello@danielwidjojo.dev). Please add your Odoo version, the edition and the steps.

Need an Odoo implementation, a custom module or training? See [danielwidjojo.dev](https://danielwidjojo.dev).

## Licence

[LGPL-3](LICENSE). Odoo is a trademark of Odoo S.A. This module is not made or endorsed by Odoo S.A.
