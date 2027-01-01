Smart Connect (beta) links your paired devices across different networks — without a VPN, port forwarding or a CresoEdit account. It is built into CresoEdit and `cresocli`, and stays off until you turn it on.

## Direct first, relay only when needed

Smart Connect uses [iroh](https://www.iroh.computer/) to open an encrypted QUIC connection between two devices that know each other by a public key. Whenever the networks allow it, data travels straight between your devices: on the same Wi-Fi, through Tailscale or another VPN, over IPv6, or through a router that supports UPnP, NAT-PMP or PCP.

When routers or mobile networks block direct connections, both sides connect to our relay at `relay.creso.dev`. The relay only forwards encrypted datagrams. Neither we nor Cloudflare can read your chats, prompts, files or approvals.

- **No account and no third-party discovery:** iroh’s public relays, DNS and discovery are turned off in CresoEdit. Devices only know the computers you pair them with.
- **One-time invitations:** clicking **Pair Device** creates a QR code and an invitation (`CRESO-CONNECT-1.…`) that work once and expire after two minutes.
- **Same permissions and revocation:** everything inside the encrypted line uses the normal [Remote Companion](/remote/) protocol, with per-device tokens you can revoke at any time.

## See how data travels

CresoEdit shows the active path right next to the computer’s name, in **All projects** and at the top of the phone app, and updates it quietly when the network changes:

| Label | Meaning |
| --- | --- |
| **LAN** | Straight, in the same local network |
| **Tailscale** | Straight, through Tailscale |
| **Direct** | Straight, through another network such as a VPN |
| **Internet** | Straight, over the internet |
| **Relay** | End-to-end encrypted through the relay |
| **Address** | Through an address you entered, without Smart Connect |

## Connect all your devices

Turn on **Use Smart Connect** and **Automatically connect my devices** under **Settings → Remote** on two computers, then scan both QR codes with the Android app. The two computers connect with each other too, even when they are in different networks.

If you already paired a device with a local address before turning Smart Connect on, scan the new QR code once: it replaces the old pairing without revoking anything first.

## Our relay, or yours

Leave **Settings → Remote → Smart Connect → Your own relay** empty and CresoEdit uses `relay.creso.dev`. It is free, requires no sign-up and runs on Cloudflare Workers with fair daily limits per computer (200,000 messages and 1 GiB a day). It keeps no user list and no logs. It stores only how much each computer and each paired device sent during the day, with its public key, and deletes that after midnight UTC.

If you want your own daily limit, or do not want our server to see your devices’ IP addresses and byte counts, you can deploy the exact same open-source relay to your own free Cloudflare account in a few minutes — no server and no custom domain required.

## Where it works today

- **Desktop to desktop:** macOS, Linux and Windows, plus headless Linux and macOS machines via `cresocli remote`.
- **Android:** supported in the [CresoEdit phone app](/phone/).
- **iPhone and iPad:** Smart Connect is not in the iOS app yet. Until it arrives, the same QR code pairs over your local network, and [Tailscale or an HTTPS proxy](/docs/remote/#using-it-away-from-home) work from anywhere.

[Set up Smart Connect](/docs/remote/#smart-connect-beta) · [How Smart Connect works](/docs/smart-connect/) · [Run a relay of your own](/docs/own-relay/) · [Relay limits and privacy](/docs/smart-relay/)
