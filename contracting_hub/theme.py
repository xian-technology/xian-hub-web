"""Radix theme and stylesheet registration. Design tokens live in assets/hub.css."""

import reflex as rx

APP_STYLESHEETS = ["/hub.css"]

# A neutral accent keeps Radix widgets in ink; hub.css adds the seal red where it means something.
APP_THEME = rx.theme(
    accent_color="gray",
    gray_color="gray",
    radius="large",
    has_background=False,
)

__all__ = ["APP_STYLESHEETS", "APP_THEME"]
