# Security Implementation

This document summarizes the current security measures in the Big Mac Index API and notes where the current implementation is intentionally simple.

## Security Features

### 1. Input validation

- ISO codes must be exactly 3 alphabetic characters
- Search terms are length-limited and regex-validated
- Trend window values are restricted to a safe range
- Errors are returned with sanitized client-facing messages

### 2. Rate limiting

- Global default: `100/minute`
- Endpoint-specific limits include:
  - `/`: `10/minute`
  - `/country/{iso}`: `30/minute`
  - `/history/{iso}`: `20/minute`
  - `/search`: `20/minute`
  - `/reload`: `2/minute`

### 3. CORS

- Current allowed origins:
  - `http://localhost:3000`
  - `http://127.0.0.1:3000`
- Methods are limited to `GET`
- Credentials are disabled

This is suitable for local development, but a deployed frontend would need its production origin added explicitly.

### 4. Security headers

The API adds these response headers:

```text
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
X-XSS-Protection: 1; mode=block
Strict-Transport-Security: max-age=31536000
```

### 5. Trusted hosts

The current code uses:

```python
allowed_hosts=["*"]
```

That means host headers are not currently restricted. For a stricter deployment, this should be changed to explicit domains such as:

```python
allowed_hosts=["bigmac-api.onrender.com", "yourdomain.com"]
```

### 6. Thread safety

- A global `threading.Lock()` protects dataframe access
- This reduces the risk of concurrent mutation issues during reads and reloads

### 7. Logging and error handling

- Request handling and failures are logged
- Internal stack traces are not intentionally exposed to API clients
- Security-relevant events such as rate-limit hits are logged

## Current Deployment Notes

This project now has both:
- local development usage
- a hosted deployment at `https://bigmac-api.onrender.com`

Important implications:
- The hosted deployment is publicly reachable through its Render URL
- The hosted deployment depends on Render availability
- If the hosted service is sleeping, restarting, or unavailable, the public API may be slow or temporarily fail
- A local server can still be run independently

## Recommended Improvements For Production

### 1. Restrict trusted hosts

Replace the permissive trusted-host configuration with explicit domains.

### 2. Expand CORS carefully

If you add a frontend, whitelist only the real frontend origins instead of using broad wildcards.

### 3. Protect operational endpoints

The `/reload` endpoint is rate-limited, but it is still publicly callable. If this app remains deployed publicly, consider restricting or removing that endpoint.

### 4. Move configurable values to environment variables

Good candidates include:
- allowed hosts
- allowed origins
- rate-limit settings
- log level

### 5. Review logging hygiene

Avoid logging anything sensitive if authentication or user-submitted secrets are ever added later.

## Local Security Testing

Examples:

```bash
# Rate limiting
for i in {1..50}; do curl http://127.0.0.1:8000/country/USA; done

# Invalid ISO
curl "http://127.0.0.1:8000/country/INVALID"

# Invalid search input
curl "http://127.0.0.1:8000/search?term=../../etc/passwd"

# CORS behavior
curl -H "Origin: http://evil.com" http://127.0.0.1:8000/
```

If you later lock down trusted hosts, you can also test host-header rejection:

```bash
curl -H "Host: evil.com" http://127.0.0.1:8000/
```

## Vulnerability Disclosure

If you discover a security issue:

1. Do not open a public issue with exploit details.
2. Report it privately to the project owner.
3. Coordinate disclosure after a fix is available.

## References

- [OWASP API Security Top 10](https://owasp.org/www-project-api-security/)
- [FastAPI Security](https://fastapi.tiangolo.com/tutorial/security/)
- [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework)
