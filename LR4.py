import tkinter as tk
from tkinter import filedialog, messagebox
import math
import os
from PIL import Image, ImageDraw, ImageTk
import re


class CircleRasterizationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Инструмент растрирования окружности")
        self.root.geometry("1300x700")

        self.svg_content = ""
        self.segments = []
        self.images = {}
        self.circle_points = []
        self.svg_width = 0
        self.svg_height = 0
        self.stadium_center = (0, 0)
        self.stadium_radius = 0
        self.axis_points = []

        self.create_widgets()

    def create_widgets(self):
        left_frame = tk.Frame(self.root, width=400)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        right_frame = tk.Frame(self.root)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        circle_frame = tk.LabelFrame(left_frame, text="Параметры окружности")
        circle_frame.pack(fill=tk.X, pady=10)

        tk.Label(circle_frame, text="Центр X:").grid(row=0, column=0, sticky=tk.W)
        self.center_x_var = tk.StringVar(value="")
        tk.Entry(circle_frame, textvariable=self.center_x_var).grid(row=0, column=1, sticky=tk.W)

        tk.Label(circle_frame, text="Центр Y:").grid(row=1, column=0, sticky=tk.W)
        self.center_y_var = tk.StringVar(value="")
        tk.Entry(circle_frame, textvariable=self.center_y_var).grid(row=1, column=1, sticky=tk.W)

        tk.Label(circle_frame, text="Радиус R:").grid(row=2, column=0, sticky=tk.W)
        self.radius_var = tk.StringVar(value="")
        tk.Entry(circle_frame, textvariable=self.radius_var).grid(row=2, column=1, sticky=tk.W)

        button_frame = tk.Frame(left_frame)
        button_frame.pack(fill=tk.X, pady=5)

        open_btn = tk.Button(button_frame, text="Открыть SVG файл с осями", command=self.open_svg)
        open_btn.pack(side=tk.LEFT, padx=(0, 5))

        build_btn = tk.Button(button_frame, text="Построить стадиум", command=self.build_stadium_images)
        build_btn.pack(side=tk.LEFT, padx=5)

        save_btn = tk.Button(button_frame, text="Сохранить все в png и ppm", command=self.save_all_images)
        save_btn.pack(side=tk.LEFT, padx=5)

        svg_canvas_frame = tk.LabelFrame(left_frame, text="Исходный SVG файл с осями")
        svg_canvas_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        self.svg_canvas = tk.Canvas(svg_canvas_frame, bg='white', height=200)
        self.svg_canvas.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.canvas_frame = tk.Frame(right_frame)
        self.canvas_frame.pack(fill=tk.BOTH, expand=True)

        self.canvases = {}
        self.labels = {}
        self.scrollbars = {}

        algorithms = ["equation", "parametric", "bresenham", "builtin"]
        algorithm_names = {
            "equation": "По уравнению окружности",
            "parametric": "По параметрическому уравнению",
            "bresenham": "Алгоритм Брезенхема",
            "builtin": "Встроенные средства языка программирования"
        }

        for i, algo in enumerate(algorithms):
            frame = tk.Frame(self.canvas_frame)
            frame.grid(row=i // 2, column=i % 2, padx=5, pady=5, sticky="nsew")

            self.canvas_frame.grid_rowconfigure(i // 2, weight=1)
            self.canvas_frame.grid_columnconfigure(i % 2, weight=1)

            label = tk.Label(frame, text=algorithm_names[algo], font=("Arial", 10, "bold"))
            label.pack()
            self.labels[algo] = label

            canvas_container = tk.Frame(frame)
            canvas_container.pack(fill=tk.BOTH, expand=True)

            canvas = tk.Canvas(canvas_container, bg='white')
            canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

            v_scrollbar = tk.Scrollbar(canvas_container, orient=tk.VERTICAL, command=canvas.yview)
            v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            h_scrollbar = tk.Scrollbar(frame, orient=tk.HORIZONTAL, command=canvas.xview)
            h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)

            canvas.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

            self.canvases[algo] = canvas
            self.scrollbars[algo] = (v_scrollbar, h_scrollbar)

    def open_svg(self):
        file_path = filedialog.askopenfilename(filetypes=[("SVG files", "*.svg"), ("Все файлы", "*.*")])
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    self.svg_content = file.read()
                    self.parse_svg()
                    self.display_svg_preview()
                    messagebox.showinfo("Успех", "SVG файл успешно загружен!")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось открыть файл: {str(e)}")

    def parse_svg(self):
        self.segments = []
        self.axis_points = []

        width_match = re.search(r'width="([\d.]+)"', self.svg_content)
        height_match = re.search(r'height="([\d.]+)"', self.svg_content)

        if width_match and height_match:
            self.svg_width = float(width_match.group(1))
            self.svg_height = float(height_match.group(1))
        else:
            self.svg_width = 400
            self.svg_height = 300

        lines = self.svg_content.split('\n')
        for line in lines:
            if 'line' in line and 'x1=' in line:
                try:
                    x1 = float(re.search(r'x1="([\d.]+)"', line).group(1))
                    y1 = float(re.search(r'y1="([\d.]+)"', line).group(1))
                    x2 = float(re.search(r'x2="([\d.]+)"', line).group(1))
                    y2 = float(re.search(r'y2="([\d.]+)"', line).group(1))
                    self.segments.append(((x1, y1), (x2, y2)))

                    self.axis_points.append((x1, y1))
                    self.axis_points.append((x2, y2))
                except:
                    continue

    def display_svg_preview(self):
        self.svg_canvas.delete("all")

        if not self.segments:
            return

        canvas_width = self.svg_canvas.winfo_width()
        canvas_height = self.svg_canvas.winfo_height()

        if canvas_width <= 1 or canvas_height <= 1:
            canvas_width, canvas_height = 300, 200

        padding = 20

        all_points = []
        for segment in self.segments:
            all_points.extend(segment)

        min_x = min(p[0] for p in all_points)
        max_x = max(p[0] for p in all_points)
        min_y = min(p[1] for p in all_points)
        max_y = max(p[1] for p in all_points)

        width = max_x - min_x
        height = max_y - min_y

        if width > 0 and height > 0:
            scale_x = (canvas_width - 2 * padding) / width
            scale_y = (canvas_height - 2 * padding) / height
            scale = min(scale_x, scale_y)
        else:
            scale = 1

        for segment in self.segments:
            x1, y1 = segment[0]
            x2, y2 = segment[1]

            x1_scaled = padding + (x1 - min_x) * scale
            y1_scaled = padding + (y1 - min_y) * scale
            x2_scaled = padding + (x2 - min_x) * scale
            y2_scaled = padding + (y2 - min_y) * scale

            self.svg_canvas.create_line(x1_scaled, y1_scaled, x2_scaled, y2_scaled, fill="black", width=2)

    def circle_by_equation(self, center_x, center_y, radius):
        points = []
        x = 0
        y = radius

        while x <= y:
            points.extend([
                (center_x + x, center_y + y),
                (center_x - x, center_y + y),
                (center_x + x, center_y - y),
                (center_x - x, center_y - y),
                (center_x + y, center_y + x),
                (center_x - y, center_y + x),
                (center_x + y, center_y - x),
                (center_x - y, center_y - x)
            ])

            x += 1
            y = int(round(math.sqrt(radius * radius - x * x)))

        return points

    def circle_by_parametric(self, center_x, center_y, radius):
        points = []
        steps = int(2 * math.pi * radius)

        for i in range(steps):
            t = 2 * math.pi * i / steps
            x = center_x + int(round(radius * math.cos(t)))
            y = center_y + int(round(radius * math.sin(t)))
            points.append((x, y))

        return points

    def circle_by_bresenham(self, center_x, center_y, radius):
        points = []
        x = 0
        y = radius
        d = 3 - 2 * radius

        def add_points(x, y):
            points.extend([
                (center_x + x, center_y + y),
                (center_x - x, center_y + y),
                (center_x + x, center_y - y),
                (center_x - x, center_y - y),
                (center_x + y, center_y + x),
                (center_x - y, center_y + x),
                (center_x + y, center_y - x),
                (center_x - y, center_y - x)
            ])

        add_points(x, y)

        while y >= x:
            x += 1

            if d > 0:
                y -= 1
                d = d + 4 * (x - y) + 10
            else:
                d = d + 4 * x + 6

            add_points(x, y)

        return points

    def draw_circle(self, draw, center_x, center_y, radius, algorithm):
        if algorithm == "equation":
            points = self.circle_by_equation(center_x, center_y, radius)
        elif algorithm == "parametric":
            points = self.circle_by_parametric(center_x, center_y, radius)
        elif algorithm == "bresenham":
            points = self.circle_by_bresenham(center_x, center_y, radius)
        else:  # built-in
            draw.ellipse([center_x - radius, center_y - radius,
                          center_x + radius, center_y + radius],
                         outline="black", width=1)
            return

        for point in points:
            draw.point(point, fill="black")

    def draw_axes(self, draw, algorithm):
        if not self.segments:
            return

        for segment in self.segments:
            x1, y1 = segment[0]
            x2, y2 = segment[1]

            if algorithm == "builtin":
                draw.line([(x1, y1), (x2, y2)], fill="black", width=1)
            else:
                points = self.bresenham_line(x1, y1, x2, y2)
                for point in points:
                    draw.point(point, fill="black")

    def bresenham_line(self, x1, y1, x2, y2):
        points = []
        x1, y1, x2, y2 = int(round(x1)), int(round(y1)), int(round(x2)), int(round(y2))

        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        steep = dy > dx

        if steep:
            x1, y1 = y1, x1
            x2, y2 = y2, x2
            dx, dy = dy, dx

        if x1 > x2:
            x1, x2 = x2, x1
            y1, y2 = y2, y1

        dx = x2 - x1
        dy = abs(y2 - y1)
        error = dx / 2
        y = y1
        ystep = 1 if y1 < y2 else -1

        for x in range(x1, x2 + 1):
            coord = (y, x) if steep else (x, y)
            points.append(coord)
            error -= dy
            if error < 0:
                y += ystep
                error += dx

        return points

    def build_stadium_images(self):
        try:
            center_x = int(self.center_x_var.get())
            center_y = int(self.center_y_var.get())
            radius = int(self.radius_var.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Неверные значения параметров окружности!")
            return

        self.stadium_center = (center_x, center_y)
        self.stadium_radius = radius

        padding = 50
        if self.segments:
            all_points = []
            for segment in self.segments:
                all_points.extend(segment)

            min_x = min(p[0] for p in all_points + [(center_x - radius, center_y - radius)])
            max_x = max(p[0] for p in all_points + [(center_x + radius, center_y + radius)])
            min_y = min(p[1] for p in all_points + [(center_x - radius, center_y - radius)])
            max_y = max(p[1] for p in all_points + [(center_x + radius, center_y + radius)])
        else:
            min_x = center_x - radius - padding
            max_x = center_x + radius + padding
            min_y = center_y - radius - padding
            max_y = center_y + radius + padding

        width = int(max_x - min_x + 2 * padding)
        height = int(max_y - min_y + 2 * padding)

        offset_x = -min_x + padding
        offset_y = -min_y + padding

        algorithms = ["equation", "parametric", "bresenham", "builtin"]

        for algo in algorithms:
            image = Image.new("RGB", (width, height), "white")
            draw = ImageDraw.Draw(image)

            circle_center = (center_x + offset_x, center_y + offset_y)
            self.draw_circle(draw, circle_center[0], circle_center[1], radius, algo)

            if self.segments:
                for segment in self.segments:
                    x1, y1 = segment[0]
                    x2, y2 = segment[1]

                    start = (x1 + offset_x, y1 + offset_y)
                    end = (x2 + offset_x, y2 + offset_y)

                    if algo == "builtin":
                        draw.line([start, end], fill="red", width=2)
                    else:
                        points = self.bresenham_line(start[0], start[1], end[0], end[1])
                        for point in points:
                            draw.point(point, fill="red")

            self.images[algo] = image

        self.display_all_images()

    def display_all_images(self):
        for algo, canvas in self.canvases.items():
            if algo in self.images:
                canvas.delete("all")

                image = self.images[algo]

                photo = ImageTk.PhotoImage(image)

                canvas.create_image(0, 0, anchor=tk.NW, image=photo)
                canvas.image = photo

                canvas.configure(scrollregion=canvas.bbox(tk.ALL))

    def save_all_images(self):
        if not self.images:
            messagebox.showwarning("Предупреждение", "Нет изображений для сохранения!")
            return

        folder_path = filedialog.askdirectory()
        if not folder_path:
            return

        try:
            for algo, image in self.images.items():
                png_path = os.path.join(folder_path, f"{algo}.png")
                image.save(png_path)

                ppm_path = os.path.join(folder_path, f"{algo}.ppm")
                self.save_ppm(image, ppm_path)

            messagebox.showinfo("Успех", f"Все изображения сохранены в: {folder_path}")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить изображения: {str(e)}")

    def save_ppm(self, image, file_path):
        rgb_image = image.convert("RGB")
        width, height = rgb_image.size
        pixels = rgb_image.load()

        with open(file_path, 'w') as f:
            f.write("P3\n")
            f.write(f"{width} {height}\n")
            f.write("255\n")

            for y in range(height):
                row = []
                for x in range(width):
                    r, g, b = pixels[x, y]
                    row.extend([str(r), str(g), str(b)])
                f.write(" ".join(row) + "\n")


if __name__ == "__main__":
    root = tk.Tk()
    app = CircleRasterizationApp(root)
    root.mainloop()