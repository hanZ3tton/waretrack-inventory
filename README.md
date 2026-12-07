# Waretrack

A warehouse management system (WMS) built with Python. Waretrack tracks products, storage locations, stock batches, and stock movements.

> **Status:** Work in progress. This README is a temporary draft and will be updated as the project develops.

## Project Structure

```
waretrack/
├── waretrack/
│   ├── algorithms/      # Algorithms (e.g. sorting, searching)
│   ├── models/          # Data models (Product, WarehouseLocation, ...)
│   ├── repositories/    # Data access layer
│   ├── services/        # Business logic
│   ├── ui/              # User interface
│   ├── exceptions.py    # Custom exceptions
│   └── validators.py    # Input validation
├── doc/                 # Documentation
├── main.py              # Entry point
├── pyproject.toml
└── uv.lock
```

## Database Design

### Tables

#### `products`

| Column          | Description                   |
| --------------- | ----------------------------- |
| `sku` (PK)      | Unique product identifier     |
| `name`          | Product name                  |
| `category`      | Product category              |
| `unit_price`    | Price per unit                |
| `minimum_stock` | Minimum stock threshold       |
| `is_active`     | Whether the product is active |

#### `locations`

| Column             | Description                |
| ------------------ | -------------------------- |
| `location_id` (PK) | Unique location identifier |
| `name`             | Location name              |
| `capacity`         | Maximum storage capacity   |

#### `batches`

| Column             | Description                        |
| ------------------ | ---------------------------------- |
| `batch_id` (PK)    | Unique batch identifier            |
| `product_sku` (FK) | References `products.sku`          |
| `location_id` (FK) | References `locations.location_id` |
| `quantity`         | Quantity in this batch             |
| `received_at`      | Date the batch was received        |

#### `transactions`

| Column                | Description                         |
| --------------------- | ----------------------------------- |
| `transaction_id` (PK) | Unique transaction identifier       |
| `product_sku` (FK)    | References `products.sku`           |
| `type`                | Transaction type                    |
| `quantity`            | Quantity moved                      |
| `reference`           | External reference (e.g. order no.) |
| `created_at`          | Time the transaction was created    |

#### `stock_allocations`

Links a transaction to the batches its stock was taken from or added to.

| Column                | Description                              |
| --------------------- | ---------------------------------------- |
| `transaction_id` (FK) | References `transactions.transaction_id` |
| `batch_id` (FK)       | References `batches.batch_id`            |
| `quantity`            | Quantity allocated from/to the batch     |

### Entity Relationship Diagram

```mermaid
erDiagram
    products ||--o{ batches : "has"
    locations ||--o{ batches : "stores"
    products ||--o{ transactions : "involved in"
    transactions ||--o{ stock_allocations : "allocates"
    batches ||--o{ stock_allocations : "allocated by"

    products {
        string sku PK
        string name
        string category
        decimal unit_price
        int minimum_stock
        boolean is_active
    }

    locations {
        string location_id PK
        string name
        int capacity
    }

    batches {
        string batch_id PK
        string product_sku FK
        string location_id FK
        int quantity
        datetime received_at
    }

    transactions {
        string transaction_id PK
        string product_sku FK
        string type
        int quantity
        string reference
        datetime created_at
    }

    stock_allocations {
        string transaction_id FK
        string batch_id FK
        int quantity
    }
```

## Getting Started

### Requirements

- Python (see `.python-version`)
- [uv](https://docs.astral.sh/uv/)

### Setup

```bash
git clone https://github.com/<your-username>/waretrack.git
cd waretrack
uv sync
```

### Run

```bash
uv run main.py
```

## License

To be decided.
