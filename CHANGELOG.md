# Changelog

The headings set the next version, see the
[changelog rules](https://github.com/xian-technology/xian-meta/blob/main/docs/REPO_CONVENTIONS.md#changelog).
Earlier releases are on [GitHub](https://github.com/xian-technology/xian-hub-web/releases).

## Unreleased

## 0.6.0 - 2027-01-01

### Breaking

- Replace the Reflex start command. Back up your existing database and run
  `uv run alembic upgrade head` before starting the new server with
  `uv run uvicorn contracting_hub.app:app --port 8001`. Production deployments
  should set `CONTRACTING_HUB_ENV=production` and forward the `Host` header.

### Added

- The catalog import includes the Reflection Token, marked as a candidate.
- The catalog import includes Xian DAO and Xian Names. The nameservice moves from the
  contract library to Xian Names and keeps its versions, stars and ratings.

### Changed

- The server renders each page. Pages are smaller, work without JavaScript
  and need neither Node.js nor a WebSocket.
- An unknown package, contract or developer answers with HTTP 404, and a filter,
  a tab or a page of a list has its own address.
- Failed sign-ins count per browser instead of per connection.
- The catalog import no longer includes the XSC001 interface checker.

### Fixed

- The source archive includes the database migrations, Alembic configuration
  and example environment file needed to set up or upgrade a site.
- The Python package reports the version of the installed release.
- The sitemap uses the address in `CONTRACTING_HUB_PUBLIC_URL` instead of
  `localhost`. It lists every package and contract, and no longer the sign-in,
  settings and admin pages. Without that address there is no sitemap.
- The links to the API reference open it instead of a "Page not found" page.

## 0.5.0 - 2026-12-28

### Added

- The site has a readable dark mode, an account menu and a workspace for
  administrators.
- An account confirms its email address through a link in a mail, and a
  forgotten password can be reset the same way. Settings: the `SMTP_*`
  variables and `CONTACT_EMAIL_FROM` of the main website, and
  `CONTRACTING_HUB_PUBLIC_URL`.

### Changed

- Only accounts with a confirmed email address can star and rate. Existing
  accounts have to confirm as well; their stars and ratings stay. Run
  `uv run alembic upgrade head` when you update.
- All pages are redesigned around search, packages and the source of a
  contract.
- An account accepts 10 failed sign-ins and a connection 20 within 15 minutes.
  Registrations count towards the 20 of the connection.
- Profile pictures are gone, together with `CONTRACTING_HUB_UPLOADS_DIR` and
  the `CONTRACTING_HUB_AVATAR_*` settings. Files that were uploaded can be
  deleted by hand.

- `CONTRACTING_HUB_ENV` accepts only `development` and `production`. With any
  other spelling, session cookies were not marked as secure.

### Fixed

- Registered users without the administrator role could read draft contracts.
- An open settings page could change the profile after signing out in another
  tab.
- Two downloads of one release have the same checksum.
- An unknown contract version is reported instead of showing the latest one.
- An unusable version number is explained at its field.
- Several database upgrades at the same time no longer fail.
- Pages no longer show the content of the previous one while they load.
