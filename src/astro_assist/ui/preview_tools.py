"""Touch- and mouse-friendly controls for preview enhancement."""

import tkinter as tk
from collections.abc import Callable


class PreviewTools(tk.Frame):
    """Provide zoom and focus-assistance controls."""

    def __init__(
        self,
        parent: tk.Misc,
        settings: dict,
        on_zoom_in: Callable[[], None],
        on_zoom_out: Callable[[], None],
        on_zoom_reset: Callable[[], None],
        on_focus_toggle: Callable[[bool], None],
    ) -> None:
        background = settings.get("background", "#101010")
        foreground = settings.get("foreground", "#FFFFFF")
        accent = settings.get("accent", "#36A3FF")

        super().__init__(
            parent,
            bg=background,
            height=42,
        )

        self.pack_propagate(False)
        self.background = background
        self.foreground = foreground
        self.accent = accent

        self.zoom_label = tk.Label(
            self,
            text="Zoom: 1.00×",
            bg=background,
            fg=foreground,
            font=("Arial", 10, "bold"),
            width=12,
        )
        self.zoom_label.pack(side="left", padx=(8, 4))

        self._create_button(
            "−",
            on_zoom_out,
            width=3,
        )
        self._create_button(
            "+",
            on_zoom_in,
            width=3,
        )
        self._create_button(
            "Reset",
            on_zoom_reset,
            width=7,
        )

        self.focus_variable = tk.BooleanVar(value=False)

        self.focus_checkbox = tk.Checkbutton(
            self,
            text="Focus Peaking",
            variable=self.focus_variable,
            command=lambda: on_focus_toggle(self.focus_variable.get()),
            bg=background,
            fg=foreground,
            activebackground=background,
            activeforeground=foreground,
            selectcolor="#303030",
            font=("Arial", 10, "bold"),
            padx=8,
            pady=3,
        )
        self.focus_checkbox.pack(side="left", padx=(12, 4))

        self.focus_label = tk.Label(
            self,
            text="Focus: --",
            bg=background,
            fg=accent,
            font=("Arial", 9),
            anchor="e",
        )
        self.focus_label.pack(
            side="right",
            fill="x",
            expand=True,
            padx=10,
        )

    def _create_button(
        self,
        text: str,
        command: Callable[[], None],
        width: int,
    ) -> tk.Button:
        """Create a consistently styled preview button."""
        button = tk.Button(
            self,
            text=text,
            command=command,
            bg="#202020",
            fg=self.foreground,
            activebackground=self.accent,
            activeforeground="#FFFFFF",
            relief="flat",
            font=("Arial", 11, "bold"),
            padx=8,
            pady=3,
            width=width,
            takefocus=True,
        )
        button.pack(side="left", padx=3, pady=3)
        return button

    def update_zoom(self, zoom: float) -> None:
        """Display the current zoom factor."""
        self.zoom_label.configure(text=f"Zoom: {zoom:.2f}×")

    def update_focus_score(self, score: float) -> None:
        """Display the relative focus-quality score."""
        self.focus_label.configure(text=f"Focus: {score:.1f}")

    def set_focus_enabled(self, enabled: bool) -> None:
        """Synchronize the checkbox with the preview state."""
        self.focus_variable.set(bool(enabled))
