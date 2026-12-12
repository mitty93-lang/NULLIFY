# NULLIFY HTTP Header Policy Toolkit v0.1.0 (CY-07-10)

Generate NGINX security-header directives and verify recorded HTTP responses against the same policy. The generator prints directives without changing server files. The checker reads JSON captures without contacting a server.

**Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC** • [NULLIFY](https://github.com/mitty93-lang/NULLIFY)

Requires Python 3.10+. Generate and check using the bundled HTTPS example:

```
python header_tool.py generate example.json --https-server
python header_tool.py check example.json capture.json
python -m unittest -v
```

The generator always includes nosniff, referrer policy and frame policy. Static Content Security Policy, camera/microphone/geolocation denial, and HSTS are explicit options. Use HSTS output only in HTTPS server context; enable include_subdomains only when all subdomains support HTTPS. Use the static CSP option for applications that support the generated same-origin policy. Test the combined deployment configuration with NGINX before reload; [add_header inheritance](https://nginx.org/en/docs/http/ngx_http_headers_module.html) depends on where directives are included.

For a capture, provide response IDs, http/https schemes and ordered header name/value pairs so the checker can detect repeated headers. Names compare case-insensitively; values compare exactly after edge whitespace is trimmed. Capture representative endpoints and status codes to check coverage. Exit 0 is success, 1 is a mismatch, and 2 is invalid input. Generated configuration or JSON goes to stdout; attribution and errors go to stderr.
