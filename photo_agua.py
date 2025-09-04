import tkinter as tk
from tkinter import filedialog, messagebox, ttk, colorchooser
from PIL import Image, ImageDraw, ImageFont, ImageTk
import os

class WatermarkApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Watermarking Tool")
        self.root.geometry("1000x600")
        self.root.configure(bg="#f4f4f4")

        self.image = None
        self.output_image = None
        self.tk_image = None
        self.text_color = (255, 255, 255)  # Default white

        # Main Layout (use grid for better resizing)
        self.main_frame = tk.Frame(root, bg="#f4f4f4")
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.main_frame.grid_rowconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=0)   # Left controls
        self.main_frame.grid_columnconfigure(1, weight=1)   # Right canvas

        self.left_frame = tk.Frame(self.main_frame, bg="#f4f4f4", width=300)
        self.left_frame.grid(row=0, column=0, sticky="ns")
        self.left_frame.grid_propagate(False)  # keep fixed width

        self.right_frame = tk.Frame(self.main_frame, bg="gray", relief="sunken", bd=2)
        self.right_frame.grid(row=0, column=1, sticky="nsew")

        # Canvas (resizes correctly)
        self.canvas = tk.Canvas(self.right_frame, bg="black")
        self.canvas.pack(fill="both", expand=True)

        # --- Controls ---
        tk.Label(self.left_frame, text="Controls", bg="#f4f4f4", font=("Arial", 14, "bold")).pack(pady=10)

        self.select_btn = tk.Button(self.left_frame, text="📂 Select Image", command=self.load_image,
                                    bg="#4CAF50", fg="white", font=("Arial", 12, "bold"), width=20)
        self.select_btn.pack(pady=5)

        tk.Label(self.left_frame, text="Watermark Text:", bg="#f4f4f4", font=("Arial", 12)).pack(pady=(10, 2))
        self.text_entry = tk.Entry(self.left_frame, font=("Arial", 12), width=25)
        self.text_entry.pack(pady=5)
        self.text_entry.bind("<KeyRelease>", lambda e: self.apply_watermark())

        tk.Label(self.left_frame, text="Position:", bg="#f4f4f4", font=("Arial", 12)).pack(pady=(10, 2))
        self.position_var = tk.StringVar(value="bottom-right")
        self.position_menu = ttk.Combobox(self.left_frame, textvariable=self.position_var,
                                          values=["bottom-right", "bottom-left", "top-right", "top-left", "center"],
                                          state="readonly")
        self.position_menu.pack(pady=5)
        self.position_menu.bind("<<ComboboxSelected>>", lambda e: self.apply_watermark())

        # Font Size
        tk.Label(self.left_frame, text="Font Size:", bg="#f4f4f4", font=("Arial", 12)).pack(pady=(10, 2))
        self.font_size_var = tk.IntVar(value=20)
        self.font_slider = tk.Scale(self.left_frame, from_=10, to=100, orient="horizontal",
                                    variable=self.font_size_var, command=lambda e: self.apply_watermark())
        self.font_slider.pack(pady=5, fill="x")

        # Opacity
        tk.Label(self.left_frame, text="Opacity:", bg="#f4f4f4", font=("Arial", 12)).pack(pady=(10, 2))
        self.opacity_var = tk.IntVar(value=180)
        self.opacity_slider = tk.Scale(self.left_frame, from_=50, to=255, orient="horizontal",
                                       variable=self.opacity_var, command=lambda e: self.apply_watermark())
        self.opacity_slider.pack(pady=5, fill="x")

        # Font Style
        tk.Label(self.left_frame, text="Font Style:", bg="#f4f4f4", font=("Arial", 12)).pack(pady=(10, 2))
        self.style_var = tk.StringVar(value="Normal")
        self.style_menu = ttk.Combobox(self.left_frame, textvariable=self.style_var,
                                       values=["Normal", "Bold", "Super Bold"], state="readonly")
        self.style_menu.pack(pady=5)
        self.style_menu.bind("<<ComboboxSelected>>", lambda e: self.apply_watermark())

        # Color Picker
        tk.Label(self.left_frame, text="Text Color:", bg="#f4f4f4", font=("Arial", 12)).pack(pady=(10, 2))
        self.color_btn = tk.Button(self.left_frame, text="🎨 Pick Color", command=self.pick_color,
                                   bg="#9C27B0", fg="white", font=("Arial", 12, "bold"), width=20)
        self.color_btn.pack(pady=5)

        # Buttons
        self.apply_btn = tk.Button(self.left_frame, text="✅ Apply Watermark", command=self.apply_watermark,
                                   bg="#2196F3", fg="white", font=("Arial", 12, "bold"), width=20)
        self.apply_btn.pack(pady=10)

        self.save_btn = tk.Button(self.left_frame, text="💾 Save Image", command=self.save_image,
                                  bg="#FF5722", fg="white", font=("Arial", 12, "bold"), width=20)
        self.save_btn.pack(pady=10)

    def pick_color(self):
        color_code = colorchooser.askcolor(title="Choose text color")
        if color_code[0]:  # (R, G, B)
            self.text_color = tuple(map(int, color_code[0]))
            self.apply_watermark()

    def load_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.jpg;*.jpeg;*.png")])
        if not file_path:
            return
        self.image = Image.open(file_path).convert("RGBA")
        self.output_image = self.image.copy()
        self.display_image(self.image)

    def display_image(self, image):
        self.canvas.update_idletasks()  # ensure correct size after resize
        canvas_w = self.canvas.winfo_width() or 800
        canvas_h = self.canvas.winfo_height() or 500
        img_copy = image.copy()
        img_copy.thumbnail((canvas_w, canvas_h))
        self.tk_image = ImageTk.PhotoImage(img_copy)
        self.canvas.delete("all")
        self.canvas.create_image(canvas_w // 2, canvas_h // 2, image=self.tk_image)

    def apply_watermark(self):
        if not self.image:
            return

        text = self.text_entry.get().strip()
        if not text:
            self.output_image = self.image.copy()
            self.display_image(self.output_image)
            return

        watermarked = self.image.copy()
        watermark_layer = Image.new("RGBA", watermarked.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(watermark_layer)

        font_size = self.font_size_var.get()
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except:
            font = ImageFont.load_default()

        text_bbox = font.getbbox(text)
        text_width, text_height = text_bbox[2] - text_bbox[0], text_bbox[3] - text_bbox[1]

        positions = {
            "bottom-right": (watermarked.size[0] - text_width - 20, watermarked.size[1] - text_height - 20),
            "bottom-left": (20, watermarked.size[1] - text_height - 20),
            "top-left": (20, 20),
            "top-right": (watermarked.size[0] - text_width - 20, 20),
            "center": ((watermarked.size[0] - text_width) // 2, (watermarked.size[1] - text_height) // 2),
        }
        pos = positions.get(self.position_var.get(), (20, 20))

        opacity = self.opacity_var.get()
        style = self.style_var.get()
        fill_color = (*self.text_color, opacity)

        if style == "Normal":
            draw.text(pos, text, font=font, fill=fill_color)
        elif style == "Bold":
            for dx, dy in [(0, 0), (1, 0), (0, 1)]:
                draw.text((pos[0] + dx, pos[1] + dy), text, font=font, fill=fill_color)
        elif style == "Super Bold":
            for dx in range(-1, 2):
                for dy in range(-1, 2):
                    draw.text((pos[0] + dx, pos[1] + dy), text, font=font, fill=fill_color)

        self.output_image = Image.alpha_composite(watermarked, watermark_layer)
        self.display_image(self.output_image)

    def save_image(self):
        if not self.output_image:
            messagebox.showwarning("Warning", "Please apply watermark first!")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg")],
            initialfile="watermarked.png"
        )
        if file_path:
            ext = os.path.splitext(file_path)[1].lower()
            if ext == ".jpg":
                self.output_image.convert("RGB").save(file_path, "JPEG")
            else:
                self.output_image.save(file_path, "PNG")
            messagebox.showinfo("Success", f"Image saved as {file_path}")


if __name__ == "__main__":
    root = tk.Tk()
    app = WatermarkApp(root)
    root.mainloop()
