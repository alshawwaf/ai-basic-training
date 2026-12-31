# Zero Touch

A tenant has 200 servers, so 200 new gateways. By hand, each one needs an object in SmartConsole, a one-time password for SIC and a policy install. **Zero Touch** lets the gateway do this by itself. The price is a file that you must protect like a password.

## From two scripts to one file

The provider prepares the ground with two scripts. The first, `config_MDS.py`, runs once per management server and sets the general part, such as the address pool for new Domains. The second, `createDomain.py`, runs once per tenant. It creates the Domain, an administrator, the GPC object and a first policy named `AIFF_Default_Policy`.

The second script also writes the handoff file, `zero_touch_parameters.json`:

```json
{
  "MGMT_SERVER_IP": "192.0.2.10",
  "MGMT_SERVER_FINGERPRINT": "<SERVER_FINGERPRINT>",
  "MGMT_API_KEY": "<API_KEY>",
  "DOMAIN_NAME": "Tenant-A",
  "POLICY_NAME": "AIFF_Default_Policy"
}
```

It answers five questions: which server, how do I recognise it, how do I prove who I am, which tenant, and which policy. The address is that of the tenant's Domain, never that of the multi-domain server. A gateway managed from Smart-1 Cloud needs one more value, a tunnel token.

The provider sends the file to the tenant. The tenant puts it on the card, runs `./AIFFctl install` and answers `y` when the installer asks about Zero Touch.

<div class="lecture-visual"><img src="/static/lecture_assets/af_handoff_file.png" alt="The provider runs config_MDS.py once per management server and createDomain.py once per tenant. The second script makes the Domain, with administrator, GPC object and first policy, and one handoff file with the API key. The tenant copies that file to 200 cards and runs the installer once per card."><div class="vis-caption">Follow the file from the script to the cards. Each small mark on a card is a copy of the same API key: one file for this tenant, 200 places to protect.</div></div>

## Trust in two directions

You know this problem from SSH. The first connection to a new server asks you to compare a fingerprint, and most people type "yes" without looking. Here a machine compares it, every time.

The order is what protects you. The gateway first checks the server's certificate against the **fingerprint** in the file. Only if the two match does it send the **API key**, which proves the gateway to the server. Imagine an attacker who answers at the address of the management server. The attacker's certificate has another fingerprint, so the gateway stops, and the key has never left the card.

A mistake in the file fails in the same safe way. A wrong fingerprint costs one more attempt. It does not cost a credential.

## Four stops that tell you where it failed

After the check, the gateway enrolls in a fixed order: **object, blades, SIC, policy**. The order is a tool for finding faults, because each stop leaves a trace in SmartConsole.

| What you see in the Domain | Where it stopped | Where to look |
|:---------------------------|:-----------------|:--------------|
| No gateway object | Fingerprint or API key | The values in the file |
| Object with blades, no trust | SIC | The connection from card to Domain |
| Trusted gateway, wrong or no policy | Policy | The policy name in the file |

This table is our conclusion from the order of the steps, not a list from the Guide. Real error messages are in the vendor's documentation. Always look for the first thing that is missing; whatever follows is missing only because of it.

## The file has a life of its own

The file is small, plain text and easy to copy. That makes it easy to leave behind: in a ticket, in a chat, in a repository, in the home folder on 200 cards. Four habits keep it under control.

- One file per tenant, never one for all.
- Send it by a safe way that is not the usual project channel.
- Delete the copies when the enrollment is done.
- Replace the key when a tenant leaves, or when a copy is lost.

> **Security angle:** Removing the firewall from a card does not close the case. `sudo ./AIFFctl uninstall` runs on the card, so check the Domain as well: the gateway object may remain, and the API key stays valid until somebody replaces it. Put both into the tenant's exit checklist, next to VPN accounts and badges.

<!-- next callout -->

> **Takeaway:** The gateway checks the server first and shows its key second. The handoff file holds that key, so treat the whole file as a credential from its first day to its last.
