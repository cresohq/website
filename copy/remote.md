The Remote Companion is the part of CresoEdit that lets your other devices in. It is off until you turn it on. The [phone app](/phone/), any browser and CresoEdit on a second computer connect to it.

## In any browser

Open **Settings → Remote**, choose **Pair Device** and scan the code or open the link. You can follow and answer chats, approve commands and plans, start new chats, check Git changes and control Creso Pilot. Nothing to install, and you can add it to your home screen over HTTPS.

{gallery}

## From another computer

Choose **Connect to another computer…** in the Projects sidebar. The agent chats, Creso Pilot and routines of the other computer then appear in your editor, while the agents keep working over there. [What works and what doesn’t](/docs/remote/#open-projects-of-another-computer)

## From a server without a display

`cresocli remote` turns the Companion on from a terminal and shows the pairing code. [More about cresocli](/cli/)

## When CresoEdit is closed

On macOS and Linux, your devices stay connected while an agent works. To reach your chats at any time, turn on **Stay reachable while CresoEdit is closed**.

![Remote settings in CresoEdit](/media/remote-desktop.webp)

## How it is protected

- Pairing codes expire after two minutes and work once.
- Every device gets its own access, which you can revoke at any time.
- It works in your Wi-Fi right away. From elsewhere, use Tailscale or your own HTTPS proxy.
- There is no CresoEdit account, and your chats don’t pass through a server of ours.

[Remote Companion guide](/docs/remote/) · [Reverse proxy and API](/docs/remote-server/)
