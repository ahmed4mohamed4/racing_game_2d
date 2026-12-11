"""Load game images."""

from pathlib import Path

import pygame


# This class stores loaded images.
class AssetManager:
    # This makes an empty image store.
    def __init__(self):
        self.images = {}

    # This loads an image or returns a saved image.
    def load_image(self, path):
        if path not in self.images:
            image_path = Path(path)
            if not image_path.is_file():
                raise FileNotFoundError(f"Image file not found: {image_path}")
            try:
                self.images[path] = pygame.image.load(str(image_path)).convert_alpha()
            except pygame.error as error:
                raise RuntimeError(f"Could not load image: {image_path}: {error}") from error
        return self.images[path]
