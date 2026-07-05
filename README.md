# ⚡ VoltStore — Electronics E-Commerce App

A full-stack electronics store built with **Flask** (Python) backend and a vanilla JS/CSS frontend.

---

## Project Structure

```
techstore/
├── app.py                  # Flask REST API + server
├── requirements.txt
├── templates/
│   └── index.html          # Main SPA template
└── static/
    ├── css/style.css       # All styles
    └── js/main.js          # Frontend logic
```

---

## Setup & Run

### 1. Install dependencies
```bash
cd techstore
pip install -r requirements.txt
```

### 2. Start the server
```bash
python app.py
```

### 3. Open in browser
```
http://localhost:5000
```

---

## API Endpoints

### Products
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/products` | List products (supports `?category=`, `?q=`, `?sort=`) |
| GET | `/api/products/<id>` | Get single product |
| GET | `/api/categories` | List all categories |

### Cart (session-based)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/cart` | View cart |
| POST | `/api/cart` | Add item `{ product_id, qty }` |
| PUT | `/api/cart/<id>` | Update qty `{ qty }` |
| DELETE | `/api/cart/<id>` | Remove item |
| DELETE | `/api/cart` | Clear cart |

### Orders
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/orders` | Place order `{ name, email, address }` |
| GET | `/api/orders/<id>` | Get order details |

---

## Features

- **Product catalog** with categories, search, and sort
- **Session-based cart** (persists across page refreshes per user session)
- **Checkout flow** with form validation
- **Order confirmation** with order ID
- **Order history** (stored in localStorage)
- **Responsive design** — works on mobile

---

## Production Notes

- Replace in-memory `PRODUCTS` and `ORDERS` dicts with a database (PostgreSQL + SQLAlchemy recommended)
- Add a real payment gateway (Stripe integration)
- Set a strong `SECRET_KEY` from environment variables
- Add user authentication (Flask-Login or JWT)
- Use `gunicorn` or `uvicorn` as the production WSGI server
