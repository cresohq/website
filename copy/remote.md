The Remote Companion is the part of CresoEdit that lets your other devices in. It is off until you turn it on. The [phone app](/phone/) and CresoEdit on a second computer connect to it.

## From your phone

Open **Settings → Remote**, choose **Pair Device** and scan the code in the [phone app](/phone/). You can follow and answer chats, approve commands and plans, start new chats, check Git changes and control Creso Pilot.

{gallery}

## From another computer

Open **All projects** (`⌘⇧P`, `Ctrl+Shift+P` on Linux and Windows) and choose **Connect to another computer…**. The agent chats, Creso Pilot and routines of the other computer then appear in your editor, while the agents keep working over there. With **Automatically connect my devices** enabled, pairing two computers with your phone connects the two computers with each other as well. [What works and what doesn’t](/docs/remote/#open-projects-of-another-computer)

## From anywhere with Smart Connect (beta)

Turn on **Use Smart Connect** under **Settings → Remote** to reach your computer across different networks without a VPN or a public URL. Paired devices connect straight to each other where the networks allow it, and otherwise fall back to our end-to-end encrypted relay `relay.creso.dev` — or [a relay of your own](/docs/own-relay/). It works between computers and with the Android app; on iPhone and iPad, use your local network or Tailscale for now. [See how Smart Connect works](/smart-connect/)

## From a server without a display

`cresocli remote` turns the Companion on from a terminal and shows the pairing code — including the Smart Connect invitation when Smart Connect is enabled. [More about cresocli](/cli/)

## When CresoEdit is closed

On macOS and Linux, your devices stay connected while an agent works. To reach your chats at any time, turn on **Stay reachable while CresoEdit is closed**.

![Remote settings in CresoEdit](/media/remote-desktop.webp)

## How it is protected

- Pairing codes and Smart Connect invitations expire after two minutes and work once.
- Every device gets its own access, which you can revoke at any time.
- There is no CresoEdit account. In your local network, over Tailscale or behind your own HTTPS proxy, your chats never touch a server of ours.
- With optional [Smart Connect](/smart-connect/), traffic that cannot go straight passes through `relay.creso.dev` (or your own relay) encrypted from device to device, so the relay cannot read it.

[Smart Connect](/smart-connect/) · [Remote Companion guide](/docs/remote/) · [Run a relay of your own](/docs/own-relay/) · [Reverse proxy and API](/docs/remote-server/)
