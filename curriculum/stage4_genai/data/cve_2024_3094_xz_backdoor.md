# CVE-2024-3094 — XZ Utils Backdoor

**CVSS:** 10.0 | **Severity:** Critical | **Disclosed:** 2024-03-29

## Summary
CVE-2024-3094 is a supply chain compromise of XZ Utils versions 5.6.0 and 5.6.1. A malicious maintainer ("Jia Tan") gained the project's trust over more than two years, then added obfuscated backdoor code to the liblzma build process in February 2024. The backdoor targets the OpenSSH server (sshd) on systemd-based Linux distributions where sshd is patched to link against libsystemd, which in turn links liblzma. The injected code hooks the RSA public key verification routine, allowing the attacker to send a crafted SSH authentication payload that executes arbitrary commands before authentication completes.

## Affected Products
- XZ Utils 5.6.0 and 5.6.1 (the build script that activates the backdoor was only in the release tarballs; the hidden payload was also in the git repository, inside test files)
- Fedora 40 beta and Fedora Rawhide (shipped affected packages briefly)
- Debian testing, unstable (Sid) and experimental
- openSUSE Tumbleweed and MicroOS (briefly affected)
- Kali Linux (rolling, briefly affected)
- Stable releases of Debian, Ubuntu LTS, RHEL, and SUSE Enterprise were NOT affected

## Attack Vector
The backdoor modifies liblzma at build time through a malicious `build-to-host.m4` script included only in release tarballs. At runtime, the compromised `liblzma.so` uses an IFUNC resolver to intercept the `RSA_public_decrypt` function in the OpenSSH process. When the attacker sends a specially crafted certificate during SSH public key authentication, the backdoor extracts a payload from the certificate's CA signing key field, decrypts it with ChaCha20, checks its signature against a hardcoded Ed448 public key, and executes the result via `system()` as the root user before authentication completes.

## Detection
- Check installed XZ version: `xz --version` (affected: 5.6.0 or 5.6.1)
- Verify liblzma with Vegard Nossum's detection script (attached to the openwall.com post below): it searches the `liblzma` that `sshd` loads for the backdoor's byte signature
- Behavioral: sshd processes exhibiting unusual latency or unexpected child process spawning
- Compare the SHA-256 hash of installed `liblzma.so.5.6.0` or `liblzma.so.5.6.1` against known-compromised hashes published by distribution security teams

## Remediation
- **Patch:** Downgrade to XZ Utils 5.4.6 or earlier, or upgrade to 5.6.2 or later (released 29 May 2024 with the backdoor removed)
- **Workaround:** Stop `sshd` or limit it to trusted addresses until the package is replaced. Do not rebuild from the 5.6.0 or 5.6.1 sources, not even from git

## MITRE ATT&CK
- T1195.002 — Supply Chain Compromise: Compromise Software Supply Chain
- T1574.006 — Hijack Execution Flow: Dynamic Linker Hijacking
- T1556 — Modify Authentication Process

## References
- [CVE-2024-3094 (nvd.nist.gov)](https://nvd.nist.gov/vuln/detail/CVE-2024-3094)
- [2024 03 29 4 (openwall.com)](https://www.openwall.com/lists/oss-security/2024/03/29/4)
- [XZ Utils backdoor (tukaani.org)](https://tukaani.org/xz-backdoor/)
- [xzbot (github.com)](https://github.com/amlweems/xzbot)
