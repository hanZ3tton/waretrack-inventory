products

- PK sku
- name
- category
- unit_price
- minimum_stock
- is_active

locations

- PK location_id
- name
- capacity

batches

- PK batch_id
- FK product_sku
- FK location_id
- quantity
- received_at

transactions

- PK transaction_id
- FK product_sku
- type / quantity
- reference
- created_at

stock_allocations

- FK transaction_id
- FK batch_id
- quantity
