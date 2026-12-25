# Read-Only Catalog API

FastAPI runs in the Reflex backend process. Use the backend origin in development
(default `http://127.0.0.1:8000`) or the same origin as the site in single-port
mode. Forward `/api/v1/` to that process. The API needs no node or wallet.
Open `/api/v1/docs` for interactive documentation or `/api/v1/openapi.json`
for schemas.

```bash
hub=http://127.0.0.1:8001
curl -fsSG "$hub/api/v1/packages" --data-urlencode 'query=con_pairs'
curl -fsS "$hub/api/v1/packages/xian-dex"
```

| GET path below `/api/v1/packages` | Result |
| --- | --- |
| Collection root | Latest complete public releases. Filter by `query` and `kind`, page with `limit` (1–100) and `offset`. |
| `/{slug}` | Latest public release, available versions and deployment plan |
| `/{slug}/releases/{version}` | Exact package release, members, requirements and hashes |
| `/{slug}/releases/{version}/contracts/{name}` | Verified UTF-8 source in JSON, including the member version |
| `/{slug}/releases/{version}/archive` | ZIP with original manifest and verified sources |

Latest follows publication order. Public results include deprecated records.
Check statuses at each level and pin a package version before reading source.
A private member hides the entire release. A missing or hidden release, missing
member or unavailable archive returns 404. Damaged stored bytes return 409.
Verify the manifest and member hashes against your pin and run
`xian contract bundle validate contract-bundle.json` in the extracted directory.
