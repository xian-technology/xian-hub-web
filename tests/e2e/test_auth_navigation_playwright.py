from __future__ import annotations

import pytest
from playwright.sync_api import Browser, Page, expect

from contracting_hub.services.login_throttle import MAX_CONNECTION_FAILURES

pytestmark = [pytest.mark.playwright, pytest.mark.timeout(120)]


def test_users_can_register_logout_and_log_back_in(
    page: Page,
    live_server_url: str,
) -> None:
    page.goto(f"{live_server_url}/register")

    register_form = page.locator('[data-testid="register-form"]')
    expect(register_form).to_be_visible()

    register_form.locator('input[name="username"]').fill("eve_builder")
    register_form.locator('input[name="email"]').fill("eve@example.com")
    register_form.locator('input[name="display_name"]').fill("Eve Builder")
    register_form.locator('input[name="password"]').fill("correct horse battery staple")
    register_form.get_by_role("button", name="Create account").click()

    session_navigation = page.locator('[data-testid="session-navigation"]')

    expect(page).to_have_url(f"{live_server_url}/")
    expect(session_navigation).to_contain_text("Eve Builder")
    session_navigation.get_by_role("button", name="Account menu").click()
    expect(page.get_by_role("menu")).to_contain_text("@eve_builder")
    expect(page.get_by_role("menuitem", name="Profile settings")).to_be_visible()
    expect(page.get_by_role("menuitem", name="Admin workspace")).to_have_count(0)

    page.goto(f"{live_server_url}/login")
    expect(page).to_have_url(f"{live_server_url}/")

    session_navigation.get_by_role("button", name="Account menu").click()
    page.get_by_role("menuitem", name="Log out").click()

    expect(page).to_have_url(f"{live_server_url}/")
    expect(session_navigation).to_contain_text("Log in")
    expect(session_navigation).to_contain_text("Create account")

    page.goto(f"{live_server_url}/login")

    login_form = page.locator('[data-testid="login-form"]')
    expect(login_form).to_be_visible()

    login_form.locator('input[name="email"]').fill("eve@example.com")
    login_form.locator('input[name="password"]').fill("correct horse battery staple")
    login_form.get_by_role("button", name="Log in").click()

    expect(page).to_have_url(f"{live_server_url}/")
    expect(session_navigation).to_contain_text("Eve Builder")


def test_a_connection_that_guessed_too_often_must_wait_and_others_can_sign_in(
    page: Page,
    browser: Browser,
    live_server_url: str,
) -> None:
    page.goto(f"{live_server_url}/register")
    register_form = page.locator('[data-testid="register-form"]')
    register_form.locator('input[name="username"]').fill("frank")
    register_form.locator('input[name="email"]').fill("frank@example.com")
    register_form.locator('input[name="password"]').fill("correct horse battery staple")
    register_form.get_by_role("button", name="Create account").click()
    expect(page).to_have_url(f"{live_server_url}/")

    def sign_in(visitor: Page, email: str, password: str) -> None:
        form = visitor.locator('[data-testid="login-form"]')
        form.locator('input[name="email"]').fill(email)
        form.locator('input[name="password"]').fill(password)
        form.get_by_role("button", name="Log in").click()

    guesser = browser.new_context().new_page()
    guesser.goto(f"{live_server_url}/login")
    refusal = guesser.get_by_text("Too many failed sign-ins")
    for guess in range(MAX_CONNECTION_FAILURES):
        expect(refusal).to_have_count(0)
        sign_in(guesser, f"unknown{guess}@example.com", "wrong password")
    sign_in(guesser, "frank@example.com", "correct horse battery staple")
    expect(refusal).to_be_visible()

    visitor = browser.new_context().new_page()
    visitor.goto(f"{live_server_url}/login")
    sign_in(visitor, "frank@example.com", "correct horse battery staple")
    expect(visitor).to_have_url(f"{live_server_url}/")
