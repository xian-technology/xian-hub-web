"""Authenticated profile settings page."""

from __future__ import annotations

import reflex as rx

from contracting_hub.components import app_shell, page_error_state, page_loading_state, page_section
from contracting_hub.components.primitives import (
    avatar,
    bound_field,
    link_button,
    message_banner,
    text_area,
)
from contracting_hub.config import get_settings
from contracting_hub.states import PROFILE_AVATAR_UPLOAD_ID, AuthState, ProfileSettingsState
from contracting_hub.utils.meta import PROFILE_SETTINGS_ROUTE

ROUTE = PROFILE_SETTINGS_ROUTE
ON_LOAD = [AuthState.guard_authenticated_route, ProfileSettingsState.load_page]
_SETTINGS = get_settings()

AVATAR_ACCEPT = {
    "image/gif": [".gif"],
    "image/jpeg": [".jpg", ".jpeg"],
    "image/png": [".png"],
    "image/webp": [".webp"],
}


def _profile_field(label: str, name: str, **props: object) -> rx.Component:
    return bound_field(
        ProfileSettingsState, label, name, form="profile", value=f"profile_{name}", **props
    )


def _avatar_panel() -> rx.Component:
    state = ProfileSettingsState
    return page_section(
        rx.el.div(
            avatar(state.avatar_fallback, size="3.6rem"),
            rx.el.div(
                rx.el.h2("Avatar", class_name="hub-subtitle"),
                rx.el.span(state.avatar_status_label, class_name="hub-small hub-muted"),
            ),
            class_name="hub-person",
        ),
        message_banner(state.avatar_success_message, tone="success"),
        message_banner(state.avatar_error_message, tone="error"),
        rx.upload(
            rx.icon("image-up", size=22),
            rx.el.b("Choose an image or drop it here"),
            rx.el.span(state.avatar_upload_help_text, class_name="hub-small hub-muted"),
            id=PROFILE_AVATAR_UPLOAD_ID,
            max_files=1,
            multiple=False,
            max_size=_SETTINGS.avatar_upload_max_bytes,
            accept=AVATAR_ACCEPT,
            on_drop=state.upload_avatar,
            class_name="hub-dropzone",
            border="1.5px dashed var(--hub-color-line-strong)",
            padding="1.5rem 1.2rem",
            custom_attrs={"aria-label": "Upload profile avatar", "data-testid": "avatar-upload"},
        ),
        rx.cond(
            state.has_avatar,
            rx.el.button(
                "Remove avatar",
                type="button",
                class_name="hub-button",
                on_click=state.remove_avatar,
            ),
        ),
    )


def _profile_form() -> rx.Component:
    state = ProfileSettingsState
    return rx.form(
        message_banner(state.profile_success_message, tone="success"),
        message_banner(state.profile_form_error, tone="error"),
        rx.el.div(
            _profile_field(
                "Username",
                "username",
                error=state.profile_username_error,
                helper="Lowercase letters, numbers or underscores.",
                placeholder="alice_validator",
                auto_complete="username",
                required=True,
            ),
            _profile_field(
                "Display name",
                "display_name",
                error=state.profile_display_name_error,
                placeholder="Alice Validator",
                auto_complete="name",
            ),
            class_name="hub-form-grid",
        ),
        _profile_field(
            "Bio",
            "bio",
            error=state.profile_bio_error,
            control=text_area,
            placeholder="Tell developers what you build on Xian.",
            rows="5",
        ),
        rx.el.div(
            _profile_field(
                "Website URL",
                "website_url",
                error=state.profile_website_url_error,
                type="url",
                placeholder="https://example.com",
            ),
            _profile_field(
                "GitHub URL",
                "github_url",
                error=state.profile_github_url_error,
                type="url",
                placeholder="https://github.com/alice",
            ),
            _profile_field(
                "Xian profile URL",
                "xian_profile_url",
                error=state.profile_xian_profile_url_error,
                type="url",
                placeholder="https://xian.org/u/alice",
            ),
            class_name="hub-form-grid",
        ),
        rx.el.div(
            rx.el.button("Save profile", type="submit", class_name="hub-button primary"),
            rx.cond(
                state.current_username,
                link_button("View public profile", "/developers/" + state.current_username.to(str)),
            ),
            class_name="hub-row",
        ),
        on_submit=state.submit_profile,
        class_name="hub-stack",
        style={"--hub-gap": "1.1rem"},
        custom_attrs={"data-testid": "profile-settings-form"},
    )


def index() -> rx.Component:
    """Render the authenticated profile settings page."""
    return app_shell(
        rx.box(
            rx.cond(
                ProfileSettingsState.is_loading,
                page_loading_state(
                    title="Loading profile settings",
                    body="Preparing your editable profile details.",
                    test_id="profile-settings-loading",
                ),
                rx.cond(
                    ProfileSettingsState.has_load_error,
                    page_error_state(
                        title="Profile settings could not be loaded",
                        body=ProfileSettingsState.load_error_message,
                        test_id="profile-settings-error",
                        action=link_button("Try again", PROFILE_SETTINGS_ROUTE),
                    ),
                    rx.el.div(
                        page_section(_profile_form()),
                        _avatar_panel(),
                        class_name="hub-settings",
                    ),
                ),
            ),
            custom_attrs={"data-testid": "profile-settings-page"},
        ),
        page_title="Profile settings",
        page_intro="This is what others see next to the contracts you publish.",
        section="account",
        auth_state=ProfileSettingsState,
    )


__all__ = ["ON_LOAD", "ROUTE", "index"]
