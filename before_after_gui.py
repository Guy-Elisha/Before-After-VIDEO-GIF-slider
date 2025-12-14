"""
Before & After Image Comparison Animation Generator - GUI Version

A graphical interface for creating before/after comparison animations
with a sliding line effect.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import numpy as np
import cv2
import os
import threading


class BeforeAfterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Before & After Animation Generator")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)

        # Image paths
        self.before_path = tk.StringVar()
        self.after_path = tk.StringVar()
        self.output_path = tk.StringVar(value="comparison.gif")

        # Animation settings
        self.frames = tk.IntVar(value=60)
        self.duration = tk.IntVar(value=80)
        self.fps = tk.IntVar(value=20)
        self.line_width = tk.IntVar(value=1)
        self.line_color_r = tk.IntVar(value=255)
        self.line_color_g = tk.IntVar(value=255)
        self.line_color_b = tk.IntVar(value=255)
        self.reverse = tk.BooleanVar(value=True)
        self.loop = tk.BooleanVar(value=False)
        self.loop_count = tk.IntVar(value=1)
        self.hold_frames = tk.IntVar(value=0)  # Pause at each end
        self.output_format = tk.StringVar(value="GIF")

        # Preview images
        self.before_image = None
        self.after_image = None
        self.before_photo = None
        self.after_photo = None

        self.setup_ui()

    def setup_ui(self):
        # Main container with padding
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky="nsew")
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        # Configure grid weights
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)

        # === Image Selection Section ===
        self.setup_image_selection(main_frame)

        # === Preview Section ===
        self.setup_preview(main_frame)

        # === Settings Section ===
        self.setup_settings(main_frame)

        # === Output Section ===
        self.setup_output(main_frame)

        # === Generate Button ===
        self.setup_generate_button(main_frame)

    def setup_image_selection(self, parent):
        frame = ttk.LabelFrame(parent, text="Image Selection", padding="10")
        frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        frame.columnconfigure(1, weight=1)

        # Before image
        ttk.Label(frame, text="Before Image:").grid(row=0, column=0, sticky="w", padx=(0, 10))
        ttk.Entry(frame, textvariable=self.before_path, state="readonly").grid(row=0, column=1, sticky="ew", padx=(0, 10))
        ttk.Button(frame, text="Browse...", command=self.browse_before).grid(row=0, column=2)

        # After image
        ttk.Label(frame, text="After Image:").grid(row=1, column=0, sticky="w", padx=(0, 10), pady=(10, 0))
        ttk.Entry(frame, textvariable=self.after_path, state="readonly").grid(row=1, column=1, sticky="ew", padx=(0, 10), pady=(10, 0))
        ttk.Button(frame, text="Browse...", command=self.browse_after).grid(row=1, column=2, pady=(10, 0))

    def setup_preview(self, parent):
        frame = ttk.LabelFrame(parent, text="Preview", padding="10")
        frame.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(0, 10))
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=1)
        frame.rowconfigure(0, weight=1)

        # Before preview
        before_frame = ttk.Frame(frame)
        before_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        before_frame.columnconfigure(0, weight=1)
        before_frame.rowconfigure(1, weight=1)

        ttk.Label(before_frame, text="Before", font=("", 10, "bold")).grid(row=0, column=0)
        self.before_canvas = tk.Canvas(before_frame, bg="#2d2d2d", highlightthickness=1, highlightbackground="#555")
        self.before_canvas.grid(row=1, column=0, sticky="nsew")

        # After preview
        after_frame = ttk.Frame(frame)
        after_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 0))
        after_frame.columnconfigure(0, weight=1)
        after_frame.rowconfigure(1, weight=1)

        ttk.Label(after_frame, text="After", font=("", 10, "bold")).grid(row=0, column=0)
        self.after_canvas = tk.Canvas(after_frame, bg="#2d2d2d", highlightthickness=1, highlightbackground="#555")
        self.after_canvas.grid(row=1, column=0, sticky="nsew")

    def setup_settings(self, parent):
        frame = ttk.LabelFrame(parent, text="Animation Settings", padding="10")
        frame.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 10))

        # Row 0: Frames, Duration/FPS
        ttk.Label(frame, text="Frames:").grid(row=0, column=0, sticky="w", padx=(0, 5))
        ttk.Spinbox(frame, from_=10, to=200, textvariable=self.frames, width=8).grid(row=0, column=1, sticky="w")

        ttk.Label(frame, text="Duration (ms):").grid(row=0, column=2, sticky="w", padx=(20, 5))
        ttk.Spinbox(frame, from_=10, to=500, textvariable=self.duration, width=8).grid(row=0, column=3, sticky="w")

        ttk.Label(frame, text="FPS (video):").grid(row=0, column=4, sticky="w", padx=(20, 5))
        ttk.Spinbox(frame, from_=1, to=60, textvariable=self.fps, width=8).grid(row=0, column=5, sticky="w")

        # Row 1: Line settings
        ttk.Label(frame, text="Line Width:").grid(row=1, column=0, sticky="w", padx=(0, 5), pady=(10, 0))
        ttk.Spinbox(frame, from_=0, to=20, textvariable=self.line_width, width=8).grid(row=1, column=1, sticky="w", pady=(10, 0))

        ttk.Label(frame, text="Line Color (RGB):").grid(row=1, column=2, sticky="w", padx=(20, 5), pady=(10, 0))
        color_frame = ttk.Frame(frame)
        color_frame.grid(row=1, column=3, columnspan=3, sticky="w", pady=(10, 0))

        ttk.Spinbox(color_frame, from_=0, to=255, textvariable=self.line_color_r, width=5).pack(side="left")
        ttk.Spinbox(color_frame, from_=0, to=255, textvariable=self.line_color_g, width=5).pack(side="left", padx=(5, 0))
        ttk.Spinbox(color_frame, from_=0, to=255, textvariable=self.line_color_b, width=5).pack(side="left", padx=(5, 0))
        ttk.Button(color_frame, text="Pick", command=self.pick_color, width=5).pack(side="left", padx=(10, 0))

        # Row 2: Checkboxes and loop count
        ttk.Checkbutton(frame, text="Ping-pong (reverse)", variable=self.reverse).grid(row=2, column=0, columnspan=2, sticky="w", pady=(10, 0))
        ttk.Checkbutton(frame, text="Loop", variable=self.loop).grid(row=2, column=2, sticky="w", padx=(20, 0), pady=(10, 0))

        ttk.Label(frame, text="Loop count (video):").grid(row=2, column=4, sticky="w", padx=(20, 5), pady=(10, 0))
        ttk.Spinbox(frame, from_=1, to=20, textvariable=self.loop_count, width=8).grid(row=2, column=5, sticky="w", pady=(10, 0))

        # Row 3: Hold frames (delay at endpoints)
        ttk.Label(frame, text="Hold at ends:").grid(row=3, column=0, sticky="w", padx=(0, 5), pady=(10, 0))
        ttk.Spinbox(frame, from_=0, to=30, textvariable=self.hold_frames, width=8).grid(row=3, column=1, sticky="w", pady=(10, 0))
        ttk.Label(frame, text="(frames to pause at each end)").grid(row=3, column=2, columnspan=3, sticky="w", padx=(10, 0), pady=(10, 0))

    def setup_output(self, parent):
        frame = ttk.LabelFrame(parent, text="Output", padding="10")
        frame.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        frame.columnconfigure(1, weight=1)

        # Format selection
        ttk.Label(frame, text="Format:").grid(row=0, column=0, sticky="w", padx=(0, 10))
        format_frame = ttk.Frame(frame)
        format_frame.grid(row=0, column=1, sticky="w")

        ttk.Radiobutton(format_frame, text="GIF", variable=self.output_format, value="GIF", command=self.update_output_extension).pack(side="left")
        ttk.Radiobutton(format_frame, text="MP4", variable=self.output_format, value="MP4", command=self.update_output_extension).pack(side="left", padx=(10, 0))
        ttk.Radiobutton(format_frame, text="AVI", variable=self.output_format, value="AVI", command=self.update_output_extension).pack(side="left", padx=(10, 0))
        ttk.Radiobutton(format_frame, text="MOV", variable=self.output_format, value="MOV", command=self.update_output_extension).pack(side="left", padx=(10, 0))

        # Output path
        ttk.Label(frame, text="Save to:").grid(row=1, column=0, sticky="w", padx=(0, 10), pady=(10, 0))
        ttk.Entry(frame, textvariable=self.output_path).grid(row=1, column=1, sticky="ew", padx=(0, 10), pady=(10, 0))
        ttk.Button(frame, text="Browse...", command=self.browse_output).grid(row=1, column=2, pady=(10, 0))

    def setup_generate_button(self, parent):
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=4, column=0, columnspan=2, pady=(0, 10))

        self.generate_btn = ttk.Button(button_frame, text="Generate Animation", command=self.generate, style="Accent.TButton")
        self.generate_btn.pack(side="left", padx=(0, 10))

        self.progress = ttk.Progressbar(button_frame, mode="indeterminate", length=200)
        self.progress.pack(side="left")

        self.status_label = ttk.Label(button_frame, text="")
        self.status_label.pack(side="left", padx=(10, 0))

    def browse_before(self):
        path = filedialog.askopenfilename(
            title="Select Before Image",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.bmp *.gif *.webp"),
                ("All files", "*.*")
            ]
        )
        if path:
            self.before_path.set(path)
            self.load_preview(path, "before")

    def browse_after(self):
        path = filedialog.askopenfilename(
            title="Select After Image",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.bmp *.gif *.webp"),
                ("All files", "*.*")
            ]
        )
        if path:
            self.after_path.set(path)
            self.load_preview(path, "after")

    def browse_output(self):
        fmt = self.output_format.get().lower()
        path = filedialog.asksaveasfilename(
            title="Save Animation As",
            defaultextension=f".{fmt}",
            filetypes=[
                (f"{self.output_format.get()} files", f"*.{fmt}"),
                ("All files", "*.*")
            ]
        )
        if path:
            self.output_path.set(path)

    def update_output_extension(self):
        current = self.output_path.get()
        if current:
            base = os.path.splitext(current)[0]
            new_ext = self.output_format.get().lower()
            self.output_path.set(f"{base}.{new_ext}")

    def load_preview(self, path, which):
        try:
            img = Image.open(path)
            img.thumbnail((400, 300), Image.Resampling.LANCZOS)

            photo = ImageTk.PhotoImage(img)

            if which == "before":
                self.before_image = img
                self.before_photo = photo
                self.before_canvas.delete("all")
                self.before_canvas.create_image(
                    self.before_canvas.winfo_width() // 2,
                    self.before_canvas.winfo_height() // 2,
                    image=photo, anchor="center"
                )
                # Bind resize
                self.before_canvas.bind("<Configure>", lambda e: self.redraw_preview("before"))
            else:
                self.after_image = img
                self.after_photo = photo
                self.after_canvas.delete("all")
                self.after_canvas.create_image(
                    self.after_canvas.winfo_width() // 2,
                    self.after_canvas.winfo_height() // 2,
                    image=photo, anchor="center"
                )
                self.after_canvas.bind("<Configure>", lambda e: self.redraw_preview("after"))

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load image: {e}")

    def redraw_preview(self, which):
        if which == "before" and self.before_photo:
            self.before_canvas.delete("all")
            self.before_canvas.create_image(
                self.before_canvas.winfo_width() // 2,
                self.before_canvas.winfo_height() // 2,
                image=self.before_photo, anchor="center"
            )
        elif which == "after" and self.after_photo:
            self.after_canvas.delete("all")
            self.after_canvas.create_image(
                self.after_canvas.winfo_width() // 2,
                self.after_canvas.winfo_height() // 2,
                image=self.after_photo, anchor="center"
            )

    def pick_color(self):
        try:
            from tkinter import colorchooser
            color = colorchooser.askcolor(
                initialcolor=(self.line_color_r.get(), self.line_color_g.get(), self.line_color_b.get()),
                title="Choose Line Color"
            )
            if color[0]:
                r, g, b = [int(c) for c in color[0]]
                self.line_color_r.set(r)
                self.line_color_g.set(g)
                self.line_color_b.set(b)
        except Exception as e:
            messagebox.showerror("Error", f"Color picker error: {e}")

    def generate(self):
        # Validate inputs
        if not self.before_path.get():
            messagebox.showerror("Error", "Please select a 'before' image")
            return
        if not self.after_path.get():
            messagebox.showerror("Error", "Please select an 'after' image")
            return
        if not self.output_path.get():
            messagebox.showerror("Error", "Please specify an output path")
            return

        # Disable button and start progress
        self.generate_btn.config(state="disabled")
        self.progress.start()
        self.status_label.config(text="Generating...")

        # Run in background thread
        thread = threading.Thread(target=self.generate_animation)
        thread.daemon = True
        thread.start()

    def generate_animation(self):
        try:
            # Load images
            before_img = Image.open(self.before_path.get()).convert("RGB")
            after_img = Image.open(self.after_path.get()).convert("RGB")

            # Ensure same size
            if before_img.size != after_img.size:
                after_img = after_img.resize(before_img.size, Image.Resampling.LANCZOS)

            width, height = before_img.size
            frames_count = self.frames.get()
            line_width = self.line_width.get()
            line_color = (self.line_color_r.get(), self.line_color_g.get(), self.line_color_b.get())

            animation_frames = []

            # Generate frames
            for i in range(frames_count):
                line_x = int((i / (frames_count - 1)) * width)
                frame = Image.new("RGB", (width, height))

                if line_x > 0:
                    before_crop = before_img.crop((0, 0, line_x, height))
                    frame.paste(before_crop, (0, 0))

                if line_x < width:
                    after_crop = after_img.crop((line_x, 0, width, height))
                    frame.paste(after_crop, (line_x, 0))

                if line_width > 0 and 0 < line_x < width:
                    line_start = max(0, line_x - line_width // 2)
                    line_end = min(width, line_x + line_width // 2 + 1)
                    for x in range(line_start, line_end):
                        for y in range(height):
                            frame.putpixel((x, y), line_color)

                animation_frames.append(frame)

            hold_count = self.hold_frames.get()

            # Add hold/pause at the end position (right side - after image fully shown)
            if hold_count > 0:
                last_frame = animation_frames[-1]
                for _ in range(hold_count):
                    animation_frames.append(last_frame)

            # Add reverse frames (go back from right to left)
            if self.reverse.get():
                first_frame = animation_frames[0]
                # Add frames from second-to-last back to first (index 0)
                num_original = frames_count
                for i in range(num_original - 2, -1, -1):
                    animation_frames.append(animation_frames[i])

                # Add hold/pause at the start position (left side - before image fully shown)
                if hold_count > 0:
                    for _ in range(hold_count):
                        animation_frames.append(first_frame)

            # Save based on format
            output_path = self.output_path.get()
            output_lower = output_path.lower()

            if output_lower.endswith(('.mp4', '.avi', '.mov')):
                self.save_as_video(animation_frames, output_path, width, height)
            else:
                self.save_as_gif(animation_frames, output_path)

            # Success
            self.root.after(0, lambda: self.generation_complete(True, f"Saved to: {output_path}"))

        except Exception as e:
            self.root.after(0, lambda: self.generation_complete(False, str(e)))

    def save_as_gif(self, frames, output_path):
        frames[0].save(
            output_path,
            save_all=True,
            append_images=frames[1:],
            duration=self.duration.get(),
            loop=0 if self.loop.get() else 1,
        )

    def save_as_video(self, frames, output_path, width, height):
        # Ensure even dimensions
        width = width if width % 2 == 0 else width - 1
        height = height if height % 2 == 0 else height - 1

        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        video_writer = cv2.VideoWriter(output_path, fourcc, self.fps.get(), (width, height))

        loop_count = self.loop_count.get() if self.loop.get() else 1
        for _ in range(loop_count):
            for frame in frames:
                if frame.size != (width, height):
                    frame = frame.resize((width, height), Image.Resampling.LANCZOS)
                frame_array = np.array(frame)
                frame_bgr = cv2.cvtColor(frame_array, cv2.COLOR_RGB2BGR)
                video_writer.write(frame_bgr)

        video_writer.release()

    def generation_complete(self, success, message):
        self.progress.stop()
        self.generate_btn.config(state="normal")

        if success:
            self.status_label.config(text="Done!")
            messagebox.showinfo("Success", message)
        else:
            self.status_label.config(text="Failed")
            messagebox.showerror("Error", f"Generation failed: {message}")


def main():
    root = tk.Tk()

    # Try to set a modern theme
    try:
        root.tk.call("source", "azure.tcl")
        root.tk.call("set_theme", "dark")
    except:
        pass  # Use default theme

    app = BeforeAfterGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
