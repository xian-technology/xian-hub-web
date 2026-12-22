"""Anonymous login page."""

from __future__ import annotations

import reflex as rx

from contracting_hub.components.auth_form import auth_field, auth_page
from contracting_hub.states import AuthState
from contracting_hub.utils.meta import LOGIN_ROUTE, REGISTER_ROUTE

ROUTE = LOGIN_ROUTE
ON_LOAD = AuthState.load_login_page


def index() -> rx.Component:
    """Render the public login page."""
    return auth_page(
        auth_field(
            form="login",
            label="Email",
            name="email",
            input_type="email",
            autocomplete="email",
            error=AuthState.login_email_error,
        ),
        auth_field(
            form="login",
            label="Password",
            name="password",
            input_type="password",
            autocomplete="current-password",
            error=AuthState.login_password_error,
        ),
        form="login",
        title="Welcome back",
        intro="Log in to star contracts, rate them and edit your developer profile.",
        submit_label="Log in",
        error=AuthState.login_form_error,
        on_submit=AuthState.submit_login,
        switch_prompt="Need an account?",
        switch_label="Create one",
        switch_href=REGISTER_ROUTE,
    )


__all__ = ["ON_LOAD", "ROUTE", "index"]
