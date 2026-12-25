# Manufacturing Lot Checks

Warns when a lot trail is broken or a product outlives its ingredients, and prints lots on the production order.

## What it does

- A lot shows a warning when it was used in a product without lot numbers, directly or further down the trail.
- The list **Broken Lot Trails** shows every product that is made from tracked components but has no lot numbers itself.
- Tick **Not Longer Than Ingredients** on a product, and the manufacturing order warns when the finished lot expires later than an ingredient.
- The button **Use Earlier Date** takes over the earlier date and moves the best before, removal and alert dates along.
- The printed production order shows the lots of the components and of the finished product.

## How to use it

1. Open **Manufacturing > Reporting > Broken Lot Trails**. Open a product there and turn on lot numbers, or tick **No Lot Trail Needed**.
2. On a product with expiration dates, tick **Not Longer Than Ingredients** in the Inventory tab.
3. Print a production order as always. The lots are on it.

## Limits

- The module cannot tell which customer received the goods. It shows where the trail stops.
- Dates are never changed without a click. Cooking or freezing can make a product last longer, so it is a choice per product.
- This is a help for your checks, not a proof for food or medicine rules.

## Contact

Found a problem or missing something? Write to [hello@danielwidjojo.dev](mailto:hello@danielwidjojo.dev). Please add your Odoo version, the edition and the steps.

Need an Odoo implementation, a custom module or training? See [danielwidjojo.dev](https://danielwidjojo.dev).

## Licence

LGPL-3. Odoo is a trademark of Odoo S.A. This module is not made or endorsed by Odoo S.A.
