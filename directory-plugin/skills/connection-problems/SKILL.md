---
name: connection-problems
description: Go through the reasons a tab of the pmosh app on an iPhone or iPad does not connect to its server, or loses its connection, in the order a person would check them, using only what the pmosh guides say.
---

# When a pmosh tab does not connect

This skill is for finding why a tab of the pmosh app does not connect to its server or loses its connection, and it runs nothing by itself.
Claude runs no command for it, installs nothing, changes no file or setting, sends nothing and opens no web address.
Each command below only prints something, and the person types it in a terminal on the server.
Each web address below is a page for the person to read.

pmosh connects from the phone to the server with plain SSH and attaches to each tmux session with tmux's control mode.
There is no pmosh service in between, so the cause is on the phone, on the server, or between the two.

Go through the checks in order.
Stop at the first one that explains the problem, and say which one it was.

## 1. The phone reaches the server

pmosh needs an SSH server that the phone can reach.
Ask whether the phone is on a network from which the server's address can be reached, for example the same Wi-Fi as the server.
An address of a home network works only while the phone is on that network.
This skill does not describe reaching the server from another network, so do not promise a way to do it.

## 2. An SSH server runs on the port the app uses

The app uses port 22 unless its Port row names another port.
On a Linux server, this lists the TCP ports that programs listen on; look for the port number after the last colon of a local address:

```
ss -tln
```

On a Mac, the SSH server is the setting Remote Login, in System Settings, under General, then Sharing.

## 3. Host, Username and Port match the server

In the app's setup form, Host is the server's address, Username the account on it, and Port, under More, the SSH port when it is not 22.
This prints the account's name, to compare with Username:

```
whoami
```

## 4. The sign-in

pmosh signs in with an SSH key that it makes on the phone, and there are two ways to give the server that key.

With the password once, the server has to accept a password for that one sign-in.
A server that accepts keys only needs the other way, the key by hand.

With the key by hand, the public key from the app's form is one line of the account's list of authorized SSH keys on the server.
The form shows the key under More, with Copy public key under it.
Ask the person to compare the key in that list with the key that the form shows.

The guide Signing in names the file and says what each way does on the server: https://pmosh-app.github.io/pmosh/signing-in.html

The password goes only into the app's Password row.
Never ask the person for it, and never write it into this chat, a file or a command.

## 5. A new install, or another iPhone or iPad

pmosh makes a key pair for each install.
With the optional pmosh account (Sign in with Apple), the host, key rows, settings and SSH key follow the person to their other iPhones and iPads through their own iCloud.
Without that account, after the app was installed again, or on another iPhone or iPad, the server needs the new public key, by either way of step 4.

## 6. The server's own key changed

pmosh keeps the fingerprints of the server keys it has connected to, so it detects a changed server key.
If the app reports a changed server key, ask whether the server was set up again or had its SSH keys made again.
The guides say no more about what the app shows then.

## 7. tmux is on the server

pmosh needs tmux on the server.
When it finds none at the first connect, it says so on the screen.
This prints its version, or a message that the command is not found:

```
tmux -V
```

The guide tmux in five minutes describes what the app offers when tmux is missing, and how a person gets tmux by hand: https://pmosh-app.github.io/pmosh/tmux-in-five-minutes.html

## 8. The tab shows another session than the one expected

The tmux session row, under More in the setup form, names the session of the first tab, and it is main when the row is empty.
This lists the sessions on the server:

```
tmux ls
```

Holding + in the app opens a tab for every session on the server.

## 9. The connection was lost

A session keeps running on the server when the phone sleeps or loses its connection.
When the person comes back to pmosh, a tab whose connection iOS dropped connects again by itself.
pmosh connects with plain SSH and has no Mosh connection.
A bell that rang in a tab while the person was away marks that tab when they come back.

## 10. None of these

The app has a form for a problem report, in Settings › Report a problem.
A report leaves the phone only when the person taps Send.
The privacy page says what it carries: https://pmosh-app.github.io/pmosh/privacy.html
