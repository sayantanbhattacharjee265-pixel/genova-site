"""Constants and helpers shared by the test files."""
import json
import pathlib
from urllib.parse import urlsplit

PROJECT = pathlib.Path(__file__).resolve().parent.parent
PUBLIC = PROJECT / "public"

# path → nav item marked aria-current (None: no item)
PAGES = {
    "index.html": "Home",
    "about.html": "About us",
    "products.html": "Our products",
    "404.html": None,
}

TEST_EMAIL = "desk@example.test"
TEST_ENDPOINT = "https://forms.example.test/f/genova"


def open_page(page, base_url, path):
    response = page.goto(base_url + path, wait_until="networkidle")
    return response


def load_all_images(page):
    """Lazy images only load near the viewport; force them so every one can be checked."""
    page.evaluate("""async () => {
      const imgs = [...document.images];
      imgs.forEach(img => { img.loading = 'eager'; });
      await Promise.all(imgs.map(img => img.complete ? null :
        new Promise(done => { img.onload = img.onerror = done; })));
    }""")


def use_config(page, form_endpoint="", contact_email=TEST_EMAIL):
    """Replace config.js for this page, so both form modes can be tested."""
    body = "window.GENOVA_CONFIG = " + json.dumps(
        {"formEndpoint": form_endpoint, "contactEmail": contact_email}) + ";"
    page.route("**/assets/js/config.js*",
               lambda route: route.fulfill(status=200, content_type="text/javascript", body=body))
    if form_endpoint:
        allow_in_csp(page, form_endpoint)


def allow_in_csp(page, url):
    """Add url's origin to connect-src, as HOSTING-MIGRATION.md tells the owner to do for a form service."""
    parts = urlsplit(url)
    origin = f"{parts.scheme}://{parts.netloc}"

    def handle(route):
        if route.request.resource_type != "document":
            route.fallback()
            return
        response = route.fetch()
        headers = dict(response.headers)
        if "content-security-policy" in headers:
            headers["content-security-policy"] = headers["content-security-policy"].replace(
                "connect-src 'self'", f"connect-src 'self' {origin}")
        route.fulfill(response=response, headers=headers)

    page.route("**/*", handle)


def intercept_posts(page, status=200):
    """Answer every POST in the browser so no real enquiry is ever sent. Returns the captured posts."""
    posts = []

    def handle(route):
        request = route.request
        if request.method != "POST":
            route.fallback()
            return
        posts.append({"url": request.url, "headers": request.headers, "body": request.post_data or ""})
        route.fulfill(status=status, content_type="application/json", body='{"ok": %s}' % (
            "true" if status < 400 else "false"))

    page.route("**/*", handle)
    return posts


def fill_valid(form):
    form.locator('[name="name"]').fill("Test Buyer")
    form.locator('[name="company"]').fill("Test Co")
    form.locator('[name="email"]').fill("buyer@example.test")
    details = form.locator('[name="details"]')
    if details.count():
        details.fill("Product: test\nAutomated test, please ignore.")


def prepare_form_mode(page, mode, status=200):
    """Call before loading the page. mode: "netlify" (formEndpoint empty) or "endpoint"."""
    use_config(page, form_endpoint="" if mode == "netlify" else TEST_ENDPOINT)
    return intercept_posts(page, status=status)


def check_submission(page, form, mode, posts, base_url, form_name):
    """A valid submit was sent the right way, shows success and clears the form."""
    status = form.locator(".form__status")
    status.filter(has_text="Thank you").wait_for()
    assert "is-success" in status.get_attribute("class")
    assert len(posts) == 1, posts
    post = posts[0]
    if mode == "netlify":
        assert post["url"] == base_url, post["url"]
        assert "application/x-www-form-urlencoded" in post["headers"]["content-type"]
        assert f"form-name={form_name}" in post["body"]
        assert "email=buyer%40example.test" in post["body"]
    else:
        assert post["url"] == TEST_ENDPOINT
        assert post["headers"]["accept"] == "application/json"
        assert "multipart/form-data" in post["headers"]["content-type"]
        assert f'name="form-name"\r\n\r\n{form_name}' in post["body"]
        assert "buyer@example.test" in post["body"]
    assert form.locator('[name="email"]').input_value() == ""


def check_failure(form):
    status = form.locator(".form__status")
    status.filter(has_text="could not be sent").wait_for()
    assert "is-error" in status.get_attribute("class")
    assert TEST_EMAIL in status.inner_text()


def check_validation(form):
    """Empty submit flags every required field; a bad email gets its own message."""
    form.locator('[type="submit"]').click()
    for field in form.locator("[required]").all():
        assert field.get_attribute("aria-invalid") == "true"
        message = field.locator("xpath=following-sibling::p[contains(@class,'field__error')]")
        assert message.inner_text().strip() == "Please fill in this field."
    email = form.locator('[name="email"]')
    email.fill("not-an-email")
    form.locator('[type="submit"]').click()
    assert email.get_attribute("aria-invalid") == "true"
    assert "valid email" in email.locator(
        "xpath=following-sibling::p[contains(@class,'field__error')]").inner_text()
    email.fill("buyer@example.test")
    form.locator('[type="submit"]').click()
    assert email.get_attribute("aria-invalid") == "false"
