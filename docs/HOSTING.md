# Hosting

How to serve Xian Hub in production, and why a plain static host is not enough.

## Serving the App

To generate static frontend files (routing and backend configuration are
required separately):

```bash
uv run reflex export --no-zip
```

For supported production hosting, run the frontend and backend together behind
an HTTPS reverse proxy with WebSocket forwarding:

```bash
uv run reflex run --env prod --single-port --frontend-port 8001 --backend-port 8001
```

The app's production adapter serves declared dynamic package, contract, developer and
admin page documents with HTTP 200. It uses the existing page registry and
canonical identifier rules; it does not rewrite response bodies or change
authorization. Unknown routes/assets retain their error status, non-read methods
retain their method handling, and JSON requests are not promoted to documents.
HTTP 200 identifies a declared page route, not the existence of its database
resource: an unknown contract slug or username still loads the client shell,
which displays the application's not-found view.
Absent or wildcard `Accept` permits HTML; a more specific HTML refusal wins.
Responses vary on `Accept`, preserving existing cache variation.

An export is a build artifact, not a complete hosting configuration. Reflex's
plain static-file frontend server returns HTTP 404 for dynamic page paths even
when the browser router renders them. If hosting exports separately, configure
HTML document fallback only for the declared app routes, keep missing assets and
unknown routes as errors, and connect the deployed backend/WebSocket endpoint.
Use the single-port command above when that routing policy is not supplied by
your host; a blanket fallback returning HTTP 200 for every path is unsuitable.

## Storage

SQLite is the default and is sufficient for the expected hub workload: small
curated release data, catalog search, admin curation, and ratings. Production
deployments should put the SQLite database on persistent storage and back it
up. Move to Postgres only if the hub needs multi-writer operational scale,
external BI access, or stronger managed database operations than a
single-server SQLite deployment provides.

## Sign-In Limits

Within 15 minutes an account accepts 10 failed sign-ins and a connection 20; after that
the hub refuses without checking the password. The counters live in the backend process,
so a restart clears them and several backend processes count separately. Anyone who knows
an email address can use up its attempts; open sessions stay signed in. Add a per-address
limit in the reverse proxy.
