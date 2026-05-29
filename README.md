# 🏪 Store Management System

A CLI-based store management application built with **Python** and **MySQL**, featuring interactive queries to retrieve and manage store data efficiently.

---

## 📋 Features

- **Product Management** – Add, update, delete, and view products
- **Inventory Tracking** – Monitor stock levels and get low-stock alerts
- **Sales Management** – Record and track sales transactions
- **Customer Records** – Store and retrieve customer information
- **Interactive Query Interface** – Answer prompts to filter and retrieve specific data
- **MySQL Integration** – Persistent data storage with relational database

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| Language | Python 3.x |
| Database | MySQL |
| DB Connector | `mysql-connector-python` |
| Interface | CLI (Command Line) |

---

## ⚙️ Prerequisites

- Python 3.8+
- MySQL Server 5.7+ or 8.x
- pip

---

## 🚀 Setup & Installation

**1. Clone the repository**
```bash
git clone https://github.com/Suraj-shukla94/store-management-system.git
cd store-management-system
```

**2. Install dependencies**
```bash
pip install mysql-connector-python
```

**3. Configure the database**
```bash
# Login to MySQL and run the schema
mysql -u root -p < schema.sql
```

**4. Update DB credentials**

Edit `config.py` (or `.env`):
```python
DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = "your_password"
DB_NAME = "store_db"
```

**5. Run the application**
```bash
python main.py
```

---

## 💻 Usage

On launch, the system prompts you with questions to navigate operations:

```
===== STORE MANAGEMENT SYSTEM =====
1. Manage Products
2. Manage Inventory
3. View Sales
4. Customer Records
5. Run Custom Query
0. Exit

Enter your choice: _
```

The interactive query module asks contextual questions (e.g., date range, category, customer ID) to retrieve filtered results without writing raw SQL.

---

## 🗃️ Database Schema

```
store_db
├── products       (id, name, category, price, stock_qty)
├── customers      (id, name, email, phone)
├── sales          (id, customer_id, product_id, qty, date, total)
└── inventory_log  (id, product_id, change, reason, timestamp)
```

---

## 📁 Project Structure

```
store-management-system/
├── main.py          # Entry point
├── config.py        # DB credentials
├── schema.sql       # Database schema
├── modules/
│   ├── products.py
│   ├── sales.py
│   ├── customers.py
│   ├── inventory.py
│   └── queries.py   # Interactive query interface
└── README.md
```

---

## 👤 Author

**Suraj Shukla**
- GitHub: [@Suraj-shukla94](https://github.com/Suraj-shukla94)
- LinkedIn: [suraj-shukla-68950a3b3](https://linkedin.com/in/suraj-shukla-68950a3b3)

---

## 📄 License

MIT License

