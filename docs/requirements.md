# Requirements: Manufacturing Lot Checks

## Problem

A flour lot goes into dough, and the dough goes into bread that you deliver. If the dough has no lot number, Odoo 18 shows no delivery for the flour lot, and no warning. Expiry dates are not compared either: a cake can get a later date than the cream inside. We repeated this on Odoo 19, 18 and 17 before we built the module.

## The module must

1. A lot shows a warning when it was used in a product without lot numbers, directly or further down the trail.
2. The list **Broken Lot Trails** shows every product that is made from tracked components but has no lot numbers itself.
3. Tick **Not Longer Than Ingredients** on a product, and the manufacturing order warns when the finished lot expires later than an ingredient.
4. The button **Use Earlier Date** takes over the earlier date and moves the best before, removal and alert dates along.
5. The printed production order shows the lots of the components and of the finished product.

## Limits we chose

- The module cannot tell which customer received the goods. It shows where the trail stops.
- Dates are never changed without a click. Cooking or freezing can make a product last longer, so it is a choice per product.
- This is a help for your checks, not a proof for food or medicine rules.
