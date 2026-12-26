# Changelog

The headings set the next version, see the
[changelog rules](https://github.com/xian-technology/xian-meta/blob/main/docs/REPO_CONVENTIONS.md#changelog).
Earlier releases are on [GitHub](https://github.com/xian-technology/xian-hub-web/releases).

## Unreleased

### Added

- The site has a readable dark mode, an account menu and a workspace for
  administrators.

### Changed

- All pages are redesigned around search, packages and the source of a
  contract.
- An account accepts 10 failed sign-ins and a connection 20 within 15 minutes.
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
- Pages no longer show the content of the previous one while they load.
