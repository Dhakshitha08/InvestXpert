import tkinter as tk
from tkinter import messagebox
import pandas as pd
import random
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pygame
import threading
import os
import sys
from tabulate import tabulate  # For tabular output in terminal

# Read CSV file
file_path="technology_stocks.csv"
df = pd.read_csv(file_path)

all_stocks = df["Stock Symbol"].tolist()
invested_stocks = []
available_stocks = all_stocks.copy()

# Initialize Pygame
pygame.init()

# Tkinter Setup
root = tk.Tk()
root.title("InvestXpert - Stock Investment Analysis")
root.geometry("600x500")

# Create a frame for Pygame
embed_frame = tk.Frame(root, width=500, height=100)
embed_frame.pack(pady=10)

# Link Pygame window to Tkinter
os.environ["SDL_WINDOWID"] = str(embed_frame.winfo_id())
os.environ["SDL_VIDEODRIVER"] = "windib"

# Pygame screen setup
screen = pygame.display.set_mode((500, 100))
pygame.display.set_caption("InvestXpert Animated Title")

# Pygame animation variables
font = pygame.font.Font(None, 50)
text = "InvestXpert"
white = (255, 255, 255)
blue = (0, 0, 255)
x_pos = 10  # Initial position
direction = 2  # Moving right initially
running = True

# Pygame Animation Thread
def animate_title():
    global x_pos, direction, running
    while running:
        screen.fill(white)
        rendered_text = font.render(text, True, blue)
        screen.blit(rendered_text, (x_pos, 30))  # Position text
        
        # Move the text back and forth
        x_pos += direction
        if x_pos > 350 or x_pos < 10:
            direction *= -1  # Reverse direction
        
        pygame.display.update()
        pygame.time.delay(30)  # Smooth animation delay

threading.Thread(target=animate_title, daemon=True).start()

# Investment Functions
def calculate_investment_return():
    stock_symbol = stock_entry.get().upper()
    if stock_symbol not in available_stocks:
        messagebox.showerror("Stock Error", "Stock already invested or not available.")
        return
    try:
        investment_amount = float(amount_entry.get())
        investment_period = int(period_entry.get())
    except ValueError:
        messagebox.showerror("Input Error", "Enter valid numeric values.")
        return
    
    avg_monthly_return = round(random.uniform(-0.05, 0.05), 4)
    future_value = investment_amount * ((1 + avg_monthly_return) ** investment_period)
    profit_loss = future_value - investment_amount
    
    show_graphs(investment_amount, investment_period, avg_monthly_return, stock_symbol, future_value, profit_loss)

def show_graphs(investment_amount, investment_period, monthly_return_rate, stock_symbol, final_value, profit_loss):
    summary_window = tk.Toplevel(root)
    summary_window.title("Investment Summary")
    summary_window.geometry("700x600")

    tk.Label(summary_window, text=f"Investment Summary for {stock_symbol}", font=("Arial", 12, "bold")).pack()

    months = list(range(investment_period + 1))
    values = [investment_amount * ((1 + monthly_return_rate) ** t) for t in months]

    fig, axs = plt.subplots(1, 3, figsize=(12, 4))

    # Growth Chart
    axs[0].plot(months, values, marker='o', linestyle='-', color='green' if values[-1] > investment_amount else 'red')
    axs[0].set_xlabel("Months")
    axs[0].set_ylabel("Investment Value ($)")
    axs[0].set_title(f"Growth for {stock_symbol}")
    axs[0].grid()

    # Bar Chart
    axs[1].bar(["Initial", "Final"], [investment_amount, values[-1]], color=['blue', 'green'])
    axs[1].set_title("Initial vs Final Investment")
    axs[1].set_ylabel("Value ($)")

    # Profit/Loss Pie Chart
    profit = max(0, profit_loss)
    loss = abs(min(0, profit_loss))
    labels, sizes, colors = (["Profit", "Loss"], [profit, loss], ["green", "red"]) if profit or loss else (["No Change"], [1], ["gray"])
    axs[2].pie(sizes, labels=labels, autopct='%1.1f%%', colors=colors, startangle=140)
    axs[2].set_title("Profit vs Loss")

    plt.tight_layout()
    canvas = FigureCanvasTkAgg(fig, master=summary_window)
    canvas.draw()
    canvas.get_tk_widget().pack()

    def investment_decision():
        if messagebox.askyesno("Investment Decision", f"Would you like to invest in {stock_symbol}?"):
            invested_stocks.append((stock_symbol, investment_amount, investment_period, final_value, profit_loss))
            available_stocks.remove(stock_symbol)
            summary_window.destroy()
            start_investment()
        else:
            summary_window.destroy()

    tk.Button(summary_window, text="Proceed", command=investment_decision).pack()

