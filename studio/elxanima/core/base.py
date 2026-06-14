"""ElxScene - base scene class. Sets the house background and defaults."""

from manim import Scene

from . import style


class ElxScene(Scene):
    def setup(self):
        self.camera.background_color = style.ELXANIMA_BG
