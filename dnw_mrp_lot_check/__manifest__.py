{
    "name": "Manufacturing Lot Checks",
    "version": "19.0.1.0.0",
    "summary": "Warns when a lot trail is broken or a product outlives its ingredients, and prints lots on the production order",
    "category": "Supply Chain/Manufacturing",
    "author": "Daniel Widjojo",
    "website": "https://danielwidjojo.dev",
    "support": "hello@danielwidjojo.dev",
    "license": "LGPL-3",
    "depends": ["mrp_product_expiry"],
    "data": [
        "report/mrp_production_report.xml",
        "views/mrp_production_views.xml",
        "views/product_views.xml",
        "views/stock_lot_views.xml",
    ],
    "images": ["static/description/cover.png", "static/description/cover_screenshot.png"],
    "installable": True,
}
