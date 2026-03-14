import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib
matplotlib.use('TkAgg')
import math

class AnimatedMenuButton(tk.Canvas):
    def __init__(self, master, text, command, **kwargs):
        parts = text.split(" ", 1)
        self.icon = parts[0] if len(parts) > 1 else ""
        self.label_text = parts[1] if len(parts) > 1 else text
        
        self.normal_bg = "#137382"
        self.hover_bg = "#090909"
        self.fg_color = "white"
        self.font = ('Helvetica', 14)
        
        width_pixels = 300
        height_pixels = 45
        
        super().__init__(master, width=width_pixels, height=height_pixels, 
                         bg=self.normal_bg, highlightthickness=0, cursor="hand2", **kwargs)
        
        self.command = command
        self.animation_id = None
        self.hovering = False
        self.time_step = 0.0
        
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<Button-1>", self.on_click)
        
        self.draw_content()
        
    def draw_content(self, offset_y=0):
        self.delete("all")
        width = int(self['width'])
        height = int(self['height'])
        
        self.create_text(width/2 - 50, height/2 + offset_y, text=self.icon, 
                         font=('Helvetica', 16), fill=self.fg_color, anchor="center")
        self.create_text(width/2 - 20, height/2, text=self.label_text, 
                         font=self.font, fill=self.fg_color, anchor="w")
        
    def on_enter(self, event=None):
        self.hovering = True
        self.config(bg=self.hover_bg)
        self.time_step = 0.0
        if self.animation_id is None:
            self.animate()
            
    def on_leave(self, event=None):
        self.hovering = False
        self.config(bg=self.normal_bg)
        
    def animate(self):
        if self.hovering:
            offset_y = math.sin(self.time_step) * -4 
            self.time_step += 0.4
            self.draw_content(offset_y)
            self.animation_id = self.after(30, self.animate)
        else:
            self.draw_content(0)
            self.animation_id = None
            
    def on_click(self, event=None):
        if self.command:
            self.config(bg="#050505")
            self.after(100, lambda: self.config(bg=self.hover_bg if self.hovering else self.normal_bg))
            self.command()

class ToolTip:
    """A simple tooltip for Tkinter widgets."""

    def __init__(self, widget, text, delay=500):
        self.widget = widget
        self.text = text
        self.delay = delay
        self.tipwindow = None
        self.id = None

        self.widget.bind("<Enter>", self.enter)
        self.widget.bind("<Leave>", self.leave)
        self.widget.bind("<ButtonPress>", self.leave)

    def enter(self, event=None):
        self.schedule()

    def leave(self, event=None):
        self.unschedule()
        self.hidetip()

    def schedule(self):
        self.unschedule()
        self.id = self.widget.after(self.delay, self.showtip)

    def unschedule(self):
        if self.id:
            self.widget.after_cancel(self.id)
            self.id = None

    def showtip(self):
        if self.tipwindow or not self.text:
            return
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 10
        self.tipwindow = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        label = tk.Label(tw, text=self.text, justify=tk.LEFT,
                         background="#ffffe0", relief=tk.SOLID, borderwidth=1,
                         font=("tahoma", "8", "normal"))
        label.pack(ipadx=4)

    def hidetip(self):
        if self.tipwindow:
            self.tipwindow.destroy()
            self.tipwindow = None


