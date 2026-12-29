"""Shared dropdown styling with a DPI-aware, font-independent chevron."""
import tkinter as tk
import customtkinter as ctk
from customtkinter.windows.widgets.core_rendering import DrawEngine
import theme


class _ChevronEngine(DrawEngine):
    def draw_dropdown_arrow(self, x_position, y_position, size):
        # CTk passes scaled coordinates. Keep the chevron small and its stroke
        # light at every DPI; do not depend on the shapes font's arrow glyph.
        scale = size / (self._logical_height / 3)
        half_width, half_height = 4.5 * scale, 2.25 * scale
        created = not self._canvas.find_withtag('dropdown_arrow')
        if created:
            self._canvas.create_line(0, 0, 0, 0, tags='dropdown_arrow',
                                     capstyle=tk.ROUND, joinstyle=tk.ROUND)
        self._canvas.coords('dropdown_arrow',
                            x_position-half_width, y_position-half_height,
                            x_position, y_position+half_height,
                            x_position+half_width, y_position-half_height)
        self._canvas.itemconfigure('dropdown_arrow', width=1.5 * scale)
        self._canvas.tag_raise('dropdown_arrow')
        return created


class SmoothButton(ctk.CTkButton):
    """CTkButton without the jarring 100ms leave-then-enter click flicker."""
    def _on_release(self, event=None):
        if self._mouse_inside and self._state != tk.DISABLED:
            if self._command is not None:
                self._command()


class ChevronOptionMenu(ctk.CTkOptionMenu):
    def __init__(self, master, **kwargs):
        t = theme.current()
        kwargs.setdefault('corner_radius', 10)
        kwargs.setdefault('font', ('Microsoft YaHei UI', 13))
        kwargs.setdefault('dropdown_font', ('Microsoft YaHei UI', 12))
        kwargs.setdefault('fg_color', t['panel'])
        kwargs.setdefault('text_color', t['fg'])
        kwargs.setdefault('dropdown_fg_color', t['bg'])
        kwargs.setdefault('dropdown_hover_color', t['dropdown_hover'])
        kwargs.setdefault('dropdown_text_color', t['fg'])
        # A continuous surface instead of a darker square behind the arrow.
        kwargs['button_color'] = kwargs.get('fg_color', t['panel'])
        kwargs['button_hover_color'] = t['dropdown_hover']
        super().__init__(master, **kwargs)

    def _draw(self, no_color_updates=False):
        if not isinstance(self._draw_engine, _ChevronEngine):
            self._draw_engine = _ChevronEngine(self._canvas)
        self._draw_engine._logical_height = self._current_height
        super()._draw(no_color_updates)
