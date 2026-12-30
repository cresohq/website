<div class="gallery"><figure><a href="/captures/espresso/phone-chats.webp"><img loading="lazy" width="804" height="1748" src="/captures/espresso/phone-chats.webp" alt="Chat list in the iPhone app, with two chats waiting for approval."></a><figcaption>Your chats</figcaption></figure><figure><a href="/captures/espresso/phone-approve.webp"><img loading="lazy" width="804" height="1748" src="/captures/espresso/phone-approve.webp" alt="Chat in the iPhone app with a code block and a command to approve."></a><figcaption>Approve a command</figcaption></figure><figure><a href="/captures/espresso/phone-plan.webp"><img loading="lazy" width="804" height="1748" src="/captures/espresso/phone-plan.webp" alt="An agent’s plan in the iPhone app with Approve Plan and Reject buttons."></a><figcaption>Approve a plan</figcaption></figure><figure><a href="/captures/espresso/phone-git.webp"><img loading="lazy" width="804" height="1748" src="/captures/espresso/phone-git.webp" alt="Staged, modified and new files in the iPhone app."></a><figcaption>Git changes</figcaption></figure><figure><a href="/captures/espresso/phone-pilot.webp"><img loading="lazy" width="804" height="1748" src="/captures/espresso/phone-pilot.webp" alt="Creso Pilot in the iPhone app, working on an issue with two more in the queue."></a><figcaption>Creso Pilot</figcaption></figure></div>

## What you can do

> **Version 1.2.1 is in review at Apple and Google.** Until it is out, the App Store has 1.0.1. Live, dictation, notifications, the iPad layout, chat search, renaming chats, and sharing from other apps arrive with the update.

- **Follow and answer chats live:** stream replies, inspect thinking and tool calls, attach or paste photos, share text and images from other apps, use `/` commands and skills, pick `@` project files, search active and archived chats, rename or archive chats, and copy or share replies.
- **Approve requests, plans, and setup changes:** approve or reject tool permissions, reject a plan with a reason, and confirm setup changes an agent proposes.
- **Connect several computers:** pair multiple Macs, Linux PCs, or Windows PCs and switch between them at the top. On iPad and Android tablets, the chat list sits next to the open chat with hardware keyboard shortcuts.
- **Talk to your agents (Live) and dictate:** start a voice call in any chat with the agent of that chat. The voice runs on your computer, and you can hang up from the lock screen. Or tap the microphone to dictate a message with Whisper and hear the reply read aloud.
- **Notifications while closed:** choose to get end-to-end encrypted notifications when an agent waits for your approval, hits an error, finishes, or when Creso Pilot reports back.
- **Creso Pilot, Routines, and Git:** start, pause, or stop Creso Pilot, manage scheduled routines, check usage limits, and see uncommitted Git changes.
- **Try the Demo:** explore the app with sample chats right away, without pairing a computer first.

## How it connects

The phone app connects to [CresoEdit on your computer](/download/) through the [Remote Companion](/remote/). Enable **Settings → Remote** in CresoEdit, click **Pair Device**, and scan the one-time QR code with the app. It works out of the box on your Wi-Fi, or from anywhere over HTTPS with Tailscale Serve or nginx. The [setup guide](/docs/remote/) shows how. On macOS and Linux, the phone stays connected while an agent works, even after you close CresoEdit.

## Free, open source, and private

The app is free, has no user account, no ads, and no analytics or tracking. Your messages, photos, and approvals go directly to the computers you pair, and access tokens stay encrypted on your device. Optional notifications while the app is closed are end-to-end encrypted between your computer and your phone. Read the [privacy policy](/legal/privacy/) or inspect the [source code on GitHub](https://github.com/cresohq/cresoedit/tree/main/mobile) (GPL-3.0-or-later with app store permissions).
