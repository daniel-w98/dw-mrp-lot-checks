# User guide: Manufacturing Lot Checks

Warns when a lot trail is broken or a product outlives its ingredients, and prints lots on the production order.

## Steps

1. Open **Manufacturing > Reporting > Broken Lot Trails**. Open a product there and turn on lot numbers, or tick **No Lot Trail Needed**.
2. On a product with expiration dates, tick **Not Longer Than Ingredients** in the Inventory tab.
3. Print a production order as always. The lots are on it.

![The flour lot shows where the trail stops](../dnw_mrp_lot_check/static/description/01_lot_ce.png)

*Community: The flour lot shows where the trail stops.*

![The cake would outlive the cream, and one button takes the earlier date](../dnw_mrp_lot_check/static/description/02_order_ce.png)

*Community: The cake would outlive the cream, and one button takes the earlier date.*

![All products that break a trail](../dnw_mrp_lot_check/static/description/03_list_ce.png)

*Community: All products that break a trail.*

![The printed order](../dnw_mrp_lot_check/static/description/04_paper.png)

*The printed production order with lots.*

## Limits

- The module cannot tell which customer received the goods. It shows where the trail stops.
- Dates are never changed without a click. Cooking or freezing can make a product last longer, so it is a choice per product.
- This is a help for your checks, not a proof for food or medicine rules.
