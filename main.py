import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import threading
import os
from pathlib import Path
from image_processor import ImageProcessor
import io
import random
import string
from datetime import datetime

class ImageUpscalerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Upscaler & Background Remover")
        self.root.geometry("1000x700")
        self.root.configure(bg='#2b2b2b')
        
        self.processor = ImageProcessor()
        self.image_queue = []  # List of (filename, PIL Image) tuples
        self.processed_images = []  # List of (filename, PIL Image) tuples
        self.current_index = 0
        
        self.setup_ui()
        
    def setup_ui(self):
        # Title
        title_label = tk.Label(
            self.root, 
            text="Image Upscaler & Background Remover",
            font=("Arial", 20, "bold"),
            bg='#2b2b2b',
            fg='white'
        )
        title_label.pack(pady=20)
        
        # Buttons Frame
        button_frame = tk.Frame(self.root, bg='#2b2b2b')
        button_frame.pack(pady=10)
        
        # Generate Image Section
        gen_frame = tk.Frame(self.root, bg='#2b2b2b')
        gen_frame.pack(pady=10, fill=tk.X, padx=20)
        
        # Prompt Label
        prompt_label = tk.Label(
            gen_frame,
            text="📝 Image Prompt:",
            font=("Arial", 10, "bold"),
            bg='#2b2b2b',
            fg='white'
        )
        prompt_label.pack(side=tk.LEFT, padx=5)
        
        # Prompt Entry
        self.prompt_entry = tk.Entry(
            gen_frame,
            font=("Arial", 11),
            bg='#3b3b3b',
            fg='white',
            insertbackground='white',
            width=50
        )
        self.prompt_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.prompt_entry.bind('<Return>', lambda e: self.generate_image())
        
        # Generate Button
        self.generate_btn = tk.Button(
            gen_frame,
            text="✨ Generate with FLUX",
            command=self.generate_image,
            font=("Arial", 11, "bold"),
            bg='#FF6B35',
            fg='white',
            padx=15,
            pady=5,
            cursor='hand2'
        )
        self.generate_btn.pack(side=tk.LEFT, padx=5)
        
        # Buttons Frame
        button_frame = tk.Frame(self.root, bg='#2b2b2b')
        button_frame.pack(pady=10)
        
        # Upload Button
        self.upload_btn = tk.Button(
            button_frame,
            text="📁 Upload Images (Batch)",
            command=self.upload_image,
            font=("Arial", 12),
            bg='#4CAF50',
            fg='white',
            padx=20,
            pady=10,
            cursor='hand2'
        )
        self.upload_btn.grid(row=0, column=0, padx=10)
        
        # Paste Button
        self.paste_btn = tk.Button(
            button_frame,
            text="📋 Paste from Clipboard",
            command=self.paste_image,
            font=("Arial", 12),
            bg='#2196F3',
            fg='white',
            padx=20,
            pady=10,
            cursor='hand2'
        )
        self.paste_btn.grid(row=0, column=1, padx=10)
        
        # Process Button
        self.process_btn = tk.Button(
            button_frame,
            text="🚀 Process All Images",
            command=self.process_images,
            font=("Arial", 12),
            bg='#FF9800',
            fg='white',
            padx=20,
            pady=10,
            cursor='hand2',
            state='disabled'
        )
        self.process_btn.grid(row=0, column=2, padx=10)
        
        # Save Button
        self.save_btn = tk.Button(
            button_frame,
            text="💾 Save All Results",
            command=self.save_images,
            font=("Arial", 12),
            bg='#9C27B0',
            fg='white',
            padx=20,
            pady=10,
            cursor='hand2',
            state='disabled'
        )
        self.save_btn.grid(row=0, column=3, padx=10)
        
        # Refresh Button
        self.refresh_btn = tk.Button(
            button_frame,
            text="🔄 Refresh",
            command=self.refresh_app,
            font=("Arial", 12),
            bg='#F44336',
            fg='white',
            padx=20,
            pady=10,
            cursor='hand2'
        )
        self.refresh_btn.grid(row=0, column=4, padx=10)
        
        # Progress Bar
        self.progress = ttk.Progressbar(
            self.root,
            mode='indeterminate',
            length=400
        )
        self.progress.pack(pady=10)
        
        # Status Label
        self.status_label = tk.Label(
            self.root,
            text="Ready to process images",
            font=("Arial", 10),
            bg='#2b2b2b',
            fg='#90EE90'
        )
        self.status_label.pack(pady=5)
        
        # Image counter label
        self.counter_label = tk.Label(
            self.root,
            text="Images loaded: 0 | Processed: 0",
            font=("Arial", 10, "bold"),
            bg='#2b2b2b',
            fg='#FFA500'
        )
        self.counter_label.pack(pady=5)
        
        # Image Display Frame
        display_frame = tk.Frame(self.root, bg='#2b2b2b')
        display_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Original Image
        original_frame = tk.LabelFrame(
            display_frame,
            text="Original Image",
            font=("Arial", 12, "bold"),
            bg='#3b3b3b',
            fg='white',
            padx=10,
            pady=10
        )
        original_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        self.original_canvas = tk.Canvas(
            original_frame,
            bg='#4b4b4b',
            highlightthickness=0
        )
        self.original_canvas.pack(fill=tk.BOTH, expand=True)
        
        # Processed Image
        processed_frame = tk.LabelFrame(
            display_frame,
            text="Processed Image (Upscaled & No BG)",
            font=("Arial", 12, "bold"),
            bg='#3b3b3b',
            fg='white',
            padx=10,
            pady=10
        )
        processed_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        self.processed_canvas = tk.Canvas(
            processed_frame,
            bg='#4b4b4b',
            highlightthickness=0
        )
        self.processed_canvas.pack(fill=tk.BOTH, expand=True)
        
    def upload_image(self):
        file_paths = filedialog.askopenfilenames(
            title="Select images (multiple selection allowed)",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.bmp *.gif *.tiff"),
                ("All files", "*.*")
            ]
        )
        
        if file_paths:
            self.load_images(file_paths)
    
    def paste_image(self):
        try:
            # Try to get image from clipboard
            from PIL import ImageGrab
            img = ImageGrab.grabclipboard()
            
            if img is None:
                messagebox.showerror("Error", "No image found in clipboard!")
                return
            
            # Add pasted image to queue with a generated name
            filename = f"pasted_image_{len(self.image_queue) + 1}.png"
            self.image_queue.append((filename, img))
            self.update_counter()
            
            # Display first image
            if len(self.image_queue) == 1:
                self.display_image(img, self.original_canvas)
            
            self.process_btn.config(state='normal')
            self.update_status(f"Pasted image added to queue ({len(self.image_queue)} total)", "success")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to paste image: {str(e)}")
    
    def load_images(self, file_paths):
        """Load multiple images into the queue"""
        loaded_count = 0
        for file_path in file_paths:
            try:
                img = Image.open(file_path)
                filename = Path(file_path).name
                self.image_queue.append((filename, img))
                loaded_count += 1
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load {Path(file_path).name}: {str(e)}")
        
        if loaded_count > 0:
            # Display first image
            self.display_image(self.image_queue[0][1], self.original_canvas)
            self.process_btn.config(state='normal')
            self.update_counter()
            self.update_status(f"Loaded {loaded_count} images", "success")
    
    def load_image(self, file_path):
        """Load single image (kept for compatibility)"""
        try:
            img = Image.open(file_path)
            filename = Path(file_path).name
            self.image_queue.append((filename, img))
            self.display_image(img, self.original_canvas)
            self.process_btn.config(state='normal')
            self.update_counter()
            self.update_status(f"Loaded: {filename}", "success")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load image: {str(e)}")
    
    def display_image(self, img, canvas):
        # Resize image to fit canvas while maintaining aspect ratio
        canvas_width = canvas.winfo_width() if canvas.winfo_width() > 1 else 400
        canvas_height = canvas.winfo_height() if canvas.winfo_height() > 1 else 400
        
        img_copy = img.copy()
        img_copy.thumbnail((canvas_width - 20, canvas_height - 20), Image.Resampling.LANCZOS)
        
        # Create photo image
        photo = ImageTk.PhotoImage(img_copy)
        
        # Display on canvas
        canvas.delete("all")
        x = (canvas_width - img_copy.width) // 2
        y = (canvas_height - img_copy.height) // 2
        canvas.create_image(x, y, anchor=tk.NW, image=photo)
        canvas.image = photo  # Keep a reference
    
    def update_counter(self):
        """Update the image counter display"""
        self.counter_label.config(
            text=f"Images loaded: {len(self.image_queue)} | Processed: {len(self.processed_images)}"
        )
    
    def generate_image(self):
        """Generate an image using ImageRouter API with FLUX 2 Klein model"""
        prompt = self.prompt_entry.get().strip()
        
        if not prompt:
            messagebox.showerror("Error", "Please enter a prompt to generate an image!")
            return
        
        self.generate_btn.config(state='disabled')
        self.process_btn.config(state='disabled')
        self.upload_btn.config(state='disabled')
        self.paste_btn.config(state='disabled')
        self.progress.start()
        self.update_status("Generating image with FLUX 2 Klein... This may take 30-60 seconds.", "info")
        
        # Run generation in a separate thread
        thread = threading.Thread(target=self.generate_image_thread, args=(prompt,))
        thread.daemon = True
        thread.start()
    
    def generate_image_thread(self, prompt):
        """Thread function to generate image"""
        try:
            # Generate image using ImageRouter API
            generated_image = self.processor.generate_image(prompt)
            
            if generated_image is None:
                self.root.after(0, lambda: messagebox.showerror(
                    "Error", 
                    "Failed to generate image. Please check your prompt and try again."
                ))
                self.root.after(0, self.on_generation_complete)
                return
            
            # Add generated image to queue with a timestamp-based filename
            filename = f"generated_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            self.image_queue.append((filename, generated_image))
            
            # Display the generated image
            self.root.after(0, lambda: self.display_image(generated_image, self.original_canvas))
            self.root.after(0, self.update_counter)
            
            self.root.after(0, lambda: self.update_status(
                f"Image generated successfully! Click 'Process All Images' to upscale and remove background.",
                "success"
            ))
            
            # Enable process button
            self.root.after(0, lambda: self.process_btn.config(state='normal'))
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"Generation error: {str(e)}"))
        finally:
            self.root.after(0, self.on_generation_complete)
    
    def on_generation_complete(self):
        """Re-enable buttons after generation"""
        self.generate_btn.config(state='normal')
        self.upload_btn.config(state='normal')
        self.paste_btn.config(state='normal')
        self.progress.stop()
    
    def process_images(self):
        if not self.image_queue:
            messagebox.showerror("Error", "Please load images first!")
            return
        
        self.process_btn.config(state='disabled')
        self.upload_btn.config(state='disabled')
        self.paste_btn.config(state='disabled')
        self.progress.start()
        self.update_status(f"Processing {len(self.image_queue)} images... This may take a while.", "info")
        
        # Clear previous processed images
        self.processed_images = []
        
        # Run processing in a separate thread
        thread = threading.Thread(target=self.process_thread_batch)
        thread.start()
    
    def process_thread_batch(self):
        try:
            total = len(self.image_queue)
            
            for idx, (filename, image) in enumerate(self.image_queue, 1):
                # Update status
                self.root.after(0, lambda i=idx, t=total, f=filename: 
                    self.update_status(f"Processing {i}/{t}: {f}", "info"))
                
                # Process the image
                result = self.processor.process_image(
                    image,
                    target_size=(5000, 5000),
                    callback=None
                )
                
                self.processed_images.append((filename, result))
                
                # Update counter
                self.root.after(0, self.update_counter)
                
                # Display current processed image
                if idx == 1:
                    self.root.after(0, lambda img=result: self.display_image(img, self.processed_canvas))
            
            # Update UI in main thread
            self.root.after(0, self.on_processing_complete_batch)
            
        except Exception as e:
            self.root.after(0, lambda: self.on_processing_error(str(e)))
    
    def on_processing_complete_batch(self):
        self.progress.stop()
        
        # Display first processed image
        if self.processed_images:
            self.display_image(self.processed_images[0][1], self.processed_canvas)
        
        self.save_btn.config(state='normal')
        self.process_btn.config(state='normal')
        self.upload_btn.config(state='normal')
        self.paste_btn.config(state='normal')
        self.update_status(f"All {len(self.processed_images)} images processed successfully!", "success")
        messagebox.showinfo("Success", f"Processed {len(self.processed_images)} images!")
    
    def process_image(self):
        """Legacy single image processing (kept for compatibility)"""
        if not self.image_queue:
            messagebox.showerror("Error", "Please load an image first!")
            return
        
        self.process_images()
    
    def process_thread(self):
        """Legacy single image processing thread (kept for compatibility)"""
        try:
            if not self.image_queue:
                return
            
            # Process the first image
            filename, image = self.image_queue[0]
            result = self.processor.process_image(
                image,
                target_size=(5000, 5000),
                callback=self.update_status
            )
            
            self.processed_images = [(filename, result)]
            
            # Update UI in main thread
            self.root.after(0, self.on_processing_complete)
            
        except Exception as e:
            self.root.after(0, lambda: self.on_processing_error(str(e)))
    
    def on_processing_complete(self):
        """Legacy completion handler"""
        self.progress.stop()
        if self.processed_images:
            self.display_image(self.processed_images[0][1], self.processed_canvas)
        self.save_btn.config(state='normal')
        self.process_btn.config(state='normal')
        self.upload_btn.config(state='normal')
        self.paste_btn.config(state='normal')
        self.update_counter()
        self.update_status("Processing complete!", "success")
    
    def on_processing_error(self, error_msg):
        self.progress.stop()
        self.process_btn.config(state='normal')
        self.upload_btn.config(state='normal')
        self.paste_btn.config(state='normal')
        messagebox.showerror("Processing Error", f"Failed to process image:\n{error_msg}")
        self.update_status("Processing failed", "error")
    
    def save_images(self):
        """Save all processed images"""
        if not self.processed_images:
            messagebox.showerror("Error", "No processed images to save!")
            return
        
        download_path = Path(r"C:\Users\pc\Downloads")
        saved_files = []
        
        try:
            for original_filename, processed_img in self.processed_images:
                # Generate random filename
                random_string = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                
                # Get original extension or randomly choose
                original_ext = Path(original_filename).suffix.lower()
                if original_ext in ['.png', '.jpg', '.jpeg']:
                    use_png = original_ext == '.png'
                else:
                    use_png = random.choice([True, False])
                
                extension = ".png" if use_png else ".jpeg"
                filename = f"upscaled_{timestamp}_{random_string}{extension}"
                file_path = download_path / filename
                
                if use_png:
                    processed_img.save(file_path, format="PNG")
                else:
                    if processed_img.mode == 'RGBA':
                        rgb_image = Image.new('RGB', processed_img.size, (255, 255, 255))
                        rgb_image.paste(processed_img, mask=processed_img.split()[3])
                        rgb_image.save(file_path, format="JPEG", quality=95)
                    else:
                        processed_img.save(file_path, format="JPEG", quality=95)
                
                saved_files.append(filename)
            
            self.update_status(f"Saved {len(saved_files)} images to Downloads", "success")
            messagebox.showinfo("Success", f"Saved {len(saved_files)} images to:\n{download_path}")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save images: {str(e)}")
    
    def save_image(self):
        """Legacy single image save (kept for compatibility)"""
        if not self.processed_images:
            messagebox.showerror("Error", "No processed image to save!")
            return
        
        self.save_images()
    
    def refresh_app(self):
        """Clear all images and reset the application"""
        self.image_queue = []
        self.processed_images = []
        self.current_index = 0
        
        # Clear canvases
        self.original_canvas.delete("all")
        self.processed_canvas.delete("all")
        
        # Reset buttons
        self.process_btn.config(state='disabled')
        self.save_btn.config(state='disabled')
        
        # Update display
        self.update_counter()
        self.update_status("Refreshed! Ready to upload new images", "info")
    
    def update_status(self, message, status_type="info"):
        colors = {
            "info": "#90EE90",
            "success": "#00FF00",
            "error": "#FF6B6B",
            "warning": "#FFA500"
        }
        self.status_label.config(text=message, fg=colors.get(status_type, "#90EE90"))


def main():
    root = tk.Tk()
    app = ImageUpscalerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
