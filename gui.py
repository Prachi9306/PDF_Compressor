import tkinter as tk
from tkinter import filedialog, messagebox
from compressor import compress_pdf  # Using PyMuPDF method for GUI simplicity

def browse_input():
    input_path.set(filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")]))

def browse_output():
    output_path.set(filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")]))

def compress():
    try:
        quality_val = int(quality.get())
        if not 1 <= quality_val <= 100:
            raise ValueError("Quality must be between 1 and 100.")
        compress_pdf(input_path.get(), output_path.get(), quality_val)
        status.set("Compression complete!")
        messagebox.showinfo("Success", "PDF compressed successfully!")
    except ValueError as ve:
        messagebox.showerror("Error", str(ve))
    except Exception as e:
        messagebox.showerror("Error", f"Failed to compress: {e}")

root = tk.Tk()
root.title("PDF Compressor GUI")

input_path = tk.StringVar()
output_path = tk.StringVar()
quality = tk.StringVar(value="75")
status = tk.StringVar()

tk.Label(root, text="Input PDF:").grid(row=0, column=0, padx=10, pady=5)
tk.Entry(root, textvariable=input_path, width=50).grid(row=0, column=1, padx=10, pady=5)
tk.Button(root, text="Browse", command=browse_input).grid(row=0, column=2, padx=10, pady=5)

tk.Label(root, text="Output PDF:").grid(row=1, column=0, padx=10, pady=5)
tk.Entry(root, textvariable=output_path, width=50).grid(row=1, column=1, padx=10, pady=5)
tk.Button(root, text="Browse", command=browse_output).grid(row=1, column=2, padx=10, pady=5)

tk.Label(root, text="Quality (1-100):").grid(row=2, column=0, padx=10, pady=5)
tk.Entry(root, textvariable=quality, width=10).grid(row=2, column=1, padx=10, pady=5, sticky="w")

tk.Button(root, text="Compress", command=compress).grid(row=3, column=1, pady=10)

tk.Label(root, textvariable=status).grid(row=4, column=1, pady=5)

root.mainloop()