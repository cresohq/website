2027-01-01
Reach your agents from anywhere, without a VPN
Smart Connect links your computers and Android phone across networks with iroh QUIC and an end-to-end encrypted Cloudflare Workers relay you can also run yourself.

The [Remote Companion](/remote/) already lets you follow your coding agents from your phone or from another computer. On your own Wi-Fi, you scan a QR code and you are in. Leaving the house was a different story: you had to set up Tailscale or put CresoEdit behind nginx with a domain and a TLS certificate.

Those options stay, and they are still great when you already use them. For everyone else, there is now [Smart Connect](/smart-connect/) (beta): turn on one switch under **Settings → Remote**, scan the QR code, and reach your computer from another network without a VPN, port forwarding or a CresoEdit account.

## Direct first, relay only when needed

Smart Connect is built on [iroh](https://www.iroh.computer/). Each CresoEdit installation generates a public/private key pair of its own, and each paired device gets its own key for that computer. Inside that encrypted QUIC connection run the exact same `/api/v1` and `/api/computer/v1/ws` requests, pairing codes, tokens and permissions as before.

When two devices talk, iroh tries a direct path first: the same Wi-Fi, Tailscale or another VPN, IPv6, or a port opened automatically on your router (UPnP, NAT-PMP or PCP). When the network gets in the way — mobile data, hotel Wi-Fi or two IPv4 routers behind NAT — both sides meet at our relay, `relay.creso.dev`, which forwards the encrypted datagrams without being able to read them.

Rather than hiding what is happening, CresoEdit puts a quiet label next to the computer’s name in **All projects** and at the top of the phone app: **LAN**, **Tailscale**, **Direct**, **Internet** or **Relay**. Hover over it or open the list of computers on your phone to see the details. If your phone leaves Wi-Fi and switches to mobile data, the connection moves over and the label updates on its own.

## A relay on Cloudflare’s free plan

We did not want Smart Connect to require a CresoEdit account, a login database or a paid server fleet before we even know how many people use it. So `relay.creso.dev` is a small open-source [Cloudflare Worker](/docs/smart-relay/) with one Durable Object per computer, designed specifically for Cloudflare’s free plan.

Every computer signs short-lived tickets with its own key: a two-minute ticket inside the pairing invitation, and a renewable ticket for each paired device. A ticket only opens that computer’s Durable Object, so two devices never reach each other, and a computer refuses any revoked device directly.

To keep the shared relay fair and free, each computer gets up to 200,000 messages and 1 GiB of relayed data per day, and each IP address is limited to 60 new connections a minute. Counters reset at midnight UTC. The Worker keeps no logs, no user list and no chat data — only how many bytes and messages each computer and each paired device sent, while the day is running.

We are honest about the trade-off: Cloudflare’s free plan caps the whole account at 100,000 Durable Object requests a day (enough for roughly 300 computers that wait for a device, or about 30 that stay connected to one through the relay all day). If the cap is reached or someone abuses it, Cloudflare simply stops answering until midnight UTC instead of running up a bill. Direct connections keep working the whole time.

## No third-party discovery, and your own relay in five minutes

Out of the box, iroh uses public relays and public discovery servers to help devices find each other. We turned all of those off. Your devices never register their keys or addresses with a third-party directory; they learn everything they need from the QR code or the one-time `CRESO-CONNECT-1.…` invitation you share with yourself.

And if you do not want even your IP addresses, connection times or byte counts to pass through `relay.creso.dev` — or you want the full daily limit for yourself — you can deploy the exact same Worker to your own free Cloudflare account. You need no server and no domain: clone the repo, run `npm run deploy` in `smart-relay/`, paste the `workers.dev` address into **Settings → Remote → Smart Connect → Your own relay**, and pair again. The [own relay guide](/docs/own-relay/) walks through every step.

## Scan once, link everything

Smart Connect also works with **Automatically connect my devices**. Turn both switches on across two computers, scan both QR codes with the Android app, and the two computers connect with each other too — even when one sits at home and the other is on a different network. Remove a computer from **All projects** or **Paired devices**, and both sides forget each other cleanly.

If you run agents on a machine without a display, `cresocli remote` prints the Smart Connect invitation and puts it into the terminal QR code too.

## What is still missing

- **Off by default, and still a beta.** Nothing connects to `relay.creso.dev` until you turn **Use Smart Connect** on.
- **No iPhone or iPad support yet.** Smart Connect works today between macOS, Linux and Windows desktops and with the Android app. The iPhone and iPad app still reads the same QR code for your local network, and Tailscale or an HTTPS reverse proxy keep working from anywhere until we bring the native iroh layer to iOS.
- **More Relay than Direct on IPv4.** Finding a device’s public address behind a strict IPv4 router requires a UDP STUN server, which Cloudflare Workers cannot host, and we do not call third-party STUN servers. Seeing **Relay** on mobile data is normal.

Read the [Smart Connect overview](/smart-connect/) or the [setup guide](/docs/remote/#smart-connect-beta) to try it out, and tell us in [Discussions](https://github.com/cresohq/cresoedit/discussions) how it behaves on your networks.
