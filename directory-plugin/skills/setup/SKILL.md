---
name: setup
description: Help a person set up this computer, or a server they name, so that its tmux sessions open as tabs in the pmosh app on an iPhone or iPad, with tmux, an SSH server, the user name and address to type into the app, a named tmux session, the two ways of signing in, and a tab that runs Claude Code or another command-line agent.
---

# Set up a server for the pmosh app

This skill is for setting up a computer so that its tmux sessions open as tabs in the pmosh app on an iPhone or iPad, and it runs nothing by itself.
Claude runs each command below only with the person's permission, in the usual way, or the person types it.

pmosh shows each tmux session on the person's own server as a tab.
It connects to the server with plain SSH, and there is no pmosh service in between.
The server needs an SSH server that the phone can reach, an account on it that the person can sign in to, and tmux.
pmosh also uses python3 on the server, for its panels of Claude Code chats and models.

Go through the steps in order.
At each step, say what was found and what comes next.

## 1. Which computer

Ask which computer the tabs should come from: the one this session runs on, or another server.
For another server, the commands below run on that server.
The person types them in a terminal there, or Claude runs them over an SSH connection that the person already uses from this computer, with their permission.

This prints the name of the system, Linux, or Darwin for a Mac:

```
uname -s
```

On Linux, this names the distribution:

```
cat /etc/os-release
```

## 2. tmux

Check whether tmux is installed.
This prints its version:

```
tmux -V
```

If the command is not found, install tmux with the command for the system.

Debian or Ubuntu:

```
sudo apt install tmux
```

Fedora:

```
sudo dnf install tmux
```

A Mac with Homebrew:

```
brew install tmux
```

A command that starts with sudo asks for the account's password.
The person runs such a command in a terminal of their own and types the password there.
Never ask for the password.

## 3. An SSH server

The phone signs in to the server over SSH, so the server needs an SSH server that accepts connections.
It listens on port 22 unless it was set up to use another port.

On Linux, this lists the TCP ports that programs listen on.
A line with :22 at the end of its local address means a program listens on port 22, which is usually the SSH server:

```
ss -tln
```

If there is no such line, install the SSH server.

Debian or Ubuntu:

```
sudo apt install openssh-server
```

Fedora, where the SSH server can be installed and turned off; the second command starts it now and at each start of the computer:

```
sudo dnf install openssh-server
sudo systemctl enable --now sshd
```

On a Mac, the SSH server is the setting Remote Login.
The person turns it on in System Settings, under General, then Sharing.

## 4. What to type in the app

The app's setup form has the rows Host, Username, Port, tmux session and Password.

**Username** is the account on the server.
This prints it:

```
whoami
```

**Host** is an address of the server that the phone can reach.
On Linux, this lists each network interface with its addresses; use the part before the slash:

```
ip -brief address
```

On a Mac, this prints the address of the Wi-Fi interface, which is en0 on most Macs; if it prints nothing, try en1:

```
ipconfig getifaddr en0
```

Pick the address on the network that the phone uses, for example the same Wi-Fi.
The pmosh guides do not describe reaching a server from another network, so do not promise a way to do it.

**Port** is the SSH server's port.
The person types it only when it is not 22.

**tmux session** names the session of the first tab.
When it is left empty, the session is main.

## 5. A named tmux session

A tmux session keeps running on the server when nobody is attached to it.
This starts a session named work without showing it here:

```
tmux new -d -s work
```

This lists the sessions on the server:

```
tmux ls
```

With work typed in the tmux session row, the first tab is that session.
In the app, holding + opens a tab that starts Claude Code, a tab with a plain shell, or a tab for every session on the server.
The guide tmux in five minutes has what a pmosh user needs to know of tmux: https://pmosh-app.github.io/pmosh/tmux-in-five-minutes.html

## 6. Signing in, two ways

pmosh makes an SSH key on the phone and signs in with it.
The setup form shows the public key, with Copy public key and Share public key under it.
There are two ways to put that key on the server.

**The password once.**
The person types the account's password in the app's Password row and taps Connect.
pmosh signs in with the password one time and adds the phone's public key line to ~/.ssh/authorized_keys.
The password is not saved.
The server has to accept a password for that one sign-in.

**The key by hand.**
The person leaves Password empty, copies the public key from the form, and adds it as one line to ~/.ssh/authorized_keys of the account on the server.
This way works on a server that accepts keys only.

For the second way, Claude can add the line with the person's permission, once the person pastes the public key into this chat.
A public key is not a secret.
First check that the file does not hold it yet; put the key's text in place of THE-PUBLIC-KEY.
The count 0, or a message that the file does not exist, means it is not there:

```
grep -c -F 'THE-PUBLIC-KEY' ~/.ssh/authorized_keys
```

Then add it.
When the app's own way makes the folder and the file, it gives them the modes 700 and 600; these commands give them the same modes:

```
mkdir -p ~/.ssh
chmod 700 ~/.ssh
printf '%s\n' 'THE-PUBLIC-KEY' >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
```

The password goes only into the app's Password row.
Never ask the person for it, and never write it into this chat, a file or a command.

## 7. A tab that runs an agent

### Claude Code

Claude Code has to be installed for the account on the server, as Anthropic's documentation describes, and signed in once from a terminal there.
If this session runs on that server under that account, it is there already.
In the app, hold + and choose the tab that starts Claude Code.
In a session that pmosh makes, Claude Code uses its classic renderer, so the conversation lands in tmux's history and scrolls under the finger.

### Another command-line agent

Another agent, such as Codex, has to be installed for that account as its maker's documentation describes, and signed in once from a terminal there.
In the app, hold + and choose the tab with a plain shell, then start the agent there with its own command.

### Python

pmosh uses python3 on the server for its panels of Claude Code chats and models.
The app runs its own small programs with it each time and installs nothing.
This prints its version:

```
python3 --version
```

If the command is not found, install python3.

Debian or Ubuntu:

```
sudo apt install python3
```

Fedora:

```
sudo dnf install python3
```

A Mac with Homebrew:

```
brew install python
```

## 8. On the phone

1. Install pmosh from the App Store: https://apps.apple.com/app/id6788939205 (iPhone and iPad with iOS 17 or later).
2. In the setup form, type Host, Username, the Port when it is not 22, and the tmux session.
3. Type the password once in Password, or leave Password empty when the key was added by hand.
4. Tap Connect. The first tab is that tmux session.

Two tabs are free.
pmosh Pro gives more tabs.

## What pmosh does not have

pmosh connects with plain SSH.
It has no Mosh connection, and there is no pmosh app for Android.
The app itself shows no alert while the phone is locked.
Do not promise any of these.

The guides, which the person can read on the phone: https://pmosh-app.github.io/pmosh/
