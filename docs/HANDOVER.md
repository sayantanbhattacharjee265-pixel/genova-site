# Genova website: handover

For Genova Pvt. Ltd. This is the one page to keep. It says what you receive, which accounts you must own, the steps to move the site to **www.genovaltd.com**, what protects the site, and what is not included.

---

## 1. What you receive

| Item | Where |
|---|---|
| The website: Home, About us, Our products, plus a not-found page | Now https://genovaltd.netlify.app, soon https://www.genovaltd.com |
| Source code and full change history | GitHub repository `genova-site` |
| Hosting and enquiry forms | Netlify site (publishes the `public/` folder) |
| Brand files: logo, colour system, typography | Delivered separately (private files) |
| Original page designs | Delivered separately (private PDFs) |
| How to change text, photos and products | `docs/CONTENT-GUIDE.md` |
| Design rules, and why each design decision was made | `docs/DESIGN.md`, `docs/DECISIONS.md` |
| Hosting, and how to leave Netlify later | `docs/HOSTING-MIGRATION.md` |
| Facts still to confirm | Content checklist, delivered separately (private) |

## 2. Accounts: Genova must own every one

The business owns each account and the developer gets collaborator access. Use invites and transfers. **Never send passwords by chat or email.** Turn on two-step login (2FA) on every account.

| Service | Used for | Action | Done |
|---|---|---|---|
| GoDaddy | The domain genovaltd.com and its DNS | Confirm it is in Genova's account. Turn on auto-renew and Domain Lock. Note the renewal date. | |
| Netlify | Hosting and form submissions | Transfer the site to Genova's Netlify team, or invite Genova as Owner | |
| GitHub | Code (`genova-site`) and brand files (`Genova-pvt-ltd`) | Transfer both repositories to Genova's GitHub account, or add Genova as admin | |
| Email inbox for enquiries | Receives Netlify form notifications | Choose the address (ideally `info@genovaltd.com`, see step 3.4) | |
| Google Search Console | Lets Google find the site; reports problems | Create it after launch (step 3.6) | |
| Google Business Profile | Shows the factory on Google Maps and in search | Optional, strongly recommended for a manufacturer | |

## 3. Moving to www.genovaltd.com

Do these steps in order.

### 3.1 Before you switch
- [ ] Every line of the content checklist is answered: product names, materials and claims.
- [ ] Company details are on the site: address, phone or WhatsApp, email. Also put the email in `contactEmail` in `public/assets/js/config.js`. Visitors see it if a form fails to send.
- [ ] A **privacy notice** page exists. The forms collect names and emails, and India's DPDP Act 2023 expects you to say what you collect, why, and whom to contact. The page needs the company address and email first.
- [ ] Confirm permission for any third-party logos shown in product photos, or remove those photos.
- [ ] Netlify → *Forms → Form notifications* sends email to Genova's inbox. One test enquiry has arrived (check spam the first time).

### 3.2 Netlify
1. *Domain management → Add a domain* → `www.genovaltd.com`, and set it as the **primary domain**. Netlify then redirects `genovaltd.com` and `genovaltd.netlify.app` to it.

### 3.3 GoDaddy DNS (*My Products → genovaltd.com → DNS*)
The domain currently points at GoDaddy's parking page (A records `15.197.148.33` and `3.33.130.190`).
1. Delete the parked **A** record(s) for `@`. Under *Forwarding*, remove any domain forwarding.
2. Add **A** `@` → `75.2.60.5`. Use the value Netlify shows if it differs.
3. Add or edit **CNAME** `www` → `genovaltd.netlify.app`.
4. Keep the nameservers (`ns31/ns32.domaincontrol.com`) as they are.
5. Wait from a few minutes to a few hours. Netlify issues the free HTTPS certificate by itself.

### 3.4 Email on the domain (protects the name)
The domain has no email yet, so anyone can send mail that pretends to come from `@genovaltd.com`. Choose one:
- **No email on the domain yet:** add **TXT** `@` → `v=spf1 -all` and **TXT** `_dmarc` → `v=DMARC1; p=reject;`. These say "no one sends mail as genovaltd.com".
- **Set up email** (Google Workspace, Zoho Mail or GoDaddy email): add the provider's MX, SPF and DKIM records instead. Then add **TXT** `_dmarc` → `v=DMARC1; p=none; rua=mailto:<your address>` and change it to `p=quarantine` after a few weeks.

### 3.5 Check that it works
- [ ] `https://www.genovaltd.com` loads with the padlock. `http://`, `genovaltd.com` and `genovaltd.netlify.app` all end up there.
- [ ] Run `BASE_URL=https://www.genovaltd.com/ tools/check.sh --live`. All tests must pass.
- [ ] Send one real enquiry from the pop-up and one from the home page quote card. Both arrive.
- [ ] https://securityheaders.com shows grade **A**, and https://pagespeed.web.dev scores well on mobile.

### 3.6 Get found
- [ ] Google Search Console → add the *Domain* property. Verify it with the TXT record it gives you (add it in GoDaddy DNS). Submit `https://www.genovaltd.com/sitemap.xml`.
- [ ] Bing Webmaster Tools can import the site from Search Console.
- [ ] Put the new address on business cards, email signatures, WhatsApp Business and marketplace listings.

## 4. Security: what protects the site

| Protection | Status |
|---|---|
| HTTPS everywhere, and browsers remember it (HSTS, preload) | On (Netlify) |
| Content-Security-Policy: no script, style or font from any other website can load | On. On Netlify it also allows inline code, for the "Powered by Netlify" badge the free plan adds. Paid Netlify plans, and the `deploy/` configs for your own host, use the strict version. |
| Cannot be framed by other sites (clickjacking), no MIME sniffing, strict referrer, camera/mic/location off, cross-origin isolation | On |
| No database, no login, no admin panel, no plugins | Very little that can be attacked |
| No third-party scripts, trackers, cookies or web fonts | Nothing to leak, and no cookie banner needed |
| Form spam | Hidden honeypot field plus Netlify's spam filter. If spam grows, turn on reCAPTCHA in Netlify, and add Google to the CSP. |
| Automated checks | `tools/check.sh` runs about 150 tests, including the CSP, in Chrome and Safari (desktop and phone) |
| Still to do (owner) | 2FA on all accounts, Domain Lock and auto-renew, email records (3.4), privacy notice |

## 5. Keeping it running

- **Changes:** follow `docs/CONTENT-GUIDE.md`. Every push to GitHub redeploys within seconds.
- **Free-plan limits (Netlify):** 100 form submissions a month and 100 GB of traffic. Upgrade if you get near them.
- **Keep your leads:** every few months, Netlify → *Forms* → *Download as CSV*.
- **Backups:** GitHub holds every version of the site. Also keep the original photos somewhere safe.
- **Twice a year:** run `tools/check.sh`, check the domain renewal date, and re-check https://securityheaders.com.

## 6. Not included in this project

These items are recorded for later (see `docs/DECISIONS.md`). Each one is a new piece of work:
- A product detail page for each bag
- Shopping features for individual buyers: enlarged photos, "I want this" lists (D-33)
- Online payment or ordering
- Visitor analytics. A privacy-friendly option such as Plausible or GoatCounter needs a CSP change.
- Other languages
