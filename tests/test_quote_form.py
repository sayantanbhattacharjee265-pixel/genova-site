"""The home page "Rapid Quote Inquiry" card. Submissions never leave the browser."""
import pytest

from helpers import (check_failure, check_submission, check_validation, fill_valid, open_page,
                     prepare_form_mode)

FORM = 'form[name="quote"]'


def test_validation(page, base_url):
    open_page(page, base_url, "index.html")
    form = page.locator(FORM)
    form.scroll_into_view_if_needed()
    check_validation(form)


@pytest.mark.parametrize("mode", ["netlify", "endpoint"])
def test_valid_submit_shows_success(page, base_url, mode):
    posts = prepare_form_mode(page, mode)
    open_page(page, base_url, "index.html")
    form = page.locator(FORM)
    fill_valid(form)
    form.locator('[type="submit"]').click()
    check_submission(page, form, mode, posts, base_url, "quote")


@pytest.mark.parametrize("mode", ["netlify", "endpoint"])
def test_server_error_shows_contact_email(page, base_url, mode):
    prepare_form_mode(page, mode, status=500)
    open_page(page, base_url, "index.html")
    form = page.locator(FORM)
    fill_valid(form)
    form.locator('[type="submit"]').click()
    check_failure(form)
