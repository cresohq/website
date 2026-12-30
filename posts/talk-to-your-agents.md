2026-12-27
Talk to your coding agents
Live lets you talk to your coding agents from your phone. The voice runs on your own computer.

Your agents keep working when you leave the desk. With the [Remote Companion](/remote/) you can already read their replies on your phone and approve the next step. Live is for the moments when you don’t want to read: you call your computer and talk to it, in English or German.

“What’s going on?” gets you a summary of your chats. “Tell the login chat to add a test” sends the message. “Start a chat with Opus in the shop project: fix the search” opens a normal chat that you also see on your computer. When it’s done, Live tells you the result.

*Update, December 30, 2026:* this post describes Live in 4.6.0. Since [5.0](/changelog/5-0-0/), there is no separate Live area. Open a chat in the [phone app](/phone/) and tap its Live button to go on by voice with the agent of that chat. A call is only about that chat, so it no longer sums up or starts others. Live now speaks ten languages. A spoken yes works in German and English, and the other languages need a tap.

> **Where you can get it.** Live works on macOS, Linux and Windows with the [CresoEdit phone app](/phone/) for iPhone, iPad and Android. Reading replies aloud on your computer works without a phone, too.

## One of your own agents does the talking

There is no extra assistant and no extra account. You choose which of your installed agents holds the conversation, and it gets tools to look at your projects, start chats and send messages. It costs what a chat with that agent costs. You can hang up, call again later and go on with the same conversation, even with a different agent.

## The voice stays at home

The voice is a small Qwen speech model that runs on your computer through [qwentts.cpp](https://github.com/ServeurpersoCom/qwentts.cpp). You download it once, about 1.3 GB. A Mac with Apple Silicon or a graphics card with Vulkan answers at once. Without one, you need a fast desktop processor, and many computers are too slow. CresoEdit measures this before it says a word, and tells you instead of stuttering.

Your own words take a different path. Your phone’s speech recognition writes them down, and depending on the phone, that happens on the device or at its vendor. If your computer has a [Whisper](https://github.com/ggml-org/whisper.cpp) model for dictation, it also gets the sound and writes the sentence down itself. That helps most when you mix two languages, as in “Schau mal, ob der Pull Request schon gemerged ist”. The sound isn’t saved.

The text of the conversation goes to the provider of the agent you talk to, as in every other chat.

## What a spoken yes may do

Agents ask before they run something, and it would be easy to let “yes” answer everything. We didn’t want a misheard word to push a branch.

A spoken yes is enough for harmless requests: reading a file, editing one file of the project, running the tests. Deleting or moving files, pushing, publishing and anything CresoEdit can’t judge needs a tap on the phone. So does a command that is too long to read out in full, because you should hear everything you agree to. And a yes only counts after the question was played to its end.

## The first real call was a mess

All our tests passed. They used an emulator without sound and a server that sent finished sentences. Then came the first call on a real phone: long silences, garbled speech with Chinese words in it, and an agent that wasn’t allowed to use its tools.

Each problem had its own cause:

- **Silence.** Agents like to say “I’ll take a look”, use a tool, and end their turn without telling you what they found. On a screen you’d see the result. On a call you hear nothing. CresoEdit now notices a turn that ends without an answer and asks for it.
- **Garbled words.** We had picked a smaller, more compressed version of the voice. It garbled about every fourth short sentence, and a conversation is full of short ones. We switched to the larger file.
- **Refused tools.** CresoEdit recognizes its own tools by the name in an agent’s request. Antigravity asks for every such tool under one generic name, so its calls were turned down. CresoEdit now looks inside the request and accepts only its own.

There was a subtler one, too. We sent the voice one sentence at a time, and it chose a new pitch and intonation for each, as if a different person said every line. It now speaks whole passages in one go.

## Let it read to you at your desk

The same voice works without a phone. Turn on **Settings → Speech → Voice → Read replies aloud**, and every finished reply gets a speaker button. It skips code and tables, and you can set the speed. Nothing is read until you click.

Like everything in CresoEdit, none of this runs while you don’t use it. The voice loads when you need it and leaves memory after a few minutes.

[Download CresoEdit](/download/) to try the voice. If it reads something wrong, or your computer turns out to be too slow, [tell us](https://github.com/cresohq/cresoedit/discussions) which graphics card you have.
