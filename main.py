import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from datetime import datetime, date
import calendar
import json
import os
import shutil
from tkcalendar import DateEntry
from database import ExpenseDatabase
from gui_components import UIComponents

class ExpenseTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker")
        self.root.geometry("1200x700")
        
        # Configure styles
        self.colors = UIComponents.setup_styles()
        
        # Initialize database
        self.db = ExpenseDatabase()
        
        # Initialize navigation history
        self.page_history = []
        self.current_view = None
        
        # Create main container
        self.main_container = ttk.Frame(root)
        self.main_container.pack(fill=tk.BOTH, expand=True)
        
        # Load preferences
        self.load_preferences()
        
        # Show navigation menu
        self.show_nav_menu()
        
        # Start background budget checks
        self.check_budget_alerts()
        
        # Center the window
        self.center_window()
    
    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def format_currency(self, amount: float) -> str:
        """Return an amount formatted with the current currency."""
        curr = self.preferences.get('currency', 'BDT').upper()
        if curr == 'BDT':
            symbol = '৳'
        else:
            symbol = curr + ' '
        return f"{symbol}{amount:.2f}"

    def currency_prefix(self) -> str:
        """Return just the currency prefix/symbol for labels."""
        curr = self.preferences.get('currency', 'BDT').upper()
        return '৳' if curr == 'BDT' else curr
    
    # Navigation Methods
    def navigate(self, command):
        """Switch to a new view, recording history for back button."""
        if hasattr(self, 'current_view') and self.current_view:
            self.page_history.append(self.current_view)
        self.current_view = command
        command()
        self.update_back_button()

    def go_back(self):
        """Navigate to the previous view if available."""
        if self.page_history:
            cmd = self.page_history.pop()
            self.current_view = cmd
            cmd()
        self.update_back_button()

    def update_back_button(self):
        """Show or hide the back button depending on history."""
        if hasattr(self, 'back_button'):
            if self.page_history:
                self.back_button.config(state='normal')
            else:
                self.back_button.config(state='disabled')

    def clear_main_container(self):
        """Remove everything from the main container"""
        for widget in self.main_container.winfo_children():
            widget.destroy()

    def clear_content(self):
        """Clear the content area"""
        for widget in self.content_area.winfo_children():
            widget.destroy()
    
    # UI Creation Methods
    def show_nav_menu(self):
        """Display a full window menu of navigation buttons before the main UI loads."""
        self.clear_main_container()

        menu_frame = ttk.Frame(self.main_container, style='Menu.TFrame')
        menu_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(menu_frame, text="💼 Welcome to Expense Tracker",
                  style='Menu.TLabel').pack(pady=30)

        nav_buttons = [
            ("📊 Dashboard", self.show_dashboard, "View key metrics and recent activity"),
            ("➕ Add Expense", self.show_add_expense, "Add a new expense entry"),
            ("📋 All Expenses", self.show_all_expenses, "View and manage all expenses"),
            ("🎯 Budget", self.show_budget, "Set and track your budgets"),
            ("🔔 Reminders", self.show_reminders, "Configure budget reminders"),
            ("🗂️ Categories", self.show_categories, "Manage expense categories"),
            ("⚙️ Settings", self.show_settings, "Change app preferences")
        ]

        for text, cmd, tip in nav_buttons:
            btn = ttk.Button(menu_frame, text=text,
                             style='Menu.TButton',
                             command=lambda c=cmd: self.start_app(c),
                             width=30)
            btn.pack(pady=7)
            UIComponents.add_tooltip(btn, tip)

        ttk.Label(menu_frame, text="(Click an option to continue)").pack(pady=20)

    def start_app(self, initial_command=None):
        """Construct main UI and display an initial page."""
        self.page_history = [self.show_nav_menu]
        self.current_view = None
        self.clear_main_container()
        self.create_main_content()
        
        if initial_command:
            self.current_view = initial_command
            initial_command()
        else:
            self.show_dashboard()
        self.update_back_button()

    def create_main_content(self):
        """Create the main content area"""
        self.main_content = ttk.Frame(self.main_container, style='Main.TFrame')
        self.main_content.pack(fill=tk.BOTH, expand=True)
        
        # Header
        self.header = ttk.Frame(self.main_content, height=60, style='Card.TFrame')
        self.header.pack(fill=tk.X, padx=20, pady=10)
        self.header.pack_propagate(False)
        
        # Back button
        self.back_button = ttk.Button(self.header, text="← Back", command=self.go_back)
        self.back_button.pack(side=tk.LEFT, padx=5)
        self.update_back_button()
        
        # Title label
        self.title_label = ttk.Label(self.header, text="Dashboard", 
                                    style='Header.TLabel',
                                    background='white')
        self.title_label.pack(side=tk.LEFT, padx=20, pady=15)
        
        # Current month/year display
        current_date = datetime.now()
        self.date_label = ttk.Label(self.header, 
                                   text=f"{current_date.strftime('%B %Y')}",
                                   font=('Helvetica', 12),
                                   background='white')
        self.date_label.pack(side=tk.RIGHT, padx=20, pady=15)
        
        # Alert label
        self.alert_var = tk.StringVar(value='')
        self.alert_label = ttk.Label(self.header, textvariable=self.alert_var,
                                     font=('Helvetica', 10, 'bold'),
                                     foreground=self.colors['danger'],
                                     background='white', justify=tk.RIGHT)
        
        # Content area
        self.content_area = ttk.Frame(self.main_content, style='Main.TFrame')
        self.content_area.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
    
    # View Methods
    def show_dashboard(self):
        """Show dashboard view"""
        self.clear_content()
        self.title_label.config(text="💰 Dashboard")
        
        # Create a grid for dashboard widgets
        dashboard_frame = ttk.Frame(self.content_area, style='Main.TFrame')
        dashboard_frame.pack(fill=tk.BOTH, expand=True)
        
        # Get current month data
        current_month = datetime.now().month
        current_year = datetime.now().year
        
        monthly_total = self.db.get_monthly_total(current_year, current_month)
        daily_average = self.db.get_daily_average(current_year, current_month)
        category_count = self.db.get_category_count()
        expense_count = self.db.get_expense_count(current_year, current_month)
        today_total = self.db.get_today_total()

        # Compute remaining budgets
        self.load_preferences()
        prefs = self.preferences or {}
        week_spent = float(self.db.get_week_spent_so_far())
        month_spent_so_far = float(self.db.get_total_between_dates(
            date(current_year, current_month, 1).isoformat(), 
            date.today().isoformat()
        ))

        weekly_budget = float(prefs.get('weekly_budget', 0) or 0)
        monthly_budget = float(prefs.get('monthly_budget', 0) or 0)

        weekly_remaining = (weekly_budget - week_spent) if weekly_budget > 0 else None
        monthly_remaining = (monthly_budget - month_spent_so_far) if monthly_budget > 0 else None

        def _format_rem(val):
            if val is None:
                return "Not set"
            if val >= 0:
                return f"{self.format_currency(val)} left"
            return f"Over {self.format_currency(abs(val))}"

        weekly_text = _format_rem(weekly_remaining)
        monthly_text = _format_rem(monthly_remaining)
        weekly_color = "#040404" if weekly_remaining is None else (self.colors['success'] if weekly_remaining >= 0 else self.colors['danger'])
        monthly_color = "#0A0A0A" if monthly_remaining is None else (self.colors['success'] if monthly_remaining >= 0 else self.colors['danger'])

        # Row 1: Quick Stats
        stats_row = ttk.Frame(dashboard_frame, style='Main.TFrame')
        stats_row.pack(fill=tk.X, pady=(0, 20))
        
        stats_data = [
            ("💰 Monthly Total", self.format_currency(monthly_total), self.colors['accent']),
            ("☀️ Today Spent", self.format_currency(today_total), "#521a1a"),
            ("🕒 Weekly Remaining", weekly_text, weekly_color),
            ("📆 Monthly Remaining", monthly_text, monthly_color),
            ("📅 Daily Average", self.format_currency(daily_average), self.colors['success']),
            ("🗂️ Categories", str(category_count), "#61620f")
        ]

        columns = 3
        for idx, (title, value, color) in enumerate(stats_data):
            row = idx // columns
            col = idx % columns
            card = UIComponents.create_stat_card(stats_row, title, value, color)
            card.grid(row=row, column=col, sticky='nsew', padx=5, pady=5)
            stats_row.grid_columnconfigure(col, weight=1)
        
        # Row 2: Chart and Recent Expenses
        middle_row = ttk.Frame(dashboard_frame, style='Main.TFrame')
        middle_row.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Left: Expense Chart
        chart_frame = ttk.LabelFrame(middle_row, text=" Monthly Spending Trend", 
                                    style='Card.TFrame')
        chart_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        months_data = self.db.get_last_6_months_data()
        UIComponents.create_expense_chart(chart_frame, months_data, self.preferences.get('currency', 'BDT'))
        
        # Right: Recent Expenses
        recent_frame = ttk.LabelFrame(middle_row, text=" Recent Expenses", 
                                     style='Card.TFrame')
        recent_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.create_recent_expenses_tree(recent_frame)
        
        # Row 3: Budget Overview
        budget_frame = ttk.LabelFrame(dashboard_frame, text=" Budget Overview", 
                                     style='Card.TFrame')
        budget_frame.pack(fill=tk.BOTH, expand=True)
        
        self.create_budget_overview(budget_frame)

    def create_recent_expenses_tree(self, parent):
        """Create treeview for recent expenses"""
        columns = ('Date', 'Category', 'Amount', 'Description')
        tree = ttk.Treeview(parent, columns=columns, show='headings', height=8)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        tree.column('Description', width=200)
        
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        recent_expenses = self.db.get_recent_expenses(limit=10)
        for expense in recent_expenses:
            tree.insert('', tk.END, values=expense)

    def create_budget_overview(self, parent):
        """Create budget overview section"""
        budget_data = self.db.get_budget_overview()
        
        if budget_data:
            for category, budget, spent, remaining, percentage in budget_data:
                if budget > 0:
                    UIComponents.create_budget_bar(parent, category, budget, spent, 
                                                  remaining, percentage, self.colors)
        else:
            ttk.Label(parent, text="No budgets set. Go to Budget section to set budgets.",
                     style='Main.TLabel').pack(pady=20)

    def show_add_expense(self):
        """Show add expense form"""
        self.clear_content()
        self.title_label.config(text="Add New Expense")
        
        form_frame = ttk.Frame(self.content_area, style='Card.TFrame', padding=30)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        fields = [
            ("Date:", "date"),
            ("Category:", "category"),
            ("Amount:", "amount"),
            ("Description:", "description"),
            ("Payment Method:", "payment_method")
        ]
        
        self.form_vars = {}
        
        for i, (label_text, field_name) in enumerate(fields):
            row = ttk.Frame(form_frame, style='Main.TFrame')
            row.pack(fill=tk.X, pady=10)
            
            label = ttk.Label(row, text=label_text, width=15, 
                            font=('Helvetica', 11),
                            style='Main.TLabel')
            label.pack(side=tk.LEFT, padx=(0, 10))
            
            if field_name == "date":
                date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
                date_entry = DateEntry(row, textvariable=date_var, 
                                      date_pattern='yyyy-mm-dd',
                                      width=20)
                date_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
                self.form_vars[field_name] = date_var
                
            elif field_name == "category":
                categories = self.db.get_categories()
                category_var = tk.StringVar()
                category_combo = ttk.Combobox(row, textvariable=category_var, 
                                            values=[cat[1] for cat in categories],
                                            state='readonly',
                                            width=30)
                category_combo.pack(side=tk.LEFT, fill=tk.X, expand=True)
                if categories:
                    category_combo.current(0)
                self.form_vars[field_name] = category_var
                
            elif field_name == "payment_method":
                payment_var = tk.StringVar()
                payment_combo = ttk.Combobox(row, textvariable=payment_var,
                                           values=['Cash', 'Credit Card', 'Debit Card', 
                                                   'Bank Transfer', 'Digital Wallet', 'Other'],
                                           state='readonly',
                                           width=30)
                payment_combo.pack(side=tk.LEFT, fill=tk.X, expand=True)
                payment_combo.current(0)
                self.form_vars[field_name] = payment_var
                
            else:
                var = tk.StringVar()
                if field_name == "amount":
                    entry = ttk.Entry(row, textvariable=var, width=30)
                    prefix = ttk.Label(row, text=self.currency_prefix(), style='Main.TLabel')
                    prefix.pack(side=tk.LEFT)
                else:
                    entry = ttk.Entry(row, textvariable=var, width=30)
                
                entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
                self.form_vars[field_name] = var
        
        # Buttons
        buttons_frame = ttk.Frame(form_frame, style='Main.TFrame')
        buttons_frame.pack(fill=tk.X, pady=(30, 0))
        
        save_btn = ttk.Button(buttons_frame, text="💾 Save Expense", 
                            command=self.save_expense,
                            style='Accent.TButton')
        save_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        clear_btn = ttk.Button(buttons_frame, text="🗑️ Clear", 
                             command=self.clear_form)
        clear_btn.pack(side=tk.LEFT)

    def save_expense(self):
        """Save expense to database"""
        try:
            date_val = self.form_vars['date'].get()
            category_val = self.form_vars['category'].get()
            amount_val = self.form_vars['amount'].get()
            description_val = self.form_vars['description'].get()
            payment_val = self.form_vars['payment_method'].get()
            
            if not all([date_val, category_val, amount_val]):
                messagebox.showwarning("Validation Error", 
                                      "Please fill in all required fields.")
                return
            
            try:
                amount = float(amount_val)
                if amount <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Validation Error", 
                                      "Please enter a valid positive amount.")
                return
            
            category_id = self.db.get_category_id_by_name(category_val)
            if not category_id:
                messagebox.showwarning("Error", "Selected category not found.")
                return
            
            expense_id = self.db.add_expense(
                category_id=category_id,
                amount=amount,
                description=description_val,
                payment_method=payment_val,
                expense_date=date_val
            )
            
            messagebox.showinfo("Success", f"Expense saved successfully! (ID: {expense_id})")
            
            self.clear_form()
            self.show_dashboard()
            self.check_budget_alerts()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save expense: {str(e)}")

    def clear_form(self):
        """Clear the add expense form"""
        for var in self.form_vars.values():
            var.set('')
        self.form_vars['date'].set(datetime.now().strftime("%Y-%m-%d"))
        if 'payment_method' in self.form_vars:
            self.form_vars['payment_method'].set('Cash')

    def show_all_expenses(self):
        """Show all expenses in a table"""
        self.clear_content()
        self.title_label.config(text="All Expenses")
        
        # Filter frame
        filter_frame = ttk.Frame(self.content_area, style='Card.TFrame', padding=10)
        filter_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(filter_frame, text="Filter:", 
                 style='Main.TLabel').pack(side=tk.LEFT, padx=(0, 5))
        
        # Filter controls
        month_var = tk.StringVar()
        months = ['All'] + [calendar.month_name[i] for i in range(1, 13)]
        month_combo = ttk.Combobox(filter_frame, textvariable=month_var,
                                 values=months, state='readonly', width=12)
        month_combo.pack(side=tk.LEFT, padx=5)
        month_combo.set('All')
        
        current_year = datetime.now().year
        year_var = tk.StringVar()
        years = ['All'] + [str(y) for y in range(current_year - 5, current_year + 1)]
        year_combo = ttk.Combobox(filter_frame, textvariable=year_var,
                                values=years, state='readonly', width=8)
        year_combo.pack(side=tk.LEFT, padx=5)
        year_combo.set(str(current_year))
        
        category_var = tk.StringVar()
        categories = ['All'] + [cat[1] for cat in self.db.get_categories()]
        category_combo = ttk.Combobox(filter_frame, textvariable=category_var,
                                    values=categories, state='readonly', width=20)
        category_combo.pack(side=tk.LEFT, padx=5)
        category_combo.set('All')
        
        filter_btn = ttk.Button(filter_frame, text="🔍 Apply Filter",
                              command=lambda: self.filter_expenses(month_var.get(),
                                                                  year_var.get(),
                                                                  category_var.get()))
        filter_btn.pack(side=tk.LEFT, padx=(20, 0))
        
        export_btn = ttk.Button(filter_frame, text="📤 Export CSV",
                              command=self.export_expenses)
        export_btn.pack(side=tk.RIGHT)
        
        # Treeview frame
        tree_frame = ttk.Frame(self.content_area, style='Card.TFrame')
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('ID', 'Date', 'Category', 'Amount', 'Description', 'Payment Method')
        self.expenses_tree = ttk.Treeview(tree_frame, columns=columns, 
                                         show='headings', height=20)
        
        for col in columns:
            self.expenses_tree.heading(col, text=col)
            self.expenses_tree.column(col, width=100)
        
        self.expenses_tree.column('ID', width=50)
        self.expenses_tree.column('Description', width=200)
        self.expenses_tree.column('Payment Method', width=120)
        
        v_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, 
                                   command=self.expenses_tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL,
                                   command=self.expenses_tree.xview)
        self.expenses_tree.configure(yscrollcommand=v_scrollbar.set,
                                    xscrollcommand=h_scrollbar.set)
        
        self.expenses_tree.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Action buttons
        action_frame = ttk.Frame(self.content_area, style='Main.TFrame')
        action_frame.pack(fill=tk.X, pady=(10, 0))
        
        delete_btn = ttk.Button(action_frame, text="🗑️ Delete Selected",
                              command=self.delete_selected_expense,
                              style='Danger.TButton')
        delete_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        refresh_btn = ttk.Button(action_frame, text="🔄 Refresh",
                               command=lambda: self.filter_expenses('All', 
                                                                  str(current_year),
                                                                  'All'))
        refresh_btn.pack(side=tk.LEFT)
        
        self.filter_expenses('All', str(current_year), 'All')
        self.expenses_tree.bind('<Double-Button-1>', self.edit_expense)

    def filter_expenses(self, month, year, category):
        """Filter expenses based on criteria"""
        for item in self.expenses_tree.get_children():
            self.expenses_tree.delete(item)
        
        expenses = self.db.get_filtered_expenses(month, year, category)
        
        for expense in expenses:
            self.expenses_tree.insert('', tk.END, values=expense)

    def delete_selected_expense(self):
        """Delete selected expense"""
        selected = self.expenses_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select an expense to delete.")
            return
        
        item = selected[0]
        values = self.expenses_tree.item(item, 'values')
        expense_id = values[0]
        
        confirm = messagebox.askyesno("Confirm Delete",
                                     f"Are you sure you want to delete expense #{expense_id}?\n"
                                     f"Amount: {self.format_currency(values[3])}\n"
                                     f"Category: {values[2]}")
        
        if confirm:
            if self.db.delete_expense(expense_id):
                self.expenses_tree.delete(item)
                messagebox.showinfo("Success", "Expense deleted successfully.")
                self.check_budget_alerts()

    def edit_expense(self, event):
        """Edit selected expense"""
        selected = self.expenses_tree.selection()
        if not selected:
            return
        
        item = selected[0]
        values = self.expenses_tree.item(item, 'values')
        expense_id = values[0]
        self.edit_expense_dialog(expense_id, values)

    def edit_expense_dialog(self, expense_id, current_values):
        """Dialog for editing expense"""
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Edit Expense #{expense_id}")
        dialog.geometry("400x400")
        dialog.transient(self.root)
        dialog.grab_set()
        
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (400 // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (400 // 2)
        dialog.geometry(f"+{x}+{y}")
        
        form_frame = ttk.Frame(dialog, padding=20)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        expense_details = None
        if current_values and len(current_values) >= 6:
            expense_details = (
                expense_id,
                current_values[1],
                current_values[2],
                current_values[3],
                current_values[4],
                current_values[5],
            )
        else:
            expense_details = self.db.get_expense_by_id(expense_id)
        
        if not expense_details:
            messagebox.showerror("Error", "Expense not found.")
            dialog.destroy()
            return
        
        fields = [
            ("Date:", "date", expense_details[1]),
            ("Category:", "category", expense_details[2]),
            ("Amount:", "amount", expense_details[3]),
            ("Description:", "description", expense_details[4]),
            ("Payment Method:", "payment_method", expense_details[5])
        ]
        
        edit_vars = {}
        
        for i, (label_text, field_name, default_value) in enumerate(fields):
            row = ttk.Frame(form_frame)
            row.pack(fill=tk.X, pady=10)
            
            ttk.Label(row, text=label_text, width=15).pack(side=tk.LEFT)
            
            if field_name == "category":
                categories = self.db.get_categories()
                var = tk.StringVar(value=default_value)
                combo = ttk.Combobox(row, textvariable=var,
                                   values=[cat[1] for cat in categories],
                                   state='readonly')
                combo.pack(side=tk.LEFT, fill=tk.X, expand=True)
                edit_vars[field_name] = var
            elif field_name == "payment_method":
                var = tk.StringVar(value=default_value)
                combo = ttk.Combobox(row, textvariable=var,
                                   values=['Cash', 'Credit Card', 'Debit Card',
                                           'Bank Transfer', 'Digital Wallet', 'Other'],
                                   state='readonly')
                combo.pack(side=tk.LEFT, fill=tk.X, expand=True)
                edit_vars[field_name] = var
            else:
                var = tk.StringVar(value=default_value)
                entry = ttk.Entry(row, textvariable=var)
                entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
                edit_vars[field_name] = var
        
        button_frame = ttk.Frame(form_frame)
        button_frame.pack(fill=tk.X, pady=20)
        
        def save_changes():
            try:
                category_id = self.db.get_category_id_by_name(edit_vars['category'].get())
                
                self.db.update_expense(
                    expense_id=expense_id,
                    category_id=category_id,
                    amount=float(edit_vars['amount'].get()),
                    description=edit_vars['description'].get(),
                    payment_method=edit_vars['payment_method'].get(),
                    expense_date=edit_vars['date'].get()
                )
                
                messagebox.showinfo("Success", "Expense updated successfully.")
                dialog.destroy()
                self.filter_expenses('All', str(datetime.now().year), 'All')
                self.check_budget_alerts()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to update: {str(e)}")
        
        ttk.Button(button_frame, text="Save", command=save_changes,
                  style='Accent.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT)

    def export_expenses(self):
        """Export expenses to CSV"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=f"expenses_{datetime.now().strftime('%Y%m%d')}.csv"
        )
        
        if filename:
            try:
                count = self.db.export_to_csv(filename)
                messagebox.showinfo("Success", 
                                  f"Exported {count} expenses to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export: {str(e)}")

    def show_budget(self):
        """Show budget management view"""
        self.clear_content()
        self.title_label.config(text="Budget Management")
        
        main_frame = ttk.Frame(self.content_area, style='Main.TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left: Budget list
        list_frame = ttk.LabelFrame(main_frame, text=" Budgets", 
                                   style='Card.TFrame')
        list_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        columns = ('Category', 'Budget Limit', 'Spent', 'Remaining', 'Status')
        self.budget_tree = ttk.Treeview(list_frame, columns=columns, 
                                       show='headings', height=15)
        
        for col in columns:
            self.budget_tree.heading(col, text=col)
            self.budget_tree.column(col, width=100)
        
        self.budget_tree.column('Category', width=150)
        self.budget_tree.column('Status', width=100)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, 
                                 command=self.budget_tree.yview)
        self.budget_tree.configure(yscrollcommand=scrollbar.set)
        
        self.budget_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.load_budget_data()
        
        # Right: Budget controls
        control_frame = ttk.LabelFrame(main_frame, text=" Budget Controls", 
                                      style='Card.TFrame', width=300)
        control_frame.pack(side=tk.RIGHT, fill=tk.Y)
        control_frame.pack_propagate(False)
        
        form_frame = ttk.Frame(control_frame, padding=20)
        form_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(form_frame, text="Set Budget", 
                 font=('Helvetica', 12, 'bold')).pack(anchor=tk.W, pady=(0, 10))
        
        ttk.Label(form_frame, text="Category:").pack(anchor=tk.W)
        categories = self.db.get_categories()
        category_var = tk.StringVar()
        category_combo = ttk.Combobox(form_frame, textvariable=category_var,
                                     values=[cat[1] for cat in categories],
                                     state='readonly')
        category_combo.pack(fill=tk.X, pady=(0, 10))
        if categories:
            category_combo.current(0)
        
        ttk.Label(form_frame, text=f"Budget Amount ({self.preferences.get('currency','BDT')}):").pack(anchor=tk.W)
        amount_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=amount_var).pack(fill=tk.X, pady=(0, 20))
        
        def set_budget():
            category = category_var.get()
            try:
                amount = float(amount_var.get())
                if amount <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Error", "Please enter a valid positive amount.")
                return
            
            category_id = self.db.get_category_id_by_name(category)
            if category_id:
                self.db.set_budget_limit(category_id, amount)
                messagebox.showinfo("Success", f"Budget set for {category}: {self.format_currency(amount)}")
                self.load_budget_data()
                amount_var.set('')
            else:
                messagebox.showerror("Error", "Category not found.")
        
        ttk.Button(form_frame, text="💾 Set Budget", command=set_budget,
                  style='Accent.TButton').pack(fill=tk.X)
        
        ttk.Separator(control_frame, orient='horizontal').pack(fill=tk.X, pady=20, padx=20)
        
        def delete_budget():
            selected = self.budget_tree.selection()
            if not selected:
                messagebox.showwarning("No Selection", "Please select a budget to delete.")
                return
            
            item = selected[0]
            values = self.budget_tree.item(item, 'values')
            category = values[0]
            
            confirm = messagebox.askyesno("Confirm", 
                                         f"Remove budget for {category}?")
            
            if confirm:
                category_id = self.db.get_category_id_by_name(category)
                if category_id:
                    self.db.set_budget_limit(category_id, 0)
                    self.load_budget_data()
                    messagebox.showinfo("Success", "Budget removed.")
        
        ttk.Button(control_frame, text="🗑️ Delete Selected Budget",
                  command=delete_budget,
                  style='Danger.TButton').pack(padx=20, pady=10, fill=tk.X)
        
        ttk.Button(control_frame, text="📤 Export Budget Report",
                  command=self.export_budget_report).pack(padx=20, pady=10, fill=tk.X)

    def load_budget_data(self):
        """Load budget data into treeview"""
        for item in self.budget_tree.get_children():
            self.budget_tree.delete(item)
        
        budget_data = self.db.get_budget_overview()
        
        for category, budget, spent, remaining, percentage in budget_data:
            if budget > 0:
                status = "✅ Within Budget"
                if percentage >= 100:
                    status = "⚠️ Over Budget"
                elif percentage >= 90:
                    status = "⚠️ Near Limit"
                
                self.budget_tree.insert('', tk.END, values=(
                    category,
                    f"{self.format_currency(budget)}",
                    f"{self.format_currency(spent)}",
                    f"{self.format_currency(remaining)}",
                    status
                ))

    def export_budget_report(self):
        """Export budget report to CSV"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=f"budget_report_{datetime.now().strftime('%Y%m%d')}.csv"
        )
        
        if filename:
            try:
                budget_data = self.db.get_budget_overview()
                with open(filename, 'w', newline='') as file:
                    writer = csv.writer(file)
                    writer.writerow(['Category', 'Budget Limit', 'Spent', 'Remaining', 'Percentage'])
                    for category, budget, spent, remaining, percentage in budget_data:
                        if budget > 0:
                            writer.writerow([category, budget, spent, remaining, percentage])
                
                messagebox.showinfo("Success", f"Budget report exported to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export: {str(e)}")

    def show_reminders(self):
        """Separate Reminders page (not in Settings)."""
        self.clear_content()
        self.title_label.config(text="🔔 Reminders")

        frame = ttk.Frame(self.content_area, style='Card.TFrame', padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        self.load_preferences()
        prefs = self.preferences or {}
        enable_var = tk.BooleanVar(value=prefs.get('enable_reminders', False))
        sound_var = tk.BooleanVar(value=prefs.get('sound_reminders', True))
        sound_file_var = tk.StringVar(value=prefs.get('reminder_sound_file', ''))
        monthly_var = tk.StringVar(value=str(prefs.get('monthly_budget', '') or ''))
        weekly_var = tk.StringVar(value=str(prefs.get('weekly_budget', '') or ''))
        threshold_var = tk.IntVar(value=int(prefs.get('warning_threshold_pct', 100)))

        left = ttk.Frame(frame)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))

        ttk.Checkbutton(left, text="Enable Budget Reminders", variable=enable_var).pack(anchor=tk.W, pady=(0, 10))
        ttk.Checkbutton(left, text="Play sound on reminders", variable=sound_var).pack(anchor=tk.W, pady=(0, 10))
        
        ttk.Label(left, text="Sound file (WAV):").pack(anchor=tk.W)
        file_frame = ttk.Frame(left)
        file_frame.pack(fill=tk.X, pady=(0,10))
        ttk.Entry(file_frame, textvariable=sound_file_var).pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        def browse_sound():
            path = filedialog.askopenfilename(filetypes=[("WAV files","*.wav"), ("All files","*")])
            if path:
                sound_file_var.set(path)
        ttk.Button(file_frame, text="Browse", command=browse_sound).pack(side=tk.LEFT, padx=(5,0))

        ttk.Label(left, text=f"Monthly Budget ({self.preferences.get('currency','BDT')}):").pack(anchor=tk.W)
        ttk.Entry(left, textvariable=monthly_var).pack(fill=tk.X, pady=(0, 10))

        ttk.Label(left, text=f"Weekly Budget ({self.preferences.get('currency','BDT')}):").pack(anchor=tk.W)
        ttk.Entry(left, textvariable=weekly_var).pack(fill=tk.X, pady=(0, 10))

        ttk.Label(left, text="Warning Threshold (%):").pack(anchor=tk.W)
        tk.Spinbox(left, from_=50, to=200, increment=5, textvariable=threshold_var, width=8).pack(pady=(0, 10))

        btns = ttk.Frame(left)
        btns.pack(fill=tk.X, pady=(10, 0))

        def save_reminders():
            settings_path = os.path.join(os.path.dirname(__file__), 'settings.json')
            try:
                base = getattr(self, 'preferences', {}) or {}
                base.update({
                    'enable_reminders': bool(enable_var.get()),
                    'sound_reminders': bool(sound_var.get()),
                    'reminder_sound_file': sound_file_var.get() if sound_file_var.get().strip() else '',
                    'monthly_budget': float(monthly_var.get()) if monthly_var.get().strip() else 0.0,
                    'weekly_budget': float(weekly_var.get()) if weekly_var.get().strip() else 0.0,
                    'warning_threshold_pct': int(threshold_var.get())
                })
            except Exception:
                messagebox.showerror("Reminders", "Please enter valid numeric values for budgets and threshold.")
                return
            try:
                with open(settings_path, 'w', encoding='utf-8') as f:
                    json.dump(base, f, indent=2)
                self.preferences = base
                messagebox.showinfo("Reminders", "Reminders saved successfully!")
                if base.get('enable_reminders'):
                    self.check_budget_alerts()
            except Exception as e:
                messagebox.showerror("Reminders", f"Failed to save reminders: {e}")

        def test_now():
            try:
                self.check_budget_alerts()
                messagebox.showinfo("Reminders", "Reminder check executed.")
            except Exception as e:
                messagebox.showerror("Reminders", f"Check failed: {e}")

        ttk.Button(btns, text="💾 Save Reminders", command=save_reminders, style='Accent.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(btns, text="🔎 Test Now", command=test_now).pack(side=tk.LEFT)

    def show_categories(self):
        """Show category management"""
        self.clear_content()
        self.title_label.config(text="Category Management")
        
        main_frame = ttk.Frame(self.content_area, style='Main.TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left: Category list
        list_frame = ttk.LabelFrame(main_frame, text=" Categories", 
                                   style='Card.TFrame')
        list_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        columns = ('ID', 'Name', 'Description', 'Budget Limit', 'Expense Count')
        self.category_tree = ttk.Treeview(list_frame, columns=columns, 
                                         show='headings', height=15)
        
        for col in columns:
            self.category_tree.heading(col, text=col)
            self.category_tree.column(col, width=100)
        
        self.category_tree.column('ID', width=50)
        self.category_tree.column('Name', width=150)
        self.category_tree.column('Description', width=200)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, 
                                 command=self.category_tree.yview)
        self.category_tree.configure(yscrollcommand=scrollbar.set)
        
        self.category_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.load_categories()
        
        # Right: Category controls
        control_frame = ttk.LabelFrame(main_frame, text=" Category Controls", 
                                      style='Card.TFrame', width=300)
        control_frame.pack(side=tk.RIGHT, fill=tk.Y)
        control_frame.pack_propagate(False)
        
        form_frame = ttk.Frame(control_frame, padding=20)
        form_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(form_frame, text="Add New Category", 
                 font=('Helvetica', 12, 'bold')).pack(anchor=tk.W, pady=(0, 10))
        
        ttk.Label(form_frame, text="Category Name:").pack(anchor=tk.W)
        name_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=name_var).pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(form_frame, text="Description:").pack(anchor=tk.W)
        desc_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=desc_var).pack(fill=tk.X, pady=(0, 20))
        
        def add_category():
            name = name_var.get().strip()
            description = desc_var.get().strip()
            
            if not name:
                messagebox.showwarning("Error", "Category name is required.")
                return
            
            try:
                category_id = self.db.add_category(name, description)
                messagebox.showinfo("Success", f"Category '{name}' added successfully.")
                name_var.set('')
                desc_var.set('')
                self.load_categories()
            except Exception as e:
                if "UNIQUE constraint" in str(e):
                    messagebox.showerror("Error", f"Category '{name}' already exists.")
                else:
                    messagebox.showerror("Error", f"Failed to add category: {str(e)}")
        
        ttk.Button(form_frame, text="➕ Add Category", command=add_category,
                  style='Accent.TButton').pack(fill=tk.X)
        
        ttk.Separator(control_frame, orient='horizontal').pack(fill=tk.X, pady=20, padx=20)
        
        def delete_category():
            selected = self.category_tree.selection()
            if not selected:
                messagebox.showwarning("No Selection", "Please select a category to delete.")
                return
            
            item = selected[0]
            values = self.category_tree.item(item, 'values')
            category_id = values[0]
            category_name = values[1]
            
            confirm = messagebox.askyesno("Confirm Delete",
                                         f"Delete category '{category_name}'?\n"
                                         f"WARNING: This will also delete all expenses in this category!")
            
            if confirm:
                try:
                    self.db.delete_category(category_id)
                    messagebox.showinfo("Success", "Category deleted.")
                    self.load_categories()
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to delete: {str(e)}")
        
        ttk.Button(control_frame, text="🗑️ Delete Selected Category",
                  command=delete_category,
                  style='Danger.TButton').pack(padx=20, pady=10, fill=tk.X)

    def load_categories(self):
        """Load categories into treeview"""
        for item in self.category_tree.get_children():
            self.category_tree.delete(item)
        
        categories = self.db.get_categories_with_counts()
        
        for cat_id, name, description, budget_limit, expense_count in categories:
            self.category_tree.insert('', tk.END, values=(
                cat_id,
                name,
                description,
                f"{self.format_currency(budget_limit)}" if budget_limit > 0 else "No limit",
                expense_count
            ))

    def show_settings(self):
        """Show settings view"""
        self.clear_content()
        self.title_label.config(text="Settings")
        self.load_preferences()
        
        settings_frame = ttk.Frame(self.content_area, style='Card.TFrame', padding=30)
        settings_frame.pack(fill=tk.BOTH, expand=True)
        
        # Database section
        ttk.Label(settings_frame, text="Database", 
                 font=('Helvetica', 14, 'bold')).pack(anchor=tk.W, pady=(0, 10))
        
        db_frame = ttk.Frame(settings_frame)
        db_frame.pack(fill=tk.X, pady=(0, 20))
        
        ttk.Button(db_frame, text="🗄️ Backup Database",
                  command=self.backup_database).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(db_frame, text="🗑️ Clear All Data",
                  command=self.clear_all_data).pack(side=tk.LEFT)
        
        # Preferences section
        ttk.Label(settings_frame, text="Preferences", 
                 font=('Helvetica', 14, 'bold')).pack(anchor=tk.W, pady=(0, 10))
        
        pref_frame = ttk.Frame(settings_frame)
        pref_frame.pack(fill=tk.X, pady=(0, 20))
        
        ttk.Label(pref_frame, text="Currency:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        currency_var = tk.StringVar(value=self.preferences.get('currency', 'BDT'))
        ttk.Combobox(pref_frame, textvariable=currency_var,
                    values=['BDT', 'USD', 'EUR', 'GBP', 'JPY', 'CAD', 'AUD'],
                    state='readonly', width=10).grid(row=0, column=1)
        
        ttk.Label(pref_frame, text="Date Format:").grid(row=1, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        date_format_var = tk.StringVar(value=self.preferences.get('date_format', 'YYYY-MM-DD'))
        ttk.Combobox(pref_frame, textvariable=date_format_var,
                    values=['YYYY-MM-DD', 'MM/DD/YYYY', 'DD/MM/YYYY'],
                    state='readonly', width=10).grid(row=1, column=1, pady=(10, 0))

        ttk.Label(pref_frame, text="Monthly Budget:").grid(row=2, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        monthly_budget_var = tk.StringVar(value=str(self.preferences.get('monthly_budget', '') or ''))
        ttk.Entry(pref_frame, textvariable=monthly_budget_var, width=12).grid(row=2, column=1, pady=(10, 0))
        
        ttk.Label(pref_frame, text="Weekly Budget:").grid(row=3, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        weekly_budget_var = tk.StringVar(value=str(self.preferences.get('weekly_budget', '') or ''))
        ttk.Entry(pref_frame, textvariable=weekly_budget_var, width=12).grid(row=3, column=1, pady=(10, 0))
        
        def save_preferences():
            settings_path = os.path.join(os.path.dirname(__file__), 'settings.json')
            try:
                prefs = {
                    'currency': currency_var.get(),
                    'date_format': date_format_var.get(),
                    'monthly_budget': float(monthly_budget_var.get()) if monthly_budget_var.get().strip() else 0.0,
                    'weekly_budget': float(weekly_budget_var.get()) if weekly_budget_var.get().strip() else 0.0,
                }
            except Exception:
                messagebox.showerror("Preferences", "Please enter valid numeric values for budgets and threshold.")
                return
            try:
                with open(settings_path, 'w', encoding='utf-8') as f:
                    json.dump(prefs, f, indent=2)
                self.preferences = prefs
                messagebox.showinfo("Preferences", "Preferences saved successfully!")
                if prefs.get('enable_reminders'):
                    self.check_budget_alerts()
            except Exception as e:
                messagebox.showerror("Preferences", f"Failed to save preferences: {e}")
        
        ttk.Button(pref_frame, text="💾 Save Preferences",
                  command=save_preferences).grid(row=6, column=0, columnspan=2, pady=(20, 0))
        
        # About section
        ttk.Label(settings_frame, text="About", 
                 font=('Helvetica', 14, 'bold')).pack(anchor=tk.W, pady=(0, 10))
        
        about_text = """Expense Tracker Pro v2.0
        
A powerful expense tracking application with:
• SQLite database backend
• Budget management
• Advanced reporting
• Data visualization
• Export capabilities
        
Created with Python and Tkinter"""
        
        ttk.Label(settings_frame, text=about_text, 
                 justify=tk.LEFT).pack(anchor=tk.W)

    def load_preferences(self):
        """Load preferences from settings.json"""
        settings_path = os.path.join(os.path.dirname(__file__), 'settings.json')
        defaults = {
            'currency': 'BDT',
            'date_format': 'YYYY-MM-DD',
            'enable_reminders': False,
            'sound_reminders': True,
            'monthly_budget': 0.0,
            'weekly_budget': 0.0,
            'warning_threshold_pct': 100
        }
        prefs = defaults.copy()
        try:
            if os.path.exists(settings_path):
                with open(settings_path, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    if isinstance(loaded, dict):
                        prefs.update(loaded)
            else:
                with open(settings_path, 'w', encoding='utf-8') as f:
                    json.dump(prefs, f, indent=2)
        except Exception:
            pass
        self.preferences = prefs

    def play_alert_sound(self):
        """Play the configured alert sound or a default beep."""
        prefs = getattr(self, 'preferences', None) or {}
        if not prefs.get('sound_reminders', True):
            return

        try:
            import winsound
            sound_file = prefs.get('reminder_sound_file')
            if sound_file and os.path.isfile(sound_file):
                winsound.PlaySound(sound_file, winsound.SND_FILENAME | winsound.SND_ASYNC)
            else:
                winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
        except Exception:
            try:
                self.root.bell()
            except Exception:
                pass

    def check_budget_alerts(self):
        """Compute projected weekly/monthly spend based on current average and warn if threshold crossed."""
        prefs = getattr(self, 'preferences', None) or {}
        if not prefs.get('enable_reminders', False):
            try:
                if getattr(self, 'root', None):
                    self.root.after(15 * 60 * 1000, self.check_budget_alerts)
            except Exception:
                pass
            return

        try:
            from datetime import datetime, date, timedelta
            
            now = datetime.now().date()

            # Monthly projection
            month_start = date(now.year, now.month, 1)
            days_in_month = calendar.monthrange(now.year, now.month)[1]
            days_elapsed = now.day
            month_spent = self.db.get_total_between_dates(month_start.isoformat(), now.isoformat())
            daily_avg_month = (month_spent / days_elapsed) if days_elapsed else 0.0
            projected_month = daily_avg_month * days_in_month

            # Weekly projection
            start_of_week = now - timedelta(days=now.weekday())
            days_elapsed_week = (now - start_of_week).days + 1
            week_spent = self.db.get_total_between_dates(start_of_week.isoformat(), now.isoformat())
            daily_avg_week = (week_spent / days_elapsed_week) if days_elapsed_week else 0.0
            projected_week = daily_avg_week * 7

            threshold = prefs.get('warning_threshold_pct', 100) / 100.0

            now_ts = datetime.now()
            last_month_alert = getattr(self, '_last_budget_alert_month', None)
            last_week_alert = getattr(self, '_last_budget_alert_week', None)

            if prefs.get('monthly_budget', 0) > 0 and projected_month >= prefs.get('monthly_budget') * threshold:
                if not last_month_alert or (now_ts - last_month_alert).total_seconds() > 3600:
                    self.play_alert_sound()
                    self._last_budget_alert_month = now_ts

            if prefs.get('weekly_budget', 0) > 0 and projected_week >= prefs.get('weekly_budget') * threshold:
                if not last_week_alert or (now_ts - last_week_alert).total_seconds() > 3600:
                    self.play_alert_sound()
                    self._last_budget_alert_week = now_ts

            # Update header alert
            alerts = []
            if prefs.get('monthly_budget', 0) > 0 and projected_month >= prefs.get('monthly_budget') * threshold:
                alerts.append(f"Monthly: {self.format_currency(projected_month)} / {self.format_currency(prefs.get('monthly_budget',0))}")
            if prefs.get('weekly_budget', 0) > 0 and projected_week >= prefs.get('weekly_budget') * threshold:
                alerts.append(f"Weekly: {self.format_currency(projected_week)} / {self.format_currency(prefs.get('weekly_budget',0))}")

            if alerts and getattr(self, 'alert_var', None) is not None:
                try:
                    self.alert_var.set("⚠️ " + "  •  ".join(alerts))
                    self.alert_label.pack(side=tk.RIGHT, padx=(0, 20), pady=15)
                except Exception:
                    pass
            else:
                if getattr(self, 'alert_var', None) is not None:
                    try:
                        self.alert_var.set('')
                        self.alert_label.pack_forget()
                    except Exception:
                        pass

        except Exception as e:
            pass
        finally:
            try:
                if getattr(self, 'root', None):
                    self.root.after(15 * 60 * 1000, self.check_budget_alerts)
            except Exception:
                pass

    # Utility methods
    def backup_database(self):
        """Backup the database"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".db",
            filetypes=[("Database files", "*.db"), ("All files", "*.*")],
            initialfile=f"expense_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        )
        
        if filename:
            try:
                shutil.copy2('expenses.db', filename)
                messagebox.showinfo("Success", f"Database backed up to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to backup: {str(e)}")

    def clear_all_data(self):
        """Clear all data from database"""
        confirm = messagebox.askyesno("Confirm Clear",
                                     "WARNING: This will delete ALL expenses and categories!\n"
                                     "This action cannot be undone!\n\n"
                                     "Are you absolutely sure?")
        
        if confirm:
            try:
                self.db.clear_all_data()
                messagebox.showinfo("Success", "All data has been cleared.")
                self.show_dashboard()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to clear data: {str(e)}")


def main():
    """Main function"""
    root = tk.Tk()
    app = ExpenseTrackerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()