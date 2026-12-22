"""Anonymous registration page."""

from __future__ import annotations

import reflex as rx

from contracting_hub.components.auth_form import auth_field, auth_page
from contracting_hub.states import AuthState
from contracting_hub.utils.meta import LOGIN_ROUTE, REGISTER_ROUTE

ROUTE = REGISTER_ROUTE
ON_LOAD = AuthState.load_registration_page


def index() -> rx.Component:
    """Render the public registration page."""
    return auth_page(
        auth_field(
            form="register",
            label="Username",
            name="username",
            autocomplete="username",
            error=AuthState.register_username_error,
            helper="Lowercase letters, numbers or underscores. This is your public name.",
        ),
        auth_field(
            form="register",
            label="Email",
            name="email",
            input_type="email",
            autocomplete="email",
            error=AuthState.register_email_error,
        ),
        auth_field(
            form="register",
            label="Display name (optional)",
            name="display_name",
            autocomplete="name",
            required=False,
        ),
        auth_field(
            form="register",
            label="Password",
            name="password",
            input_type="password",
            autocomplete="new-password",
            error=AuthState.register_password_error,
            helper="At least 8 characters.",
        ),
        form="register",
        title="Create your account",
        intro="Star and rate contracts, and get a public developer profile.",
        submit_label="Create account",
        error=AuthState.register_form_error,
        on_submit=AuthState.submit_registration,
        switch_prompt="Already registered?",
        switch_label="Log in",
        switch_href=LOGIN_ROUTE,
    )


__all__ = ["ON_LOAD", "ROUTE", "index"]
