from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from tkinter import ttk
import platform

import cv2
from PIL import Image, ImageTk

from .image_document import ImageDocument
from .image_processor import ImageProcessor


class MainWindow(tk.Tk):
    """Tkinter GUI that coordinates file I/O, processing, and display."""

    def __init__(self):
        super().__init__()
        self.title("Bista Image Tool")
        self.geometry("1000x700")
        self.minsize(900, 600)
        self.configure(bg=self.cget("bg"))

        self.document = ImageDocument()
        self.processor = ImageProcessor()
        self._photo_image: ImageTk.PhotoImage | None = None
        self._effect_bases: dict[str, any] = {}

        # Palette / typography (reset to simple defaults)
        self.font_primary = ("Segoe UI", 10)
        self.font_heading = ("Segoe UI", 11, "bold")
        self.accent_color = "#2b6cb0"
        self.panel_bg = "#f0f0f0"
        self.panel_bg_light = "#e0e0e0"
        self.text_color = "#111111"
        self.text_muted_color = "#333333"

        self._build_menu()
        self._build_layout()
        self._build_controls()
        self._build_status_bar()
        self._update_controls_state(False)

    # UI building helpers -------------------------------------------------
    def _build_menu(self):
        menubar = tk.Menu(self)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Open...", command=self.open_image, accelerator="Ctrl+O")
        file_menu.add_command(label="Save", command=self.save_image, accelerator="Ctrl+S")
        file_menu.add_command(label="Save As...", command=self.save_image_as, accelerator="Ctrl+Shift+S")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.quit)
        menubar.add_cascade(label="File", menu=file_menu)

        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label="Undo", command=self.undo, accelerator="Ctrl+Z")
        edit_menu.add_command(label="Redo", command=self.redo, accelerator="Ctrl+Y")
        menubar.add_cascade(label="Edit", menu=edit_menu)

        self.config(menu=menubar)

        modifier = "Command" if platform.system() == "Darwin" else "Control"
        self.bind_all(f"<{modifier}-o>", lambda e: self.open_image())
        self.bind_all(f"<{modifier}-s>", lambda e: self.save_image())
        self.bind_all(f"<{modifier}-Shift-KeyPress-S>", lambda e: self.save_image_as())
        self.bind_all(f"<{modifier}-z>", lambda e: self.undo())
        self.bind_all(f"<{modifier}-y>", lambda e: self.redo())

    def _build_layout(self):
        # main layout: controls on left, image display center, status bar bottom
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        controls_container = tk.Frame(self, width=260, bg=self.panel_bg, bd=0, highlightthickness=0)
        controls_container.grid(row=0, column=0, sticky="ns")
        controls_container.grid_propagate(False)

        self.controls_canvas = tk.Canvas(controls_container, width=260, bg=self.panel_bg, highlightthickness=0, bd=0)
        scrollbar = tk.Scrollbar(controls_container, orient="vertical", command=self.controls_canvas.yview)
        self.controls_frame = tk.Frame(self.controls_canvas, bg=self.panel_bg, padx=8, pady=8)

        self.controls_canvas.create_window((0, 0), window=self.controls_frame, anchor="nw")
        self.controls_canvas.configure(yscrollcommand=scrollbar.set)

        self.controls_canvas.pack(side="left", fill="y", expand=False)
        scrollbar.pack(side="right", fill="y")

        self.controls_frame.bind("<Configure>", lambda e: self.controls_canvas.configure(scrollregion=self.controls_canvas.bbox("all")))
        self._bind_mousewheel(self.controls_canvas)

        image_area = tk.Frame(self, bg=self.cget("bg"), padx=0, pady=0, bd=0)
        image_area.grid(row=0, column=1, sticky="nsew")
        image_area.rowconfigure(0, weight=1)
        image_area.columnconfigure(0, weight=1)

        self.image_panel = tk.Label(image_area, bd=1, relief=tk.SUNKEN, bg="#f8f8f8")
        self.image_panel.grid(row=0, column=0, sticky="nsew")

    def _build_controls(self):
        tk.Label(self.controls_frame, text="Biste Studio", fg=self.text_color, bg=self.panel_bg,
                 font=self.font_heading).pack(anchor="w", pady=(0, 12))

        # Quick open
        self.open_button = self._button(self.controls_frame, "Open Image...", self.open_image, primary=True)
        self.open_button.pack(fill="x", pady=(0, 12))

        self._section_label("Adjustments")

        tk.Label(self.controls_frame, text="Blur (1-25)", fg=self.text_muted_color, bg=self.panel_bg,
                 font=self.font_primary).pack(anchor="w")
        self.blur_var = tk.IntVar(value=5)
        self.blur_scale = tk.Scale(self.controls_frame, from_=1, to=25, orient=tk.HORIZONTAL, variable=self.blur_var,
                                   highlightthickness=0, bg=self.panel_bg, fg=self.text_color, troughcolor=self.panel_bg_light,
                                   sliderrelief=tk.FLAT)
        self.blur_scale.pack(fill="x")
        self.apply_blur_btn = self._button(self.controls_frame, "Apply Blur", self.apply_blur)
        self.apply_blur_btn.pack(fill="x", pady=4)

        tk.Label(self.controls_frame, text="Brightness (-100 to 100)", fg=self.text_muted_color, bg=self.panel_bg,
                 font=self.font_primary).pack(anchor="w", pady=(8, 0))
        self.brightness_var = tk.IntVar(value=0)
        self.brightness_scale = tk.Scale(self.controls_frame, from_=-100, to=100, orient=tk.HORIZONTAL, variable=self.brightness_var,
                                         highlightthickness=0, bg=self.panel_bg, fg=self.text_color, troughcolor=self.panel_bg_light,
                                         sliderrelief=tk.FLAT)
        self.brightness_scale.pack(fill="x")

        tk.Label(self.controls_frame, text="Contrast (0.5 to 2.0)", fg=self.text_muted_color, bg=self.panel_bg,
                 font=self.font_primary).pack(anchor="w")
        self.contrast_var = tk.DoubleVar(value=1.0)
        self.contrast_scale = tk.Scale(self.controls_frame, from_=0.5, to=2.0, resolution=0.1, orient=tk.HORIZONTAL, variable=self.contrast_var,
                                       highlightthickness=0, bg=self.panel_bg, fg=self.text_color, troughcolor=self.panel_bg_light,
                                       sliderrelief=tk.FLAT)
        self.contrast_scale.pack(fill="x")
        self.apply_bc_btn = self._button(self.controls_frame, "Apply Brightness/Contrast", self.apply_brightness_contrast)
        self.apply_bc_btn.pack(fill="x", pady=6)

        self._section_label("Effects")
        self.grayscale_btn = self._button(self.controls_frame, "Grayscale", self.apply_grayscale)
        self.grayscale_btn.pack(fill="x", pady=2)
        self.edges_btn = self._button(self.controls_frame, "Edge Detection", self.apply_edges)
        self.edges_btn.pack(fill="x", pady=2)

        self._section_label("Rotate")
        rotate_frame = tk.Frame(self.controls_frame, bg=self.panel_bg)
        rotate_frame.pack(fill="x")
        self.rotate_buttons = []
        for angle in (90, 180, 270):
            btn = self._button(rotate_frame, f"{angle}°", lambda a=angle: self.apply_rotation(a), compact=True)
            btn.pack(side="left", expand=True, padx=2)
            self.rotate_buttons.append(btn)

        self._section_label("Flip")
        flip_frame = tk.Frame(self.controls_frame, bg=self.panel_bg)
        flip_frame.pack(fill="x")
        self.flip_h_btn = self._button(flip_frame, "Horizontal", lambda: self.apply_flip("horizontal"), compact=True)
        self.flip_h_btn.pack(side="left", expand=True, padx=2)
        self.flip_v_btn = self._button(flip_frame, "Vertical", lambda: self.apply_flip("vertical"), compact=True)
        self.flip_v_btn.pack(side="left", expand=True, padx=2)

        self._section_label("Size")
        self.resize_btn = self._button(self.controls_frame, "Resize...", self.apply_resize)
        self.resize_btn.pack(fill="x", pady=(6, 8))
        self.reset_button = self._button(self.controls_frame, "Reset to Original", self.reset_image, danger=True)
        self.reset_button.pack(fill="x")

        tk.Label(self.controls_frame, text="", bg=self.panel_bg).pack(expand=True, fill="both")

        self._interactive_widgets = [
            self.apply_blur_btn,
            self.apply_bc_btn,
            self.grayscale_btn,
            self.edges_btn,
            self.flip_h_btn,
            self.flip_v_btn,
            self.resize_btn,
            self.reset_button,
            *self.rotate_buttons,
            self.blur_scale,
            self.brightness_scale,
            self.contrast_scale,
        ]

    def _build_status_bar(self):
        self.status_var = tk.StringVar(value="No image loaded")
        status = tk.Label(self, textvariable=self.status_var, bd=1, relief=tk.SUNKEN, anchor="w", padx=6,
                          bg=self.panel_bg_light, fg=self.text_color, font=self.font_primary)
        status.grid(row=1, column=0, columnspan=2, sticky="ew")

    # File operations ------------------------------------------------------
    def open_image(self):
        path = filedialog.askopenfilename(title="Open Image", filetypes=[("Image Files", "*.jpg;*.jpeg;*.png;*.bmp")])
        if not path:
            return
        try:
            image = self.document.open(path)
            self._reset_effect_cache()
            self._display_image(image)
        except Exception as exc:  # broad catch -> message box
            messagebox.showerror("Open Error", str(exc))

    def save_image(self):
        if self.document.image is None:
            messagebox.showinfo("Save", "No image to save.")
            return
        try:
            self.document.save()
            messagebox.showinfo("Save", f"Saved to {self.document.filepath}")
            self._update_status()
        except Exception as exc:
            messagebox.showerror("Save Error", str(exc))

    def save_image_as(self):
        if self.document.image is None:
            messagebox.showinfo("Save", "No image to save.")
            return
        path = filedialog.asksaveasfilename(title="Save Image As", defaultextension=".png",
                                            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg;*.jpeg"), ("Bitmap", "*.bmp")])
        if not path:
            return
        try:
            self.document.save(path)
            messagebox.showinfo("Save", f"Saved to {path}")
            self._update_status()
        except Exception as exc:
            messagebox.showerror("Save Error", str(exc))

    # History --------------------------------------------------------------
    def undo(self):
        image = self.document.undo()
        if image is None:
            return
        self._reset_effect_cache()
        self._display_image(image)

    def redo(self):
        image = self.document.redo()
        if image is None:
            return
        self._reset_effect_cache()
        self._display_image(image)

    # Processing actions ---------------------------------------------------
    def apply_grayscale(self):
        self._apply("grayscale", lambda img: self.processor.to_grayscale(img))

    def apply_edges(self):
        self._apply("edges", lambda img: self.processor.edges(img))

    def apply_blur(self):
        k = self.blur_var.get()
        self._apply("blur", lambda img: self.processor.blur(img, k))

    def apply_brightness_contrast(self):
        b = self.brightness_var.get()
        c = self.contrast_var.get()
        self._apply("brightness_contrast", lambda img: self.processor.adjust_brightness_contrast(img, brightness=b, contrast=c))

    def apply_rotation(self, angle: int):
        self._apply("rotate", lambda img: self.processor.rotate(img, angle))

    def apply_flip(self, mode: str):
        self._apply("flip", lambda img: self.processor.flip(img, mode))

    def apply_resize(self):
        if not self._require_image():
            return
        current = self.document.image
        assert current is not None  # for type checker
        h, w = current.shape[:2]
        new_w = simpledialog.askinteger("Resize", f"New width (current {w}):", minvalue=1, initialvalue=w)
        if new_w is None:
            return
        new_h = simpledialog.askinteger("Resize", f"New height (current {h}):", minvalue=1, initialvalue=h)
        if new_h is None:
            return
        max_dim = 10000
        if new_w > max_dim or new_h > max_dim:
            messagebox.showerror("Resize Error", f"Dimensions too large. Please choose values ≤ {max_dim}.")
            return
        self._apply("resize", lambda img: self.processor.resize(img, width=new_w, height=new_h))

    def reset_image(self):
        image = self.document.reset()
        if image is None:
            return
        self._reset_effect_cache()
        self._display_image(image)

    # Helpers --------------------------------------------------------------
    def _apply(self, effect_name: str, func):
        if not self._require_image():
            return
        try:
            base_image = self._effect_bases.get(effect_name)
            if base_image is None and self.document.image is not None:
                base_image = self.document.image.copy()
                self._effect_bases[effect_name] = base_image.copy()

            result = func(base_image)
            self.document.update_image(result)
            self._display_image(result)
        except Exception as exc:
            messagebox.showerror("Processing Error", str(exc))

    def _require_image(self) -> bool:
        if self.document.image is None:
            messagebox.showinfo("No Image", "Please open an image first.")
            return False
        return True

    # UI helpers -----------------------------------------------------------
    def _button(self, parent, label, command, primary=False, danger=False, compact=False):
        background_color = self.accent_color if primary else ("#ef4444" if danger else self.panel_bg_light)
        text_color = "#000000" if (primary or danger) else self.text_color
        border_color = "#1d4ed8" if primary else ("#b91c1c" if danger else "#cccccc")
        pad_y = 4 if compact else 6
        return tk.Button(
            parent,
            text=label,
            command=command,
            bg=background_color,
            fg=text_color,
            activebackground=background_color,
            activeforeground=text_color,
            relief=tk.FLAT,
            font=self.font_primary,
            padx=8,
            pady=pad_y,
            bd=0,
            highlightthickness=1,
            highlightbackground=border_color,
            highlightcolor=border_color,
            cursor="hand2",
        )

    def _section_label(self, text):
        tk.Label(self.controls_frame, text=text, fg=self.text_color, bg=self.panel_bg,
                 font=self.font_heading).pack(anchor="w", pady=(10, 4))

    def _bind_mousewheel(self, widget):
        # Enable scrolling on different platforms
        if platform.system() == "Darwin":
            widget.bind_all("<MouseWheel>", lambda e: widget.yview_scroll(int(-1 * e.delta), "units"))
        else:
            widget.bind_all("<MouseWheel>", lambda e: widget.yview_scroll(int(-1 * e.delta / 120), "units"))
            widget.bind_all("<Button-4>", lambda e: widget.yview_scroll(-1, "units"))
            widget.bind_all("<Button-5>", lambda e: widget.yview_scroll(1, "units"))

    def _display_image(self, image):
        # Resize to fit label while preserving aspect ratio
        panel_w = self.image_panel.winfo_width() or 700
        panel_h = self.image_panel.winfo_height() or 600
        h, w = image.shape[:2]
        scale = min(panel_w / w, panel_h / h, 1.0)
        new_w, new_h = int(w * scale), int(h * scale)
        resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)

        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(rgb)
        self._photo_image = ImageTk.PhotoImage(pil_image)
        self.image_panel.configure(image=self._photo_image)
        self._update_status()
        self._update_controls_state(self.document.image is not None)

    def _update_status(self):
        dirty_mark = "*" if self.document.dirty else ""
        self.status_var.set(f"File: {self.document.filename}{dirty_mark} | Size: {self.document.dimensions}")

    def _reset_effect_cache(self):
        self._effect_bases.clear()

    def _update_controls_state(self, enabled: bool):
        state = tk.NORMAL if enabled else tk.DISABLED
        for widget in getattr(self, "_interactive_widgets", []):
            try:
                widget.configure(state=state)
            except tk.TclError:
                pass


def run():
    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    run()
