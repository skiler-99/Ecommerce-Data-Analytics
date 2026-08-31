# E-Commerce Data Model

## Overview

- This document describes the relationships between the datasets used in the E-Commerce Sales Analytics Platform.

- The data model was developed after inspecting the dataset structure and validating the relationships between primary and foreign keys.

## Entity Relationship Diagram

```mermaid
erDiagram

    CUSTOMERS {
        string customer_id PK
        string customer_unique_id
        int customer_zip_code_prefix
        string customer_city
        string customer_state
    }

    ORDERS {
        string order_id PK
        string customer_id FK
        string order_status
        datetime order_purchase_timestamp
        datetime order_approved_at
        datetime order_delivered_carrier_date
        datetime order_delivered_customer_date
        datetime order_estimated_delivery_date
    }

    ORDER_ITEMS {
        string order_id FK
        int order_item_id
        string product_id FK
        string seller_id FK
        datetime shipping_limit_date
        float price
        float freight_value
    }

    PRODUCTS {
        string product_id PK
    }

    SELLERS {
        string seller_id PK
    }

    PAYMENTS {
        string order_id FK
        int payment_sequential
        string payment_type
        int payment_installments
        float payment_value
    }

    REVIEWS {
        string review_id
        string order_id FK
        int review_score
    }

    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--o{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : included_in
    SELLERS ||--o{ ORDER_ITEMS : supplies
    ORDERS ||--o{ PAYMENTS : has
    ORDERS ||--o{ REVIEWS : receives
```

## Validated Relationships

| Parent Table | Child Table | Relationship | Match Rate |
|---|---|---|---:|
| Customers | Orders | 1 : Many | 100% |
| Orders | Order Items | 1 : Many | 100% |
| Products | Order Items | 1 : Many | 100% |
| Sellers | Order Items | 1 : Many | 100% |
| Orders | Payments | 1 : Many | 100% |
| Orders | Reviews | 1 : Many | 100% |

## Referential Integrity Findings

All six validated relationships achieved a 100% match rate with zero unmatched foreign-key values.

This indicates that:

- Every order references a valid customer.
- Every order item references a valid order.
- Every order item references a valid product.
- Every order item references a valid seller.
- Every payment references a valid order.
- Every review references a valid order.

No orphan foreign-key records were identified during the validation process.

## Key Relationships

### Customers → Orders

One customer can place multiple orders.

```text
CUSTOMERS (1) ──────────< ORDERS (Many)
```

### Orders → Order Items

One order can contain multiple order items.

```text
ORDERS (1) ──────────< ORDER_ITEMS (Many)
```

### Products → Order Items

One product can appear in multiple order items.

```text
PRODUCTS (1) ──────────< ORDER_ITEMS (Many)
```

### Sellers → Order Items

One seller can be associated with multiple order items.

```text
SELLERS (1) ──────────< ORDER_ITEMS (Many)
```

### Orders → Payments

An order can have multiple payment records.

```text
ORDERS (1) ──────────< PAYMENTS (Many)
```

### Orders → Reviews

An order can have review records associated with it.

```text
ORDERS (1) ──────────< REVIEWS (Many)
```