import sys
from datetime import date, datetime
import mysql.connector

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "admin@123456",
    "database": "store_management"
}

try:
    con = mysql.connector.connect(
        host=DB_CONFIG["host"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"]
    )
    con.autocommit = False
    cursor = con.cursor()
except mysql.connector.Error as err:
    print("Could not connect to MySQL server.")
    print("Error:", err)
    sys.exit(1)

def execute_commit(query, params=None):
    try:
        cursor.execute(query, params or ())
        con.commit()
        return cursor
    except mysql.connector.Error as err:
        con.rollback()
        print("Database Error:", err)
        return None

def safe_int(prompt, default=None):
    s = input(prompt)
    if s.strip() == "" and default is not None:
        return default
    try:
        return int(s)
    except ValueError:
        print("Invalid number entered.")
        return default

def safe_float(prompt, default=None):
    s = input(prompt)
    if s.strip() == "" and default is not None:
        return default
    try:
        return float(s)
    except ValueError:
        print("Invalid number entered.")
        return default

def pause():
    input("\nPress Enter to continue...")

def initialize_database_and_tables():
    try:
        cursor.execute("CREATE DATABASE IF NOT EXISTS store_management")
        cursor.execute("USE store_management")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                product_id INT PRIMARY KEY AUTO_INCREMENT,
                name VARCHAR(200) NOT NULL,
                category VARCHAR(100),
                brand VARCHAR(100),
                price DECIMAL(10,2),
                quantity INT DEFAULT 0
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INT PRIMARY KEY AUTO_INCREMENT,
                name VARCHAR(200) NOT NULL,
                phone VARCHAR(20),
                email VARCHAR(200),
                address VARCHAR(300)
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                employee_id INT PRIMARY KEY AUTO_INCREMENT,
                name VARCHAR(200) NOT NULL,
                designation VARCHAR(100),
                salary DECIMAL(10,2),
                phone VARCHAR(20),
                email VARCHAR(200)
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                sale_id INT PRIMARY KEY AUTO_INCREMENT,
                customer_id INT,
                sale_date DATE,
                total_amount DECIMAL(12,2),
                employee_id INT,
                FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
                FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sales_items (
                sale_item_id INT PRIMARY KEY AUTO_INCREMENT,
                sale_id INT,
                product_id INT,
                quantity INT,
                price DECIMAL(10,2),
                FOREIGN KEY (sale_id) REFERENCES sales(sale_id),
                FOREIGN KEY (product_id) REFERENCES products(product_id)
            )
        """)
        con.commit()
        print("Database and tables initialized (store_management).")
    except mysql.connector.Error as err:
        con.rollback()
        print("Error initializing database/tables:", err)
        sys.exit(1)

def load_sample_data():
    try:
        sample_products = [
            ("Dell Laptop", "Electronics", "Dell", 55000.00, 5),
            ("HP Printer", "Electronics", "HP", 12000.00, 3),
            ("Office Chair", "Furniture", "Nilkamal", 3500.00, 10),
            ("LED Bulb", "Electrical", "Philips", 120.00, 40),
            ("Notebook", "Stationery", "Classmate", 50.00, 100),
            ("Pen", "Stationery", "Reynolds", 10.00, 200),
            ("Washing Machine", "Electronics", "LG", 25000.00, 2),
            ("T-Shirt", "Clothing", "Puma", 1500.00, 15),
            ("Jeans", "Clothing", "Levis", 2200.00, 10),
            ("Smartphone", "Electronics", "Samsung", 18000.00, 8)
        ]
        for p in sample_products:
            cursor.execute("SELECT 1 FROM products WHERE name=%s AND brand=%s LIMIT 1", (p[0], p[2]))
            if cursor.fetchone() is None:
                cursor.execute("INSERT INTO products (name, category, brand, price, quantity) VALUES (%s,%s,%s,%s,%s)", p)
        sample_customers = [
            ("Amit Sharma", "9876500001", "amit@example.com", "Delhi"),
            ("Priya Verma", "9876500002", "priya@example.com", "Mumbai"),
            ("Rohit Jain", "9876500003", "rohit@example.com", "Pune"),
            ("Sonal Gupta", "9876500004", "sonal@example.com", "Bangalore"),
            ("Rahul Singh", "9876500005", "rahul@example.com", "Hyderabad")
        ]
        for c in sample_customers:
            cursor.execute("SELECT 1 FROM customers WHERE phone=%s LIMIT 1", (c[1],))
            if cursor.fetchone() is None:
                cursor.execute("INSERT INTO customers (name, phone, email, address) VALUES (%s,%s,%s,%s)", c)
        sample_employees = [
            ("Vikas Mehta", "Manager", 40000.00, "9876500011", "vikas@example.com"),
            ("Nisha Patel", "Cashier", 20000.00, "9876500012", "nisha@example.com"),
            ("Anil Kumar", "Sales Executive", 18000.00, "9876500013", "anil@example.com")
        ]
        for e in sample_employees:
            cursor.execute("SELECT 1 FROM employees WHERE phone=%s LIMIT 1", (e[3],))
            if cursor.fetchone() is None:
                cursor.execute("INSERT INTO employees (name, designation, salary, phone, email) VALUES (%s,%s,%s,%s,%s)", e)
        con.commit()
        print("Sample data loaded (products, customers, employees).")
    except mysql.connector.Error as err:
        con.rollback()
        print("Error loading sample data:", err)

def add_product():
    try:
        name = input("Product Name: ").strip()
        category = input("Category: ").strip()
        brand = input("Brand: ").strip()
        price = safe_float("Price: ", default=0.0) or 0.0
        quantity = safe_int("Quantity: ", default=0) or 0
        cursor.execute("""
            INSERT INTO products (name, category, brand, price, quantity)
            VALUES (%s,%s,%s,%s,%s)
        """, (name, category, brand, price, quantity))
        con.commit()
        print("Product added.")
    except mysql.connector.Error as err:
        con.rollback()
        print("Database error while adding product:", err)

def view_products():
    try:
        cursor.execute("SELECT product_id, name, category, brand, price, quantity FROM products ORDER BY product_id")
        rows = cursor.fetchall()
        print("\n--- Products ---")
        for r in rows:
            print(f"ID:{r[0]} | {r[1]} | {r[2]} | {r[3]} | Price: {r[4]} | Stock: {r[5]}")
    except mysql.connector.Error as err:
        print("Database error:", err)

def search_products():
    try:
        keyword = input("Search keyword (name/category/brand): ").strip()
        q = """
            SELECT product_id, name, category, brand, price, quantity
            FROM products
            WHERE name LIKE %s OR category LIKE %s OR brand LIKE %s
        """
        pattern = f"%{keyword}%"
        cursor.execute(q, (pattern, pattern, pattern))
        rows = cursor.fetchall()
        print("\n--- Search Results ---")
        for r in rows:
            print(f"ID:{r[0]} | {r[1]} | {r[2]} | {r[3]} | Price: {r[4]} | Stock: {r[5]}")
    except mysql.connector.Error as err:
        print("Database error:", err)

def update_product():
    try:
        pid = safe_int("Enter Product ID to update: ")
        if pid is None:
            return
        cursor.execute("SELECT product_id FROM products WHERE product_id=%s", (pid,))
        if cursor.fetchone() is None:
            print("Product ID not found.")
            return
        name = input("New Name (leave blank to keep current): ").strip()
        category = input("New Category (leave blank to keep current): ").strip()
        brand = input("New Brand (leave blank to keep current): ").strip()
        price = input("New Price (leave blank to keep current): ").strip()
        quantity = input("New Quantity (leave blank to keep current): ").strip()
        updates = []
        params = []
        if name:
            updates.append("name=%s"); params.append(name)
        if category:
            updates.append("category=%s"); params.append(category)
        if brand:
            updates.append("brand=%s"); params.append(brand)
        if price:
            try:
                pval = float(price)
                updates.append("price=%s"); params.append(pval)
            except ValueError:
                print("Invalid price ignored.")
        if quantity:
            try:
                qval = int(quantity)
                updates.append("quantity=%s"); params.append(qval)
            except ValueError:
                print("Invalid quantity ignored.")
        if not updates:
            print("Nothing to update.")
            return
        sql = "UPDATE products SET " + ", ".join(updates) + " WHERE product_id=%s"
        params.append(pid)
        cursor.execute(sql, tuple(params))
        con.commit()
        print("Product updated.")
    except mysql.connector.Error as err:
        con.rollback()
        print("Database error while updating product:", err)

def delete_product():
    try:
        pid = safe_int("Enter Product ID to delete: ")
        if pid is None:
            return
        cursor.execute("SELECT product_id FROM products WHERE product_id=%s", (pid,))
        if cursor.fetchone() is None:
            print("Product ID not found.")
            return
        confirm = input(f"Are you sure you want to delete product ID {pid}? (y/n): ").strip().lower()
        if confirm != "y":
            print("Delete cancelled.")
            return
        cursor.execute("DELETE FROM products WHERE product_id=%s", (pid,))
        con.commit()
        print("Product deleted.")
    except mysql.connector.Error as err:
        con.rollback()
        print("Database error while deleting product:", err)

def low_stock_report(threshold=5):
    try:
        cursor.execute("SELECT product_id, name, quantity FROM products WHERE quantity <= %s ORDER BY quantity ASC", (threshold,))
        rows = cursor.fetchall()
        if not rows:
            print(f"No products with stock <= {threshold}")
            return
        print(f"\n--- Low stock products (<= {threshold}) ---")
        for r in rows:
            print(f"ID:{r[0]} | {r[1]} | Stock: {r[2]}")
    except mysql.connector.Error as err:
        print("Database error:", err)

def add_customer():
    try:
        name = input("Customer Name: ").strip()
        phone = input("Phone: ").strip()
        email = input("Email: ").strip()
        address = input("Address: ").strip()
        cursor.execute("INSERT INTO customers (name, phone, email, address) VALUES (%s,%s,%s,%s)", (name, phone, email, address))
        con.commit()
        print("Customer added.")
    except mysql.connector.Error as err:
        con.rollback()
        print("Database error while adding customer:", err)

def view_customers():
    try:
        cursor.execute("SELECT customer_id, name, phone, email, address FROM customers ORDER BY customer_id")
        rows = cursor.fetchall()
        print("\n--- Customers ---")
        for r in rows:
            print(f"ID:{r[0]} | {r[1]} | Phone: {r[2]} | Email: {r[3]} | Address: {r[4]}")
    except mysql.connector.Error as err:
        print("Database error:", err)

def search_customers():
    try:
        keyword = input("Search keyword (name/phone): ").strip()
        pattern = f"%{keyword}%"
        cursor.execute("SELECT customer_id, name, phone, email FROM customers WHERE name LIKE %s OR phone LIKE %s", (pattern, pattern))
        rows = cursor.fetchall()
        print("\n--- Search Results ---")
        for r in rows:
            print(f"ID:{r[0]} | {r[1]} | Phone: {r[2]} | Email: {r[3]}")
    except mysql.connector.Error as err:
        print("Database error:", err)

def update_customer():
    try:
        cid = safe_int("Enter Customer ID to update: ")
        if cid is None:
            return
        cursor.execute("SELECT customer_id FROM customers WHERE customer_id=%s", (cid,))
        if cursor.fetchone() is None:
            print("Customer ID not found.")
            return
        name = input("New Name (leave blank to keep current): ").strip()
        phone = input("New Phone (leave blank): ").strip()
        email = input("New Email (leave blank): ").strip()
        address = input("New Address (leave blank): ").strip()
        updates = []
        params = []
        if name:
            updates.append("name=%s"); params.append(name)
        if phone:
            updates.append("phone=%s"); params.append(phone)
        if email:
            updates.append("email=%s"); params.append(email)
        if address:
            updates.append("address=%s"); params.append(address)
        if not updates:
            print("Nothing to update.")
            return
        sql = "UPDATE customers SET " + ", ".join(updates) + " WHERE customer_id=%s"
        params.append(cid)
        cursor.execute(sql, tuple(params))
        con.commit()
        print("Customer updated.")
    except mysql.connector.Error as err:
        con.rollback()
        print("Database error while updating customer:", err)

def delete_customer():
    try:
        cid = safe_int("Enter Customer ID to delete: ")
        if cid is None:
            return
        cursor.execute("SELECT customer_id FROM customers WHERE customer_id=%s", (cid,))
        if cursor.fetchone() is None:
            print("Customer ID not found.")
            return
        confirm = input(f"Are you sure you want to delete customer ID {cid}? (y/n): ").strip().lower()
        if confirm != "y":
            print("Delete cancelled.")
            return
        cursor.execute("DELETE FROM customers WHERE customer_id=%s", (cid,))
        con.commit()
        print("Customer deleted.")
    except mysql.connector.Error as err:
        con.rollback()
        print("Database error while deleting customer:", err)

def add_employee():
    try:
        name = input("Employee Name: ").strip()
        designation = input("Designation: ").strip()
        salary = safe_float("Salary: ", default=0.0) or 0.0
        phone = input("Phone: ").strip()
        email = input("Email: ").strip()
        cursor.execute("INSERT INTO employees (name, designation, salary, phone, email) VALUES (%s,%s,%s,%s,%s)",
                       (name, designation, salary, phone, email))
        con.commit()
        print("Employee added.")
    except mysql.connector.Error as err:
        con.rollback()
        print("Database error while adding employee:", err)

def view_employees():
    try:
        cursor.execute("SELECT employee_id, name, designation, salary, phone FROM employees ORDER BY employee_id")
        rows = cursor.fetchall()
        print("\n--- Employees ---")
        for r in rows:
            print(f"ID:{r[0]} | {r[1]} | {r[2]} | Salary: {r[3]} | Phone: {r[4]}")
    except mysql.connector.Error as err:
        print("Database error:", err)

def update_employee():
    try:
        eid = safe_int("Enter Employee ID to update: ")
        if eid is None:
            return
        cursor.execute("SELECT employee_id FROM employees WHERE employee_id=%s", (eid,))
        if cursor.fetchone() is None:
            print("Employee ID not found.")
            return
        name = input("New Name (leave blank): ").strip()
        designation = input("New Designation (leave blank): ").strip()
        salary = input("New Salary (leave blank): ").strip()
        phone = input("New Phone (leave blank): ").strip()
        email = input("New Email (leave blank): ").strip()
        updates = []
        params = []
        if name:
            updates.append("name=%s"); params.append(name)
        if designation:
            updates.append("designation=%s"); params.append(designation)
        if salary:
            try:
                sval = float(salary)
                updates.append("salary=%s"); params.append(sval)
            except ValueError:
                print("Invalid salary ignored.")
        if phone:
            updates.append("phone=%s"); params.append(phone)
        if email:
            updates.append("email=%s"); params.append(email)
        if not updates:
            print("Nothing to update.")
            return
        sql = "UPDATE employees SET " + ", ".join(updates) + " WHERE employee_id=%s"
        params.append(eid)
        cursor.execute(sql, tuple(params))
        con.commit()
        print("Employee updated.")
    except mysql.connector.Error as err:
        con.rollback()
        print("Database error while updating employee:", err)

def delete_employee():
    try:
        eid = safe_int("Enter Employee ID to delete: ")
        if eid is None:
            return
        cursor.execute("SELECT employee_id FROM employees WHERE employee_id=%s", (eid,))
        if cursor.fetchone() is None:
            print("Employee ID not found.")
            return
        confirm = input(f"Are you sure you want to delete employee ID {eid}? (y/n): ").strip().lower()
        if confirm != "y":
            print("Delete cancelled.")
            return
        cursor.execute("DELETE FROM employees WHERE employee_id=%s", (eid,))
        con.commit()
        print("Employee deleted.")
    except mysql.connector.Error as err:
        con.rollback()
        print("Database error while deleting employee:", err)

def check_product_stock(pid):
    cursor.execute("SELECT quantity FROM products WHERE product_id=%s", (pid,))
    row = cursor.fetchone()
    return row[0] if row else None

def check_customer_exists(cid):
    cursor.execute("SELECT 1 FROM customers WHERE customer_id=%s", (cid,))
    return cursor.fetchone() is not None

def check_employee_exists(eid):
    cursor.execute("SELECT 1 FROM employees WHERE employee_id=%s", (eid,))
    return cursor.fetchone() is not None

def sell_items():
    try:
        cursor.execute("START TRANSACTION")
        print("\n--- Start Sale ---")
        cid = safe_int("Enter Customer ID (0 for walk-in / guest): ", default=0) or 0
        if cid != 0 and not check_customer_exists(cid):
            print("Customer not found. Cancel sale or add customer first.")
            cursor.execute("ROLLBACK")
            return
        eid = safe_int("Enter Employee ID (who handled sale): ")
        if eid is None or not check_employee_exists(eid):
            print("Employee not found. Cancel sale or add employee first.")
            cursor.execute("ROLLBACK")
            return
        items = []
        while True:
            pid = safe_int("Enter Product ID to sell (0 to finish): ", default=0) or 0
            if pid == 0:
                break
            cursor.execute("SELECT name, price, quantity FROM products WHERE product_id=%s", (pid,))
            prod = cursor.fetchone()
            if not prod:
                print("Product not found.")
                continue
            name, price, available = prod
            print(f"Product: {name} | Price: {price} | Available: {available}")
            qty = safe_int("Quantity: ", default=1) or 1
            if qty <= 0:
                print("Quantity must be at least 1.")
                continue
            if qty > available:
                print(f"Only {available} in stock.")
                continue
            items.append((pid, name, price, qty))
        if not items:
            print("Sale cancelled (no items).")
            cursor.execute("ROLLBACK")
            return
        total_amount = sum([price * qty for (_, _, price, qty) in items])
        sale_date = date.today()
        cursor.execute("INSERT INTO sales (customer_id, sale_date, total_amount, employee_id) VALUES (%s,%s,%s,%s)",
                       (cid if cid != 0 else None, sale_date, total_amount, eid))
        sale_id = cursor.lastrowid
        for pid, name, price, qty in items:
            cursor.execute("INSERT INTO sales_items (sale_id, product_id, quantity, price) VALUES (%s,%s,%s,%s)",
                           (sale_id, pid, qty, price))
            cursor.execute("UPDATE products SET quantity = quantity - %s WHERE product_id=%s", (qty, pid))
        con.commit()
        print("\nSale completed. Invoice:")
        print(f"Sale ID: {sale_id} | Date: {sale_date} | Employee ID: {eid} | Customer ID: {cid if cid!=0 else 'Walk-in'}")
        print("-" * 60)
        print("{:<4} {:<30} {:>8} {:>8} {:>10}".format("No", "Item", "Qty", "Price", "Subtotal"))
        for idx, (pid, name, price, qty) in enumerate(items, start=1):
            subtotal = qty * price
            print("{:<4} {:<30} {:>8} {:>8.2f} {:>10.2f}".format(idx, name[:30], qty, price, subtotal))
        print("-" * 60)
        print(f"{'TOTAL':<44} {total_amount:>10.2f}")
        print("-" * 60)
    except mysql.connector.Error as err:
        con.rollback()
        print("Database error during sale:", err)
    except Exception as e:
        con.rollback()
        print("Error during sale:", e)

def view_sales_history():
    try:
        cursor.execute("""
            SELECT s.sale_id, s.sale_date, COALESCE(c.name, 'Walk-in') AS customer,
                   s.total_amount, COALESCE(e.name, 'N/A') AS employee
            FROM sales s
            LEFT JOIN customers c ON s.customer_id = c.customer_id
            LEFT JOIN employees e ON s.employee_id = e.employee_id
            ORDER BY s.sale_date DESC
            LIMIT 200
        """)
        rows = cursor.fetchall()
        print("\n--- Sales History (latest 200) ---")
        for r in rows:
            print(f"SaleID:{r[0]} | Date:{r[1]} | Customer:{r[2]} | Total:{r[3]} | Employee:{r[4]}")
    except mysql.connector.Error as err:
        print("Database error:", err)

def view_sale_details():
    try:
        sid = safe_int("Enter Sale ID: ")
        if sid is None:
            return
        cursor.execute("""
            SELECT si.sale_item_id, p.name, si.quantity, si.price
            FROM sales_items si
            JOIN products p ON si.product_id = p.product_id
            WHERE si.sale_id = %s
        """, (sid,))
        rows = cursor.fetchall()
        if not rows:
            print("No items found for this sale.")
            return
        print(f"\n--- Sale Details for Sale ID {sid} ---")
        total = 0.0
        for r in rows:
            subtotal = r[2] * float(r[3])
            total += subtotal
            print(f"ItemID:{r[0]} | {r[1]} | Qty:{r[2]} | Price:{r[3]} | Subtotal:{subtotal:.2f}")
        print(f"Total for sale: {total:.2f}")
    except mysql.connector.Error as err:
        print("Database error:", err)

def total_inventory_report():
    try:
        cursor.execute("SELECT COUNT(*) FROM products")
        total_titles = cursor.fetchone()[0]
        cursor.execute("SELECT COALESCE(SUM(price * quantity),0) FROM products")
        stock_value = cursor.fetchone()[0] or 0
        print("\n--- Inventory Summary ---")
        print(f"Total product SKUs: {total_titles}")
        print(f"Total stock value (price * qty): {stock_value:.2f}")
    except mysql.connector.Error as err:
        print("Database error:", err)

def top_selling_products(limit=5):
    try:
        cursor.execute("""
            SELECT p.product_id, p.name, COALESCE(SUM(si.quantity),0) AS total_sold
            FROM products p
            LEFT JOIN sales_items si ON p.product_id = si.product_id
            GROUP BY p.product_id, p.name
            ORDER BY total_sold DESC
            LIMIT %s
        """, (limit,))
        rows = cursor.fetchall()
        print(f"\n--- Top {limit} Selling Products ---")
        for r in rows:
            print(f"ProductID:{r[0]} | {r[1]} | Sold: {r[2]}")
    except mysql.connector.Error as err:
        print("Database error:", err)

def revenue_report():
    try:
        cursor.execute("SELECT COALESCE(SUM(total_amount),0) FROM sales")
        total_revenue = cursor.fetchone()[0] or 0
        print("\n--- Revenue ---")
        print(f"Total Revenue (all time): {total_revenue:.2f}")
        cursor.execute("""
            SELECT sale_date, COALESCE(SUM(total_amount),0) FROM sales
            WHERE sale_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
            GROUP BY sale_date
            ORDER BY sale_date DESC
            LIMIT 30
        """)
        rows = cursor.fetchall()
        print("\nRevenue by day (last 30 days):")
        for r in rows:
            print(f"{r[0]} : {r[1]:.2f}")
    except mysql.connector.Error as err:
        print("Database error:", err)

def employee_sales_report(limit=10):
    try:
        cursor.execute("""
            SELECT e.employee_id, e.name, COALESCE(SUM(s.total_amount), 0) AS total_sales
            FROM employees e
            LEFT JOIN sales s ON e.employee_id = s.employee_id
            GROUP BY e.employee_id, e.name
            ORDER BY total_sales DESC
            LIMIT %s
        """, (limit,))
        rows = cursor.fetchall()
        print(f"\n--- Top {limit} Employees by Sales ---")
        for r in rows:
            print(f"EmployeeID:{r[0]} | {r[1]} | Sales: {r[2]:.2f}")
    except mysql.connector.Error as err:
        print("Database error:", err)

def product_menu():
    while True:
        print("\n--- Product Management ---")
        print("1. Add Product")
        print("2. View Products")
        print("3. Search Products")
        print("4. Update Product")
        print("5. Delete Product")
        print("6. Low Stock Report")
        print("7. Back")
        choice = input("Choice: ").strip()
        if choice == "1":
            add_product(); pause()
        elif choice == "2":
            view_products(); pause()
        elif choice == "3":
            search_products(); pause()
        elif choice == "4":
            update_product(); pause()
        elif choice == "5":
            delete_product(); pause()
        elif choice == "6":
            thr = safe_int("Threshold (default 5): ", default=5) or 5
            low_stock_report(thr); pause()
        elif choice == "7":
            break
        else:
            print("Invalid choice.")

def customer_menu():
    while True:
        print("\n--- Customer Management ---")
        print("1. Add Customer")
        print("2. View Customers")
        print("3. Search Customers")
        print("4. Update Customer")
        print("5. Delete Customer")
        print("6. Back")
        choice = input("Choice: ").strip()
        if choice == "1":
            add_customer(); pause()
        elif choice == "2":
            view_customers(); pause()
        elif choice == "3":
            search_customers(); pause()
        elif choice == "4":
            update_customer(); pause()
        elif choice == "5":
            delete_customer(); pause()
        elif choice == "6":
            break
        else:
            print("Invalid choice.")

def employee_menu():
    while True:
        print("\n--- Employee Management ---")
        print("1. Add Employee")
        print("2. View Employees")
        print("3. Update Employee")
        print("4. Delete Employee")
        print("5. Back")
        choice = input("Choice: ").strip()
        if choice == "1":
            add_employee(); pause()
        elif choice == "2":
            view_employees(); pause()
        elif choice == "3":
            update_employee(); pause()
        elif choice == "4":
            delete_employee(); pause()
        elif choice == "5":
            break
        else:
            print("Invalid choice.")

def sales_menu():
    while True:
        print("\n--- Sales & Billing ---")
        print("1. Sell Items")
        print("2. View Sales History")
        print("3. View Sale Details")
        print("4. Back")
        choice = input("Choice: ").strip()
        if choice == "1":
            sell_items(); pause()
        elif choice == "2":
            view_sales_history(); pause()
        elif choice == "3":
            view_sale_details(); pause()
        elif choice == "4":
            break
        else:
            print("Invalid choice.")

def reports_menu():
    while True:
        print("\n--- Reports ---")
        print("1. Inventory Summary")
        print("2. Top Selling Products")
        print("3. Revenue Report")
        print("4. Employee Sales Report")
        print("5. Back")
        choice = input("Choice: ").strip()
        if choice == "1":
            total_inventory_report(); pause()
        elif choice == "2":
            n = safe_int("Top N (default 5): ", default=5) or 5
            top_selling_products(n); pause()
        elif choice == "3":
            revenue_report(); pause()
        elif choice == "4":
            n = safe_int("Top N employees (default 10): ", default=10) or 10
            employee_sales_report(n); pause()
        elif choice == "5":
            break
        else:
            print("Invalid choice.")

def main_menu():
    initialize_database_and_tables()
    while True:
        print("\n==============================================")
        print("           STORE MANAGEMENT SYSTEM")
        print("==============================================")
        print("1. Product Management")
        print("2. Customer Management")
        print("3. Employee Management")
        print("4. Sales & Billing")
        print("5. Reports")
        print("6. Load Sample Data (for testing)")
        print("7. Exit")
        choice = input("Enter choice: ").strip()
        if choice == "1":
            product_menu()
        elif choice == "2":
            customer_menu()
        elif choice == "3":
            employee_menu()
        elif choice == "4":
            sales_menu()
        elif choice == "5":
            reports_menu()
        elif choice == "6":
            load_sample_data(); pause()
        elif choice == "7":
            print("Exiting... closing DB connection.")
            try:
                cursor.close()
                con.close()
            except Exception:
                pass
            print("Goodbye")
            sys.exit(0)
        else:
            print("Invalid choice — try again.")

if __name__ == "__main__":
    main_menu()
