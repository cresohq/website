The Remote Companion is the part of CresoEdit that lets your other devices in. It is off until you turn it on. The [phone app](/phone/) and CresoEdit on a second computer connect to it.

## From your phone

Open **Settings → Remote**, choose **Pair Device** and scan the code in the [phone app](/phone/). You can follow and answer chats, approve commands and plans, start new chats, check Git changes and control Creso Pilot.

{gallery}

## From another computer

Open **All projects** (`⌘⇧P`, `Ctrl+Shift+P`) and choose **Connect to another computer…**. The agent chats, Creso Pilot and routines of the other computer then appear in your editor, while the agents keep working over there. [What works and what doesn’t](/docs/remote/#open-projects-of-another-computer)

## All your devices with a few scans

Turn on **Automatically connect my devices** on every computer and scan the code of each with your phone. The computers then connect with each other, and a tablet gets all of them with one scan. [Connect all your devices](/docs/remote/#connect-all-your-devices)

## From anywhere, with Smart Connect (beta)

Turn on **Use Smart Connect** on your computers and pair your devices once more. They then find each other in different networks too, without an account or a VPN: straight where that works, otherwise through an encrypted relay. It works between computers and with the Android app; the iPhone app does not have it yet. [Set up Smart Connect](/docs/remote/#smart-connect-beta) · [How it works](/docs/smart-connect/) · [Run your own relay](/docs/own-relay/)

## From a server without a display

`cresocli remote` turns the Companion on from a terminal and shows the pairing code. [More about cresocli](/cli/)

## When CresoEdit is closed

On macOS and Linux, your devices stay connected while an agent works. To reach your chats at any time, turn on **Stay reachable while CresoEdit is closed**.

![Remote settings in CresoEdit](/media/remote-desktop.webp)

## How it is protected

- Pairing codes expire after two minutes and work once.
- Every device gets its own access, which you can revoke at any time.
- It works in your Wi-Fi right away. From elsewhere, use Smart Connect, Tailscale or your own HTTPS proxy.
- There is no CresoEdit account. Your chats go straight to your devices. Only with Smart Connect, and only where no straight connection works, our relay passes them on, encrypted so that we cannot read them.

[Remote Companion guide](/docs/remote/) · [Reverse proxy and API](/docs/remote-server/)
