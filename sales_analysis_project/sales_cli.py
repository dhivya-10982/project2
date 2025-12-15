import mysql.connector
from datetime import date
from colorama import Fore, Style, init
from rich.console import Console
from rich.table import Table

# Initialize colorama and rich console
init(autoreset=True)
console = Console()

# ---------------- Database Connection ---------------- #
def get_connection():
    """Establish and return a new database connection."""
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="nike123",
        database="sales_db"
    )

# ---------------- Utility Functions ---------------- #
def format_inr(amount: int) -> str:
    """Format integer amount in Indian currency style."""
    amount = int(amount)
    s = str(amount)[::-1]
    parts = [s[:3]]
    s = s[3:]
    while s:
        parts.append(s[:2])
        s = s[2:]
    return "Rs " + ",".join(parts)[::-1]

# ---------------- Core Features ---------------- #
def add_sale():
    """Add a new sale record with automatic total calculation."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        customer_id = int(input(Fore.CYAN + "Enter customer ID: " + Style.RESET_ALL))
        product_id = int(input(Fore.CYAN + "Enter product ID: " + Style.RESET_ALL))
        quantity = int(input(Fore.CYAN + "Enter quantity: " + Style.RESET_ALL))
    except ValueError:
        print(Fore.RED + " Invalid input! Please enter numbers only.")
        conn.close()
        return

    today = date.today()

    try:
        # Get product price
        cursor.execute("SELECT price FROM products WHERE product_id = %s", (product_id,))
        result = cursor.fetchone()
        if not result:
            print(Fore.RED + "Product not found! Please try again.")
            return

        price = result[0]
        total = quantity * price

        # Insert sale
        cursor.execute("""
            INSERT INTO sales (sale_date, customer_id, product_id, quantity, total)
            VALUES (%s, %s, %s, %s, %s)
        """, (today, customer_id, product_id, quantity, total))
        conn.commit()

        update_totals()
        print(Fore.GREEN + f" Sale added successfully. Total = {format_inr(total)}")

    except Exception as e:
        print(Fore.RED + f"Error adding sale: {e}")
    finally:
        conn.close()


def view_monthly_sales():
    """View sales for a specific month (YYYY-MM)."""
    conn = get_connection()
    cursor = conn.cursor()

    month_input = input(Fore.CYAN + "Enter month in YYYY-MM format (e.g., 2025-08): " + Style.RESET_ALL).strip()

    try:
        cursor.execute("""
            SELECT s.sale_date, c.name, p.product_name, s.quantity, s.total
            FROM sales s
            JOIN customers c ON s.customer_id = c.customer_id
            JOIN products p ON s.product_id = p.product_id
            WHERE DATE_FORMAT(s.sale_date, '%Y-%m') = %s
            ORDER BY s.sale_date;
        """, (month_input,))
        rows = cursor.fetchall()

        if rows:
            table = Table(title=f" Sales for {month_input}", header_style="bold magenta")
            table.add_column("Date", style="cyan")
            table.add_column("Customer", style="green")
            table.add_column("Product", style="yellow")
            table.add_column("Quantity", justify="right")
            table.add_column("Total", justify="right", style="bold red")

            for row in rows:
                table.add_row(str(row[0]), row[1], row[2], str(row[3]), format_inr(row[4]))

            console.print(table)
        else:
            print(Fore.YELLOW + f"No sales found for {month_input}.")
    except Exception as e:
        print(Fore.RED + f"Error: {e}")
    finally:
        conn.close()


def view_sales():
    """View all sales with details in a formatted table."""
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT s.sales_id, s.sale_date, c.name, p.product_name, s.quantity, s.total
            FROM sales s
            JOIN customers c ON s.customer_id = c.customer_id
            JOIN products p ON s.product_id = p.product_id
        """)
        rows = cursor.fetchall()

        if rows:
            table = Table(title=" All Sales", header_style="bold blue")
            table.add_column("Sale ID", justify="right")
            table.add_column("Date", style="cyan")
            table.add_column("Customer", style="green")
            table.add_column("Product", style="yellow")
            table.add_column("Quantity", justify="right")
            table.add_column("Total", justify="right", style="bold red")

            for row in rows:
                table.add_row(str(row[0]), str(row[1]), row[2], row[3], str(row[4]), format_inr(row[5]))

            console.print(table)
        else:
            print(Fore.YELLOW + "No sales found.")
    except Exception as e:
        print(Fore.RED + f"Error: {e}")
    finally:
        conn.close()


def view_table():
    """View any table (customers/products/sales) dynamically in a pretty format."""
    conn = get_connection()
    cursor = conn.cursor()
    table_name = input(Fore.CYAN + "Enter table name (customers/products/sales): " + Style.RESET_ALL).strip()

    try:
        cursor.execute(f"SELECT * FROM {table_name}")
        rows = cursor.fetchall()
        if rows:
            table = Table(title=f" {table_name.capitalize()} Table", header_style="bold green")
            for desc in cursor.description:
                table.add_column(desc[0], style="cyan")

            for row in rows:
                table.add_row(*[str(x) if x is not None else "" for x in row])

            console.print(table)
        else:
            print(Fore.YELLOW + f"No records found in {table_name}.")
    except Exception as e:
        print(Fore.RED + f" Error: {e}")
    finally:
        conn.close()


def update_totals():
    """Recalculate and update totals for all sales records."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE sales s
            JOIN products p ON s.product_id = p.product_id
            SET s.total = s.quantity * p.price
            WHERE s.total IS NULL OR s.total = 0
        """)
        conn.commit()
        print(Fore.GREEN + "Sales totals updated successfully!")
    except Exception as e:
        print(Fore.RED + f" Error: {e}")
    finally:
        conn.close()

# ---------------- Menu ---------------- #
def menu():
    """Display the main menu and handle user choices."""
    while True:
        print(Fore.MAGENTA + "\n━━━ Sales Management ━━━" + Style.RESET_ALL)
        print(Fore.YELLOW + "[a] ➝ Add Sale")
        print("[b] ➝ View Sales")
        print("[c] ➝ View Monthly Sales")
        print("[d] ➝ View Table")
        print("[e] ➝ Update Totals")
        print(Fore.RED + "[x] ➝ Exit")

        sub = input(Fore.CYAN + "\nChoose an option: " + Style.RESET_ALL).lower()

        if sub == "a":
            add_sale()
        elif sub == "b":
            view_sales()
        elif sub == "c":
            view_monthly_sales()
        elif sub == "d":
            view_table()
        elif sub == "e":
            update_totals()
        elif sub in ["x", "exit"]:
            print(Fore.GREEN + "Exiting... Goodbye!")
            break
        else:
            print(Fore.RED + " Invalid choice, try again.")

# ---------------- Run ---------------- #
if __name__ == "__main__":
    menu()
