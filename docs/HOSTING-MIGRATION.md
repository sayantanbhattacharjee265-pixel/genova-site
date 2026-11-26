# Hosting: Netlify now, your own hosting later

The site is plain files. Any web host can serve it. The only host-specific parts are the forms and the server config, and both are already prepared for a move.

**One rule for every host:** serve the site from the **domain root** (`https://www.genovaltd.com/`), never a subfolder like `/genova/`. The 404 page uses root paths (`/assets/…`) so it works at any broken URL; in a subfolder it would lose its styles.

---

## A. Now: Netlify

### 1. Create the site
1. Push this folder to a **private** GitHub repo (`genova-site`). GitHub Desktop: *File → Add Local Repository →* pick `genova-site` → *Publish repository* → tick **Keep this code private**.
2. Log in at [app.netlify.com](https://app.netlify.com) → *Add new site → Import an existing project → GitHub* → choose `genova-site`.
3. Netlify reads `netlify.toml`: publish directory `public`, no build command. Click **Deploy**.
4. Every later commit you push redeploys the site automatically.

No GitHub? *Add new site → Deploy manually* and drag in the `public` folder. You then repeat the drag after every change.

### 2. Turn on form emails
Both forms (the pop-up `enquiry` and the home page `quote`) are detected automatically on the first deploy.

1. *Site configuration → Forms*: confirm **enquiry** and **quote** are listed. If form detection is off, click **Enable form detection** and redeploy.
2. *Forms → Form notifications → Add notification → Email notification* → event *New form submission*, form *Any form*, your address.
3. Send one test enquiry from the live site and check it arrives (also under *Forms* in Netlify, and in spam the first time).

The free plan includes 100 submissions a month.

### 3. Connect genovaltd.com
1. *Domain management → Add a domain* → `www.genovaltd.com`. Make it the **primary domain**; Netlify redirects `genovaltd.com` to it.
2. At your domain registrar, change the DNS as Netlify shows you. Usually:
   - `www` → **CNAME** → `<your-site>.netlify.app`
   - `@` (bare domain) → **A** → `75.2.60.5` (check the value Netlify shows)
3. Wait for DNS (minutes to a few hours). Netlify then issues the free HTTPS certificate on its own.

Forms keep working unchanged. It is only a DNS change.

### 4. Check it
```
BASE_URL=https://www.genovaltd.com/ tools/check.sh --live
```
This runs the browser tests against the live site, including the real 404 page. Form submissions are always intercepted by the tests, so no fake leads are sent.

---

## B. Later: leaving Netlify

Do the steps in this order so no enquiry is lost.

1. **Export old submissions.** Netlify → *Forms* → each form → *Download as CSV*.
2. **Create a new form endpoint** at [Formspree](https://formspree.io) or [Web3Forms](https://web3forms.com). One endpoint can take both forms; the hidden `form-name` field (`enquiry` or `quote`) tells you which one was used. Set its notification email.
3. **Paste the endpoint URL** into `formEndpoint` in `public/assets/js/config.js`, e.g. `formEndpoint: 'https://formspree.io/f/abcdwxyz'`.
4. **Rebuild and check:** `tools/check.sh` (runs `python3 build.py`, the design audit and all tests).
5. **Commit** the change.
6. **Upload the contents of `public/`** (not the folder itself) to the host's web root, usually `public_html/` or `/var/www/…`. `index.html` must sit directly in the web root.
7. **Add the server config** from `deploy/`:
   - **Apache / cPanel / Hostinger:** upload `deploy/apache.htaccess` into the web root and rename it to `.htaccess`. Once HTTPS works, un-comment the *HTTPS and www* block and the `Strict-Transport-Security` line.
   - **nginx:** adapt `deploy/nginx.conf.example` (web root and certificate paths).
   These give the same 404 page, caching and security headers as on Netlify.
8. **Point DNS** at the new host (the A/CNAME records your host gives you), then remove the Netlify records.
9. **Test the live site:** `BASE_URL=https://www.genovaltd.com/ tools/check.sh --live`, then send one real enquiry yourself.
10. Delete the Netlify site only after a real enquiry has arrived through the new endpoint.

---

## Caching (why updates show up)

| Files | Cached for | Why it is safe |
|---|---|---|
| HTML, `sitemap.xml`, `robots.txt` | revalidated on every visit | new pages show up immediately |
| CSS, JS | 1 year | `build.py` adds a `?v=` content hash, so a changed file gets a new URL |
| Fonts | 1 year | never change |
| Images | 1 week | no `?v=` hash; a replaced photo reaches everyone within a week. To show it at once, upload it under a new file name |

This only works if `python3 build.py` runs after **every** CSS or JS edit. `tools/check.sh` does that, and `tests/test_structure.py` fails if you forget.
