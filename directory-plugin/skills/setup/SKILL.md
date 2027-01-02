---
name: setup
description: Explain what a computer or a server needs so that its tmux sessions open as tabs in the pmosh app on an iPhone or iPad, with tmux, an SSH server, the user name and address to type into the app, a named tmux session, the two ways of signing in, and a tab that runs Claude Code or another command-line agent.
---

# What a server needs for the pmosh app

This skill is for explaining what a computer needs so that its tmux sessions open as tabs in the pmosh app on an iPhone or iPad, and it runs nothing by itself.
Claude runs no command for it, installs nothing, changes no file or setting, sends nothing and opens no web address.
Each command below only prints something, and the person types it in a terminal of their own.
Each web address below is a page for the person to read.

pmosh shows each tmux session on the person's own server as a tab.
It connects to the server with plain SSH, and there is no pmosh service in between.
The server needs an SSH server that the phone can reach, an account on it that the person can sign in to, and tmux.
pmosh also uses python3 on the server, for its panels of Claude Code chats and models.

Go through the parts in order.
For each part, say what the app needs and how the person can see whether it is there.

## 1. Which computer

Ask which computer the tabs should come from: the one this session runs on, or another server.
The commands below are for a terminal on that computer.

This prints the name of its system, Linux, or Darwin for a Mac:

```
uname -s
```

On Linux, this names the distribution:

```
cat /etc/os-release
```

## 2. tmux

pmosh needs tmux on the server.
This prints its version, or a message that the command is not found:

```
tmux -V
```

When tmux is missing, the app says so at the first connect.
The guide tmux in five minutes describes what the app offers then, and how a person gets tmux by hand: https://pmosh-app.github.io/pmosh/tmux-in-five-minutes.html

## 3. An SSH server

The phone signs in to the server over SSH, so the server needs an SSH server that accepts connections.
It listens on port 22 unless it was set up to use another port.

On Linux, this lists the TCP ports that programs listen on.
A line with :22 at the end of its local address means a program listens on port 22, which is usually the SSH server:

```
ss -tln
```

When there is no such line, the documentation of the person's Linux distribution describes its SSH server.
Ubuntu's page on it: https://ubuntu.com/os/docs/latest/how-to/security/ssh/openssh-server/

On a Mac, the SSH server is the setting Remote Login, in System Settings, under General, then Sharing.
Apple's page on it: https://support.apple.com/guide/mac-help/allow-a-remote-computer-to-access-your-mac-mchlp1066/mac

An SSH server lets other computers on the network try to sign in, so whether to have one is the person's own decision.

## 4. What to type in the app

The app's setup form has the rows Host, Username and Password, and a row More that opens with Port, tmux session and the phone's public key.

**Username** is the account on the server.
This prints it:

```
whoami
```

**Host** is an address of the server that the phone can reach.
On Linux, this lists each network interface with its addresses; the part before the slash is the address:

```
ip -brief address
```

On a Mac, this prints the address of the Wi-Fi interface, which is en0 on most Macs; if it prints nothing, the interface may be en1:

```
ipconfig getifaddr en0
```

The address to use is one on the network that the phone uses, for example the same Wi-Fi.
An address of a home network works only while the phone is on that network.
This skill does not describe reaching the server from another network, so do not promise a way to do it.

**Port**, under More, is the SSH server's port.
The person changes it only when it is not 22.

**tmux session**, under More, names the session of the first tab.
When it is left empty, the session is main.

## 5. A named tmux session

A tmux session keeps running on the server when nobody is attached to it.
This lists the sessions on the server:

```
tmux ls
```

With the name of a session typed in the tmux session row, the first tab is that session.
In the app, holding + opens a tab that starts Claude Code, a tab with a plain shell, or a tab for every session on the server.
The guide tmux in five minutes, whose address is in part 2, has what a pmosh user needs to know of tmux, and how a person starts a session with a name.

## 6. Signing in, two ways

pmosh makes an SSH key on the phone and signs in with it.
The setup form shows the public key under More, with Copy public key and Share public key under it.
A public key is not a secret.
There are two ways to give the server that key.

**The password once.**
The person types the account's password in the app's Password row and taps Connect.
pmosh uses the password for one sign-in, which gives the server the phone's public key, and does not save the password.
The server has to accept a password for that one sign-in.

**The key by hand.**
The person leaves Password empty and gives the server the public key the way they do with any SSH key.
This way works on a server that accepts keys only.

The guide Signing in says, step by step, what each way does on the server: https://pmosh-app.github.io/pmosh/signing-in.html

The password goes only into the app's Password row.
Never ask the person for it, and never write it into this chat, a file or a command.

## 7. A tab that runs an agent

### Claude Code

Claude Code has to be on the server, under the account that pmosh signs in to, and signed in once from a terminal there.
If this session runs on that server under that account, it is there already.
Anthropic's page on getting it: https://code.claude.com/docs/en/setup

In the app, the person holds + and chooses the tab that starts Claude Code.
In a session that pmosh makes, Claude Code uses its classic renderer, so the conversation lands in tmux's history and scrolls under the finger.

### Another command-line agent

Another agent, such as Codex, has to be on the server in the same way; its maker's documentation describes that.
In the app, the person holds + and chooses the tab with a plain shell, then starts the agent there with its own command.

### Python

pmosh uses python3 on the server for its panels of Claude Code chats and models.
The app runs its own small programs with it each time and installs nothing.
This prints its version, or a message that the command is not found:

```
python3 --version
```

Most Linux distributions come with it.
Python's own page on each system: https://docs.python.org/3/using/index.html

## 8. On the phone

1. pmosh is in the App Store: https://apps.apple.com/app/id6788939205 (iPhone and iPad with iOS 17 or later).
2. In the setup form, the person types Host and Username. Under More: the Port when it is not 22, and the tmux session.
3. They type the password once in Password, or leave Password empty when the server already has the key.
4. They tap Connect. The first tab is that tmux session.

The first connection is free. After it pmosh asks for pmosh Pro, which starts with 7 free days.
Whoever first downloaded pmosh before version 1.5.68 keeps two free tabs.

## What pmosh does not have

pmosh connects with plain SSH.
It has no Mosh connection, and there is no pmosh app for Android.
The app itself shows no alert while the phone is locked.
Do not promise any of these.
