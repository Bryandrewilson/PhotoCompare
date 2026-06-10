import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from PIL import Image, ImageTk, ImageOps
import os
import random


class PhotoRankerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Photo Ranker")

        self.image_paths = []
        self.current_images = []
        self.selected_image_index = None

        # Buttons
        self.load_button = tk.Button(root, text="Load Folder", command=self.load_folder)
        self.load_button.pack()

        self.rank_button = tk.Button(root, text="Show Rankings", command=self.show_rankings)
        self.rank_button.pack()

        self.left_label = tk.Label(root)
        self.left_label.pack(side="left")

        self.right_label = tk.Label(root)
        self.right_label.pack(side="right")

        self.select_left_button = tk.Button(root, text="Select Left", command=lambda: self.select_image(0))
        self.select_left_button.pack(side="left")

        self.select_right_button = tk.Button(root, text="Select Right", command=lambda: self.select_image(1))
        self.select_right_button.pack(side="right")

        self.rename_button = tk.Button(root, text="Rename Images in Folder with Rankings", command=self.rename_images)
        self.rename_button.pack()

        self.how_to_use_button = tk.Button(root, text="How to Use", command=self.show_instructions)
        self.how_to_use_button.pack()

        self.logic_var = tk.StringVar(value="systematic")  # Variable to track selected logic type
        self.systematic_radio = tk.Radiobutton(root, text="Systematic Logic", variable=self.logic_var,
                                               value="systematic")
        self.systematic_radio.pack()

        self.random_radio = tk.Radiobutton(root, text="Random Logic", variable=self.logic_var, value="random")
        self.random_radio.pack()

        self.current_pair_index = 0  # To track which pair of images are being compared
        self.lower_rank_selected = False  # New flag to track if lower-ranked image was selected

    def load_folder(self):
        """Load all image files from a selected folder."""
        folder_path = filedialog.askdirectory()
        if folder_path:
            image_files = []
            for root_dir, dirs, files in os.walk(folder_path):
                for file in files:
                    if file.lower().endswith(('png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff')):
                        image_files.append(os.path.join(root_dir, file))

            self.image_paths = image_files
            print(f"Loaded {len(self.image_paths)} images from {folder_path}.")
            self.show_lowest_ranked_images()

    def load_image(self, file_path):
        """Load an image and handle possible errors."""
        try:
            image = Image.open(file_path)
            image = ImageOps.exif_transpose(image)  # Fix orientation based on EXIF data
            return image
        except Exception as e:
            print(f"Error loading image {file_path}: {e}")
            return None

    def keep_aspect_ratio(self, img, max_size):
        """Resize the image while keeping its aspect ratio."""
        img.thumbnail(max_size, Image.Resampling.LANCZOS)
        return img

    def select_image(self, selected_index):
        """Handle selecting the better image based on selected logic."""
        logic_type = self.logic_var.get()

        if logic_type == "systematic":
            self.select_image_systematic(selected_index)
        elif logic_type == "random":
            self.select_image_random(selected_index)

    def select_image_systematic(self, selected_index):
        """Handle selecting the better image using systematic logic."""
        selected_image = self.current_images[selected_index]
        selected_path = selected_image[1]

        # Get the current rank of the selected image
        selected_image_index = self.image_paths.index(selected_path)

        # Get the rank of the other image
        other_image = self.current_images[1 - selected_index]
        other_image_index = self.image_paths.index(other_image[1])

        if selected_image_index > other_image_index:
            # If the lower-ranked image is picked, move it up by one spot
            self.image_paths.remove(selected_path)
            new_index = other_image_index
            self.image_paths.insert(new_index, selected_path)

            print(f"Image '{selected_path}' was ranked {selected_image_index + 1}, moved to rank {new_index + 1}.")

            # Now compare the image that was bumped down with the image just below it
            self.compare_with_previous_lower_ranked_image(new_index + 1)
        else:
            # If the higher-ranked image is picked, compare the next pair (second worst, third worst)
            print(f"Selected higher-ranked image '{selected_path}'. Moving to next pair.")
            self.current_pair_index += 1
            self.show_lowest_ranked_images()

    def select_image_random(self, selected_index):
        """Handle selecting the better image using random logic."""
        selected_image = self.current_images[selected_index]
        selected_path = selected_image[1]

        # Get the current rank of the selected image
        selected_image_index = self.image_paths.index(selected_path)

        # Get the rank of the other image
        other_image = self.current_images[1 - selected_index]
        other_image_index = self.image_paths.index(other_image[1])

        if selected_image_index > other_image_index:
            # If the lower-ranked image is picked, move it just above the one it beat
            self.image_paths.remove(selected_path)
            new_index = other_image_index  # Move the selected image just above the other one
            self.image_paths.insert(new_index, selected_path)

            print(f"Image '{selected_path}' was ranked {selected_image_index + 1}, moved to rank {new_index + 1}.")

            # Now compare the promoted image with a new random image ranked above it
            self.compare_promoted_image_with_random(new_index)
        else:
            # If the higher-ranked image is picked, load two new random images
            print(f"Selected higher-ranked image '{selected_path}'. Loading new random images.")
            self.show_random_images()

    def compare_promoted_image_with_random(self, promoted_index):
        """Compare the promoted image with a new random image ranked above it."""
        if promoted_index > 0:
            # Get a random image ranked above the promoted image
            random_image_path = random.choice(self.image_paths[:promoted_index])

            left_image_path = self.image_paths[promoted_index]
            right_image_path = random_image_path

            left_image = self.load_image(left_image_path)
            right_image = self.load_image(right_image_path)

            if left_image and right_image:
                max_size = (300, 300)

                left_image_resized = self.keep_aspect_ratio(left_image, max_size)
                right_image_resized = self.keep_aspect_ratio(right_image, max_size)

                left_photo = ImageTk.PhotoImage(left_image_resized)
                left_rank = f"Rank {promoted_index + 1}"
                self.left_label.config(image=left_photo, text=left_rank, compound="top")
                self.left_label.image = left_photo

                right_photo = ImageTk.PhotoImage(right_image_resized)
                right_rank = f"Rank {self.image_paths.index(random_image_path) + 1}"
                self.right_label.config(image=right_photo, text=right_rank, compound="top")
                self.right_label.image = right_photo

                self.current_images = [(left_image, left_image_path), (right_image, right_image_path)]
        else:
            # If the promoted image is at the top, show the lowest-ranked images
            self.show_lowest_ranked_images()

    def show_random_images(self):
        """Show two random images for comparison."""
        random_images = random.sample(self.image_paths, 2)

        left_image_path = random_images[0]
        right_image_path = random_images[1]

        left_image = self.load_image(left_image_path)
        right_image = self.load_image(right_image_path)

        if left_image and right_image:
            max_size = (300, 300)

            left_image_resized = self.keep_aspect_ratio(left_image, max_size)
            right_image_resized = self.keep_aspect_ratio(right_image, max_size)

            left_photo = ImageTk.PhotoImage(left_image_resized)
            left_rank = f"Rank {self.image_paths.index(left_image_path) + 1}"
            self.left_label.config(image=left_photo, text=left_rank, compound="top")
            self.left_label.image = left_photo

            right_photo = ImageTk.PhotoImage(right_image_resized)
            right_rank = f"Rank {self.image_paths.index(right_image_path) + 1}"
            self.right_label.config(image=right_photo, text=right_rank, compound="top")
            self.right_label.image = right_photo

            self.current_images = [(left_image, left_image_path), (right_image, right_image_path)]

    def compare_with_previous_lower_ranked_image(self, bumped_index):
        """Compare the bumped-down image with the one ranked just below it."""
        if bumped_index < len(self.image_paths) - 1:
            lower_image_path = self.image_paths[bumped_index + 1]
            bumped_image_path = self.image_paths[bumped_index]

            left_image = self.load_image(bumped_image_path)
            right_image = self.load_image(lower_image_path)

            if left_image and right_image:
                max_size = (300, 300)

                left_image_resized = self.keep_aspect_ratio(left_image, max_size)
                right_image_resized = self.keep_aspect_ratio(right_image, max_size)

                left_photo = ImageTk.PhotoImage(left_image_resized)
                left_rank = f"Rank {bumped_index + 1}"
                self.left_label.config(image=left_photo, text=left_rank, compound="top")
                self.left_label.image = left_photo

                right_photo = ImageTk.PhotoImage(right_image_resized)
                right_rank = f"Rank {bumped_index + 2}"
                self.right_label.config(image=right_photo, text=right_rank, compound="top")
                self.right_label.image = right_photo

                self.current_images = [(left_image, bumped_image_path), (right_image, lower_image_path)]
        else:
            self.show_lowest_ranked_images()

    def show_lowest_ranked_images(self):
        """Show two lowest-ranked images or subsequent pairs for comparison."""
        if len(self.image_paths) >= 2:
            reversed_image_paths = self.image_paths[::-1]  # Reverse to access lowest-ranked images

            left_image_path = reversed_image_paths[
                self.current_pair_index]  # Lowest-ranked image based on current_pair_index
            right_image_path = reversed_image_paths[self.current_pair_index + 1]  # Next lowest-ranked image

            left_image = self.load_image(left_image_path)
            right_image = self.load_image(right_image_path)

            if left_image and right_image:
                max_size = (300, 300)

                left_image_resized = self.keep_aspect_ratio(left_image, max_size)
                right_image_resized = self.keep_aspect_ratio(right_image, max_size)

                left_photo = ImageTk.PhotoImage(left_image_resized)
                left_rank = f"Rank {len(self.image_paths) - self.current_pair_index}"
                self.left_label.config(image=left_photo, text=left_rank, compound="top")
                self.left_label.image = left_photo

                right_photo = ImageTk.PhotoImage(right_image_resized)
                right_rank = f"Rank {len(self.image_paths) - self.current_pair_index - 1}"
                self.right_label.config(image=right_photo, text=right_rank, compound="top")
                self.right_label.image = right_photo

                self.current_images = [(left_image, left_image_path), (right_image, right_image_path)]

    def show_rankings(self):
        """Show all images and their rankings."""
        for i, path in enumerate(self.image_paths):
            print(f"Rank {i + 1}: {path}")

    def rename_images(self):
        """Rename the images in the folder with their new rankings."""
        folder_path = filedialog.askdirectory()
        if folder_path:
            for i, path in enumerate(self.image_paths):
                new_name = f"{str(i + 1).zfill(3)}_{os.path.basename(path)}"
                new_path = os.path.join(folder_path, new_name)
                os.rename(path, new_path)
            messagebox.showinfo("Success", "Images have been renamed with rankings.")

    def show_instructions(self):
        """Display instructions on how to use the app."""
        instructions = """
        1. Load a folder of images.
        2. Rank the images by selecting the better one.
        3. The ranking is done automatically based on your selections.
        4. You can choose between 'Systematic Logic' and 'Random Logic' for comparison.
        """
        messagebox.showinfo("How to Use", instructions)


if __name__ == "__main__":
    root = tk.Tk()
    app = PhotoRankerApp(root)
    root.mainloop()
