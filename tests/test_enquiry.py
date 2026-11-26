"""The "Start an enquiry" pop-up: opening, pre-fill, closing, validation and submission.
Submissions are always answered inside the browser (page.route), so no real lead is sent."""
import re

import pytest
from playwright.sync_api import expect

from helpers import (PAGES, check_failure, check_submission, check_validation, fill_valid, open_page,
                     prepare_form_mode)

DIALOG = "#enquiry-dialog"


def is_open(page):
    return page.evaluate(f"document.querySelector('{DIALOG}').open")


@pytest.mark.parametrize("path", PAGES)
def test_every_trigger_opens_the_popup(page, base_url, path):
    open_page(page, base_url, path)
    triggers = page.locator("[data-enquiry]")
    clicked = 0
    for i in range(triggers.count()):
        trigger = triggers.nth(i)
        toggle = page.locator(".site-nav__toggle")
        in_menu = trigger.evaluate("el => !!el.closest('#site-menu')")
        if not trigger.is_visible() and in_menu and toggle.is_visible():
            toggle.click()  # phone: the header links live in the mobile menu
        if not trigger.is_visible():
            continue  # a duplicate of a visible trigger (desktop vs mobile header)
        topic = trigger.get_attribute("data-enquiry")
        page.locator(f"{DIALOG} textarea[name=details]").evaluate("t => t.value = ''")
        trigger.scroll_into_view_if_needed()
        trigger.click()
        assert is_open(page), f"trigger {i} ({topic!r}) did not open the pop-up"
        details = page.locator(f"{DIALOG} textarea[name=details]").input_value()
        if topic:
            assert details == f"Product: {topic}\n"
        else:
            assert details == ""
        page.locator(f"{DIALOG} [data-close]").click()
        assert not is_open(page)
        clicked += 1
    assert clicked > 0


@pytest.mark.parametrize("path", ["index.html", "products.html"])
def test_hash_opens_popup_on_load(page, base_url, path):
    open_page(page, base_url, path + "#enquire")
    assert is_open(page)
    assert page.evaluate("document.activeElement.id") == "enq-name"


@pytest.mark.parametrize("close_with", ["escape", "button"])
def test_close_returns_focus(page, base_url, close_with):
    open_page(page, base_url, "products.html")
    trigger = page.locator('[data-enquiry="Cow Dung"]').first
    trigger.focus()
    page.keyboard.press("Enter")
    assert is_open(page)
    assert "is-locked" in page.locator("body").get_attribute("class")
    if close_with == "escape":
        page.keyboard.press("Escape")
    else:
        page.locator(f"{DIALOG} [data-close]").click()
    assert not is_open(page)
    expect(page.locator("body")).not_to_have_class(re.compile("is-locked"))
    expect(trigger).to_be_focused()


def test_validation(page, base_url):
    open_page(page, base_url, "about.html#enquire")
    check_validation(page.locator(f"{DIALOG} form"))


@pytest.mark.parametrize("mode", ["netlify", "endpoint"])
def test_valid_submit_shows_success(page, base_url, mode):
    posts = prepare_form_mode(page, mode)
    open_page(page, base_url, "about.html#enquire")
    form = page.locator(f"{DIALOG} form")
    fill_valid(form)
    form.locator('[type="submit"]').click()
    check_submission(page, form, mode, posts, base_url, "enquiry")


@pytest.mark.parametrize("mode", ["netlify", "endpoint"])
def test_server_error_shows_contact_email(page, base_url, mode):
    prepare_form_mode(page, mode, status=500)
    open_page(page, base_url, "about.html#enquire")
    form = page.locator(f"{DIALOG} form")
    fill_valid(form)
    form.locator('[type="submit"]').click()
    check_failure(form)
