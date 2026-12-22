# One row per item, parent fields copied onto each item
.deliveries[] as $d
| $d.items[]
| [$d.delivery_id, $d.store_id, .sku, .qty, .unit_price]
| @csv
