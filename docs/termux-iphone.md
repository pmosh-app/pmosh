# Termux on iPhone: there is no Termux, and what to use instead

There is no Termux for iPhone. Termux is an Android app, and nothing made for it runs on iOS as it is. What an iPhone has instead is a local shell app that runs commands on the phone itself, and a server over SSH that runs them on a computer you control. iSH and a-Shell are the local kind; pmosh is the server kind.

## What a local shell app does

A local shell app gives you a Unix-like command line on the device, with no computer behind it. It is good for quick scripts, for editing files on the phone, and for learning commands. It is not a full Linux system, and it is bound by what iOS lets an app do.

**iSH** is "a project to get a Linux shell environment running locally on your iOS device, using a usermode x86 emulator." It brings an Alpine Linux environment with the apk package manager, and "the app will always be completely free." It also runs on iPad. Because it emulates x86 in user mode, it is slower than a real machine, and heavy builds take time.

**a-Shell** is "a complete local terminal emulator, allowing to run most Unix commands on your iOS device," and it is free. It includes Python, Lua, Perl, JavaScript, C and C++, with vim to edit files and scp and curl to move them. It can have several windows open at once.

Both work on the phone alone. Neither one gives you a computer that keeps working when you lock the screen, and neither gives you the disk, memory or graphics of a real server.

## When a server over SSH is the answer

Reach for a server when the work has to keep running, when it needs real hardware, or when you want the same environment from more than one device. A session on a server does not stop when the phone sleeps or the app is closed. You connect to it, run what you need, and come back to the same place later.

pmosh is an SSH app for iPhone and iPad where every tmux session on your server is a tab. It needs a server with SSH and tmux; when tmux is missing, the app puts it there with one tap, on Linux and on a Mac. You swipe from tab to tab, and when the program in another tab has printed for 2 seconds or more and then stops for 3, or rings the terminal bell, that tab's number turns amber, so you see which one waits for you. It is built for the shells and command-line tools, coding agents among them, that you already run on servers or machines you own.

To start: install [pmosh from the App Store](https://apps.apple.com/app/id6788939205), type the server's address in Host and your account in Username, type the password once or add the key under More to `~/.ssh/authorized_keys`, and tap Connect. The first tab is that tmux session. pmosh is $3.99 a month, $29.99 a year, or $39.99 once.

## The plain choice

If you want a command line in your pocket for small jobs, install iSH or a-Shell and use the phone. If you want work that keeps running on a computer you control, and the same sessions from phone and tablet, put tmux on that computer and reach it with pmosh. If you only ever need to type a few commands on a remote machine, a plain SSH client is enough; the tab-per-session view is what pmosh adds.

More: [SSH into a Mac from an iPhone: turn on Remote Login, find the address, and reach it away from home](ssh-into-mac-from-iphone.md) · [tmux on an iPhone: one terminal screen, or one tab per session](termius-ios-tmux.md)