def start_investment():
    global stock_entry, amount_entry, period_entry, investment_window
    
    if 'investment_window' in globals():
        investment_window.destroy()
    
    investment_window = tk.Toplevel(root)
    investment_window.title("Stock Investment")
    investment_window.geometry("500x400")
    
    tk.Label(investment_window, text="Available Stocks: " + ", ".join(available_stocks), wraplength=450).pack()
    
    tk.Label(investment_window, text="Stock Symbol:").pack()
    stock_entry = tk.Entry(investment_window)
    stock_entry.pack()
    
    tk.Label(investment_window, text="Investment Amount ($):").pack()
    amount_entry = tk.Entry(investment_window)
    amount_entry.pack()
    
    tk.Label(investment_window, text="Investment Period (Months):").pack()
    period_entry = tk.Entry(investment_window)
    period_entry.pack()
    
    tk.Button(investment_window, text="Calculate Investment", command=calculate_investment_return).pack()

def show_summary():
    if invested_stocks:
        headers = ["Stock Symbol", "Investment Amount ($)", "Investment Period (Months)", "Final Value ($)", "Profit/Loss ($)"]
        print("\nFinal Investment Summary:")
        print(tabulate(invested_stocks, headers=headers, tablefmt="grid"))  # Print table in terminal
        messagebox.showinfo("Investment Summary", "Final investment summary printed in terminal.")
def show_rating_window():
    rating_win = tk.Toplevel(root)
    rating_win.title("Rate InvestXpert")
    rating_win.geometry("400x200")

    tk.Label(rating_win, text="Rate this Application", font=("Arial", 14, "bold")).pack(pady=10)

    stars_frame = tk.Frame(rating_win)
    stars_frame.pack()

    stars = []
    selected_rating = tk.IntVar(value=0)

    def update_stars(rating):
        selected_rating.set(rating)
        for i in range(5):
            if i < rating:
                stars[i].config(fg="gold")  
            else:
                stars[i].config(fg="gray")   

    def submit_rating():
        if selected_rating.get() == 0:
            messagebox.showwarning("Rating", "Please select a rating")
            return

        messagebox.showinfo("Thank You", f"Thanks for rating {selected_rating.get()} stars ⭐")

        global running
        running = False

        pygame.quit()

        root.after(100, lambda: os._exit(0))   # clean + force exit  # CLOSE EVERYTHING

    # Create 5 stars horizontally
    for i in range(5):
        lbl = tk.Label(stars_frame, text="★", font=("Arial", 30), fg="gray", cursor="hand2")
        lbl.pack(side="left", padx=5)

        # Click event
        lbl.bind("<Button-1>", lambda e, rating=i+1: update_stars(rating))

        stars.append(lbl)

    tk.Button(rating_win, text="Submit", command=submit_rating).pack(pady=15)
def stop_investment():
    global running
    running = False  # Stop Pygame animation
    show_summary()  # Show final investment summary
    show_rating_window()
   

# Tkinter Buttons
tk.Button(root, text="Start Investing", command=start_investment).pack(pady=10)
tk.Button(root, text="Stop Investing", command=stop_investment).pack(pady=5)
# Run Tkinter Main Loop
root.mainloop()
pygame.quit()  # Stop Pygame when closing Tkinter window
