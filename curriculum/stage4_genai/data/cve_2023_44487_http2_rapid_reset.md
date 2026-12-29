# CVE-2023-44487 — HTTP/2 Rapid Reset

**CVSS:** 7.5 | **Severity:** High | **Disclosed:** 2023-10-10

## Summary
HTTP/2 Rapid Reset is a denial-of-service vulnerability inherent in the HTTP/2 protocol specification. An attacker opens a large number of HTTP/2 streams and immediately sends RST_STREAM frames to cancel each one. The server allocates resources to begin processing each stream before the cancellation arrives, but the client-side cost of sending a reset is negligible. This asymmetry allows a single client to overwhelm a server, producing DDoS attacks that peaked above 398 million requests per second in the wild (Google, August 2023).

## Affected Products
- Nginx (prior to 1.25.3)
- Apache HTTP Server with mod_http2 (prior to 2.4.58, which fixes the related CVE-2023-45802) and the nghttp2 library (prior to 1.57.0)
- Microsoft IIS with HTTP/2 enabled
- Envoy Proxy (prior to 1.27.1 / 1.26.5 / 1.25.10)
- Go `net/http` (prior to Go 1.20.10 / 1.21.3) and `golang.org/x/net/http2` (prior to 0.17.0)
- Node.js (prior to 18.18.2 / 20.8.1)
- Cloud load balancers and CDNs that terminate HTTP/2 (AWS, Cloudflare and Google mitigated the attack on their side)

## Attack Vector
The attacker establishes a single TCP connection with HTTP/2 negotiated via ALPN. It then sends HEADERS frames to open streams in rapid succession, immediately followed by RST_STREAM frames for each. Because the server begins request processing (header parsing, routing, backend dispatch) before processing the reset, the server's work vastly exceeds the client's. The attacker does not need to wait for responses, enabling millions of pseudo-requests per second from a small number of connections.

## Detection
- Monitor for an abnormal ratio of RST_STREAM frames to completed HTTP/2 responses
- Alert on sudden spikes in HTTP/2 stream creation rates per connection
- Web server access logs may show a surge of incomplete requests, logged by Nginx as status 499 (client closed the request)
- Network sensors: high volume of HTTP/2 frames on a single connection with minimal data transfer

## Remediation
- **Patch:** Update to Nginx 1.25.3+, Apache 2.4.58+, Go 1.20.10+ / 1.21.3+, Node.js 18.18.2+ / 20.8.1+, or Envoy 1.27.1+
- **Workaround:** In Nginx, keep `http2_max_concurrent_streams` (128) and `keepalive_requests` (1000) at their defaults and add `limit_conn` and `limit_req`; elsewhere, limit stream resets per connection or disable HTTP/2

## MITRE ATT&CK
- T1499.002 — Endpoint Denial of Service: Service Exhaustion Flood

## References
- [CVE-2023-44487 (nvd.nist.gov)](https://nvd.nist.gov/vuln/detail/CVE-2023-44487)
- [http2-rapid-reset-vulnerability-cve-2023-44487 (cisa.gov)](https://www.cisa.gov/news-events/alerts/2023/10/10/http2-rapid-reset-vulnerability-cve-2023-44487)
- [398 million requests per second (cloud.google.com)](https://cloud.google.com/blog/products/identity-security/google-cloud-mitigated-largest-ddos-attack-peaking-above-398-million-rps)