class UIComponents:
    """Helper class for reusable UI components"""
    
    @staticmethod
    def setup_styles():
        """Configure ttk styles"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        colors = {
            'bg': "#0c0c0c",
            'sidebar': "#0F5A6D",
            'accent': "#090909",
            'success': "#137382",
            'danger': "#8F1E11"
        }
        
        # Configure styles
        style.configure('Sidebar.TFrame', background=colors['sidebar'])
        style.configure('Sidebar.TLabel', background=colors['sidebar'], foreground='white')
        style.configure('Sidebar.TButton', background=colors['sidebar'], foreground='white')
        style.configure('Main.TFrame', background=colors['bg'])
        style.configure('Header.TLabel', font=('Helvetica', 16, 'bold'))
        style.configure('Card.TFrame', background='white', relief='solid', borderwidth=1)
        style.configure('Menu.TFrame', background=colors['accent'])
        style.configure('Menu.TLabel', background=colors['accent'], foreground='white', 
                       font=('Helvetica', 24, 'bold'))
        style.configure('Menu.TButton', background=colors['success'], foreground='white', 
                       font=('Helvetica', 14), padding=10)
        style.map('Menu.TButton', background=[('active', '!disabled', colors['accent'])])
        style.configure('Accent.TButton', background='#3498db', foreground='white')
        style.map('Accent.TButton', background=[('active', '#2980b9')])
        style.configure('Danger.TButton', background='#e74c3c', foreground='white')
        style.map('Danger.TButton', background=[('active', '#c0392b')])
        
        return colors

    @staticmethod
    def add_tooltip(widget, text):
        """Attach a tooltip to a widget."""
        ToolTip(widget, text)

    @staticmethod
    def create_stat_card(parent, title, value, color):
        """Create a statistic card"""
        card = ttk.Frame(parent, style='Card.TFrame', padding=15)
        
        # Title
        title_label = ttk.Label(card, text=title, 
                               font=('Helvetica', 10),
                               background='white',
                               foreground='#666')
        title_label.pack(anchor=tk.W)
        
        # Value
        value_label = ttk.Label(card, text=value,
                               font=('Helvetica', 24, 'bold'),
                               background='white',
                               foreground=color)
        value_label.pack(anchor=tk.W, pady=(5, 0))
        
        return card

    @staticmethod
    def create_budget_bar(parent, category, budget, spent, remaining, percentage, colors):
        """Create a budget progress bar"""
        frame = ttk.Frame(parent, style='Card.TFrame', padding=10)
        frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Category name and amounts
        top_frame = ttk.Frame(frame, style='Main.TFrame')
        top_frame.pack(fill=tk.X)
        
        ttk.Label(top_frame, text=category, font=('Helvetica', 10),
                 style='Main.TLabel').pack(side=tk.LEFT)
        
        amount_text = f"${spent:.2f} / ${budget:.2f} (${remaining:.2f} remaining)"
        ttk.Label(top_frame, text=amount_text, font=('Helvetica', 9),
                 style='Main.TLabel').pack(side=tk.RIGHT)
        
        # Progress bar
        progress_frame = ttk.Frame(frame, style='Main.TFrame')
        progress_frame.pack(fill=tk.X, pady=(5, 0))
        
        # Custom progress bar using canvas
        canvas = tk.Canvas(progress_frame, height=20, bg="#87cfe1", highlightthickness=0)
        canvas.pack(fill=tk.X)
        
        # Calculate width
        bar_width = min(percentage, 100) / 100 * 400
        
        # Choose color based on percentage
        if percentage >= 100:
            color = colors['danger']
        elif percentage >= 90:
            color = '#f39c12'  # Orange
        else:
            color = colors['success']
        
        # Draw progress bar
        canvas.create_rectangle(0, 0, bar_width, 20, fill=color, outline='')
        
        # Add percentage text
        canvas.create_text(bar_width + 30, 10, 
                          text=f"{percentage:.1f}%", 
                          font=('Helvetica', 9),
                          fill="#bfd2e5")

    @staticmethod
    def create_expense_chart(parent, months_data, currency):
        """Create expense chart"""
        try:
            if not months_data:
                label = ttk.Label(parent, text="No data available for chart",
                                 style='Main.TLabel')
                label.pack(pady=50)
                return
            
            months = []
            amounts = []
            
            for month_year, amount in months_data:
                month, year = month_year.split('-')
                month_name = datetime(int(year), int(month), 1).strftime('%b %Y')
                months.append(month_name)
                amounts.append(amount or 0)
            
            # Create figure
            fig, ax = plt.subplots(figsize=(6, 4))
            bars = ax.bar(months, amounts, color='#137382')
            ax.set_ylabel(f"Amount ({currency})")
            ax.set_title('Expenses - Last 6 Months')
            ax.tick_params(axis='x', rotation=45)
            
            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'${height:.0f}',
                       ha='center', va='bottom')
            
            plt.tight_layout()
            
            # Embed in Tkinter
            canvas = FigureCanvasTkAgg(fig, parent)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
            
        except Exception as e:
            label = ttk.Label(parent, text=f"Chart error: {str(e)}",
                             style='Main.TLabel')
            label.pack(pady=50)   