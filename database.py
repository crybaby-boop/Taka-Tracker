import sqlite3
from datetime import datetime
import calendar
import csv

class ExpenseDatabase:
    """Database class for expense tracker"""
    
    def __init__(self, db_name="expenses.db"):
        self.db_name = db_name
        self.init_database()
    
    def init_database(self):
        """Initialize database with tables"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Create tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY,
                name TEXT UNIQUE NOT NULL,
                description TEXT,
                budget_limit REAL DEFAULT 0.0
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                category_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                description TEXT,
                payment_method TEXT DEFAULT 'Cash',
                FOREIGN KEY (category_id) REFERENCES categories (id)
                ON DELETE CASCADE
            )
        ''')
        
        # Insert default categories if none exist
        cursor.execute('SELECT COUNT(*) FROM categories')
        if cursor.fetchone()[0] == 0:
            default_categories = [
                ('Food & Dining', 'Restaurants, groceries, snacks'),
                ('Transportation', 'Fuel, public transport, taxi'),
                ('Housing', 'Rent, utilities, maintenance'),
                ('Entertainment', 'Movies, concerts, subscriptions'),
                ('Shopping', 'Clothing, electronics, household'),
                ('Healthcare', 'Medicines, doctor visits'),
                ('Education', 'Courses, books, tuition'),
                ('Personal Care', 'Haircuts, cosmetics, gym'),
                ('Travel', 'Flights, hotels, vacations'),
                ('Gifts & Donations', 'Presents, charity'),
                ('Miscellaneous', 'Other expenses')
            ]
            
            for name, description in default_categories:
                cursor.execute('''
                    INSERT INTO categories (name, description)
                    VALUES (?, ?)
                ''', (name, description))
        
        conn.commit()
        conn.close()
    
    # Expense Methods
    def add_expense(self, category_id, amount, description="", payment_method="Cash", expense_date=None):
        """Add a new expense"""
        if expense_date is None:
            expense_date = datetime.now().strftime("%Y-%m-%d")

        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO expenses (date, category_id, amount, description, payment_method)
            VALUES (?, ?, ?, ?, ?)
        ''', (expense_date, category_id, amount, description, payment_method))

        expense_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return expense_id

    def update_expense(self, expense_id, category_id, amount, description, payment_method, expense_date):
        """Update an expense"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute('''
            UPDATE expenses
            SET date = ?, category_id = ?, amount = ?, description = ?, payment_method = ?
            WHERE id = ?
        ''', (expense_date, category_id, amount, description, payment_method, expense_id))

        conn.commit()
        conn.close()

    def delete_expense(self, expense_id):
        """Delete an expense"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM expenses WHERE id = ?', (expense_id,))
        affected = cursor.rowcount
        conn.commit()
        conn.close()
        return affected > 0

    def get_expense_by_id(self, expense_id):
        """Get expense by ID"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT e.id, e.date, c.name, e.amount, e.description, e.payment_method
            FROM expenses e
            JOIN categories c ON e.category_id = c.id
            WHERE e.id = ?
        ''', (expense_id,))

        result = cursor.fetchone()
        conn.close()
        return result

    def get_filtered_expenses(self, month, year, category):
        """Get filtered expenses"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        query = '''
            SELECT e.id, e.date, c.name, e.amount, e.description, e.payment_method
            FROM expenses e
            JOIN categories c ON e.category_id = c.id
            WHERE 1=1
        '''
        params = []

        if month != 'All':
            query += ' AND strftime("%m", e.date) = ?'
            params.append(f"{list(calendar.month_name).index(month):02d}")

        if year != 'All':
            query += ' AND strftime("%Y", e.date) = ?'
            params.append(year)

        if category != 'All':
            query += ' AND c.name = ?'
            params.append(category)

        query += ' ORDER BY e.id ASC'

        cursor.execute(query, params)
        result = cursor.fetchall()
        conn.close()
        return result

    def get_recent_expenses(self, limit=10):
        """Get recent expenses"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT e.date, c.name, e.amount, e.description, e.payment_method
            FROM expenses e
            JOIN categories c ON e.category_id = c.id
            ORDER BY e.date DESC
            LIMIT ?
        ''', (limit,))
        
        result = cursor.fetchall()
        conn.close()
        return result

    # Summary Methods
    def get_monthly_total(self, year, month):
        """Get total expenses for a specific month"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT COALESCE(SUM(amount), 0) 
            FROM expenses 
            WHERE strftime('%Y', date) = ? 
            AND strftime('%m', date) = ?
        ''', (str(year), f"{month:02d}"))
        
        result = cursor.fetchone()[0]
        conn.close()
        return result

    def get_daily_average(self, year, month):
        """Get daily average for a month"""
        total = self.get_monthly_total(year, month)
        days_in_month = calendar.monthrange(year, month)[1]
        return total / days_in_month if days_in_month > 0 else 0

    def get_expense_count(self, year, month):
        """Get number of expenses for a month"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT COUNT(*) 
            FROM expenses 
            WHERE strftime('%Y', date) = ? 
            AND strftime('%m', date) = ?
        ''', (str(year), f"{month:02d}"))
        
        result = cursor.fetchone()[0]
        conn.close()
        return result

    def get_last_6_months_data(self):
        """Get data for last 6 months"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT strftime('%Y-%m', date) as month_year,
                   COALESCE(SUM(amount), 0) as total
            FROM expenses
            WHERE date >= date('now', '-6 months')
            GROUP BY month_year
            ORDER BY month_year DESC
            LIMIT 6
        ''')
        
        result = cursor.fetchall()
        conn.close()
        return result

    def get_monthly_summary(self, year):
        """Get monthly summary for a year"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT 
                strftime('%m', date) as month,
                COALESCE(SUM(amount), 0) as total,
                COALESCE(AVG(amount), 0) as avg_daily,
                COALESCE(MAX(amount), 0) as largest,
                COUNT(*) as count
            FROM expenses
            WHERE strftime('%Y', date) = ?
            GROUP BY month
            ORDER BY month
        ''', (str(year),))

        result = cursor.fetchall()
        conn.close()
        return result

    def get_category_summary(self):
        """Get category summary"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT c.name, COALESCE(SUM(e.amount), 0) as total
            FROM categories c
            LEFT JOIN expenses e ON c.id = e.category_id
            GROUP BY c.id, c.name
            ORDER BY total DESC
        ''')

        result = cursor.fetchall()
        conn.close()
        return result

    def get_yearly_summary(self):
        """Get yearly summary"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT 
                strftime('%Y', date) as year,
                COALESCE(SUM(amount), 0) as total
            FROM expenses
            GROUP BY year
            ORDER BY year DESC
        ''')

        result = cursor.fetchall()
        conn.close()
        return result

    def get_total_between_dates(self, start_date, end_date):
        """Return total spent between two dates (inclusive)."""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE date BETWEEN ? AND ?', 
                      (start_date, end_date))
        result = cursor.fetchone()[0] or 0.0
        conn.close()
        return float(result)

    def get_today_total(self, for_date=None):
        """Get total spent for a specific date (defaults to today)."""
        from datetime import date
        d = for_date or date.today().isoformat()
        return self.get_total_between_dates(d, d)

    def get_week_spent_so_far(self, ref_date=None):
        """Get total spent from start of current week through ref_date."""
        from datetime import date, timedelta
        ref = date.fromisoformat(ref_date) if isinstance(ref_date, str) else (ref_date or date.today())
        start_of_week = ref - timedelta(days=ref.weekday())
        return self.get_total_between_dates(start_of_week.isoformat(), ref.isoformat())

    # Category Methods
    def get_categories(self):
        """Get all categories"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('SELECT id, name, description FROM categories ORDER BY id')
        result = cursor.fetchall()
        conn.close()
        return result

    def get_category_id_by_name(self, category_name):
        """Get category ID by name"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('SELECT id FROM categories WHERE name = ?', (category_name,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None

    def get_category_count(self):
        """Get number of categories"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM categories')
        result = cursor.fetchone()[0]
        conn.close()
        return result

    def add_category(self, name, description=""):
        """Add a new category"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO categories (name, description)
            VALUES (?, ?)
        ''', (name, description))

        category_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return category_id

    def delete_category(self, category_id):
        """Delete a category"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM categories WHERE id = ?', (category_id,))
        conn.commit()
        conn.close()

    def get_categories_with_counts(self):
        """Get categories with expense counts"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT 
                c.id,
                c.name,
                c.description,
                c.budget_limit,
                COUNT(e.id) as expense_count
            FROM categories c
            LEFT JOIN expenses e ON c.id = e.category_id
            GROUP BY c.id, c.name, c.description, c.budget_limit
            ORDER BY c.id
        ''')

        result = cursor.fetchall()
        conn.close()
        return result

    # Budget Methods
    def set_budget_limit(self, category_id, budget_limit):
        """Set budget limit for a category"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute('''
            UPDATE categories
            SET budget_limit = ?
            WHERE id = ?
        ''', (budget_limit, category_id))

        conn.commit()
        conn.close()

    def get_budget_overview(self):
        """Get budget overview for all categories"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                c.name,
                c.budget_limit,
                COALESCE(SUM(e.amount), 0) as spent,
                CASE 
                    WHEN c.budget_limit > 0 THEN c.budget_limit - COALESCE(SUM(e.amount), 0)
                    ELSE 0
                END as remaining,
                CASE 
                    WHEN c.budget_limit > 0 THEN (COALESCE(SUM(e.amount), 0) / c.budget_limit) * 100
                    ELSE 0
                END as percentage
            FROM categories c
            LEFT JOIN expenses e ON c.id = e.category_id
            GROUP BY c.id, c.name, c.budget_limit
            HAVING c.budget_limit > 0
            ORDER BY percentage DESC
        ''')
        
        result = cursor.fetchall()
        conn.close()
        return result

    # Export and Utility Methods
    def export_to_csv(self, filename):
        """Export expenses to CSV"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT e.date, c.name, e.amount, e.description, e.payment_method
            FROM expenses e
            JOIN categories c ON e.category_id = c.id
            ORDER BY e.date DESC
        ''')

        expenses = cursor.fetchall()
        conn.close()

        with open(filename, 'w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['Date', 'Category', 'Amount', 'Description', 'Payment Method'])
            writer.writerows(expenses)

        return len(expenses)

    def clear_all_data(self):
        """Clear all data from database"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute('DELETE FROM expenses')
        cursor.execute('DELETE FROM categories WHERE name NOT IN (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                      ('Food & Dining', 'Transportation', 'Housing', 'Entertainment',
                       'Shopping', 'Healthcare', 'Education', 'Personal Care',
                       'Travel', 'Gifts & Donations', 'Miscellaneous'))
        cursor.execute('UPDATE categories SET budget_limit = 0')

        conn.commit()
        conn.close()