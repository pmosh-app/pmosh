---
name: connection-problems
description: Go through the reasons a tab of the pmosh app on an iPhone or iPad does not connect to its server, or loses its connection, in the order a person would check them, using only what the pmosh guides say.
---

# When a pmosh tab does not connect

This skill is for finding why a tab of the pmosh app does not connect to its server or loses its connection, and it runs nothing by itself.
Claude runs each command below on the server only with the person's permission, in the usual way, or the person types it there.

pmosh connects from the phone to the server with plain SSH and attaches to each tmux session with tmux's control mode.
There is no pmosh service in between, so the cause is on the phone, on the server, or between the two.

Go through the checks in order.
Stop at the first one that explains the problem, and say which one it was.

## 1. The phone reaches the server

pmosh needs an SSH server that the phone can reach.
Ask whether the phone is on a network from which the server's address can be reached, for example the same Wi-Fi as the server.
The pmosh guides do not describe reaching a server from another network, so do not promise a way to do it.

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

pmosh signs in with an SSH key that it makes on the phone, and there are two ways to put that key on the server.

With the password once, the server has to accept a password for that one sign-in.
On a server that accepts keys only, the key has to be added by hand instead.

With the key by hand, the public key from the app's form has to be one line of the account's list of authorized SSH keys on the server.
The form shows the key under More, with Copy public key under it.
Ask the person to compare the key in that list with the key that the form shows.

When the app's own way makes the account's SSH folder and that list, it gives them the modes 700 and 600, and when they exist it takes write access for group and others off them.
The guide Signing in names the file and shows both ways step by step: https://pmosh-app.github.io/pmosh/signing-in.html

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

## 7. tmux is installed

pmosh needs tmux on the server.
When it finds none at the first connect, it says so on the screen, and one tap puts tmux there, on Linux and on a Mac.
This prints its version, or a message that the command is not found:

```
tmux -V
```

The setup skill of this plugin has the commands that install it, and so does the guide tmux in five minutes: https://pmosh-app.github.io/pmosh/tmux-in-five-minutes.html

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

The person can send a problem report from the app, in Settings › Report a problem.
It leaves the phone only when they tap Send.
It carries what they wrote, the app's version and build, the device model, the iOS version, the kind of connection with its round-trip time and number of reconnects when the app has them, and the kind of network the device is on.
If they leave Include pmosh's log on, it also carries lines from the last 24,000 characters of pmosh's own log.
From version 1.5.67 on these are only pmosh's own lines on connects, sizes and timings: they name the server's address, the user name there and the tabs' sessions, and no other word of the server or the screen is in them.
A version before 1.5.67 sends that part of the log whole: some of its lines can also name file paths on the server, and some can repeat words from it, such as the line a program puts on a tab.
The privacy page says the rest: https://pmosh-app.github.io/pmosh/privacy.html
