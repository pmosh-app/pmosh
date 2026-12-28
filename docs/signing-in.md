# Signing in: the password once, then the key

pmosh signs in to your server with an SSH key that it makes on the phone. There are two ways to put that key on the server.

## The key

On first launch, pmosh makes an ed25519 key pair on the device and keeps its private key in the iOS Keychain. The setup form shows the public key under **More**, with **Copy public key** and **Share public key** under it. A key pair is made for each install.

## Way 1: the password once

Type the account's password in the form's **Password** row (under it: "Used once to add this device's key to your host. Never saved."). When you tap **Connect**, pmosh signs in with the password one time and runs one command that adds the device's public key line to `~/.ssh/authorized_keys`:

- it makes `~/.ssh` (mode 700) and the file (mode 600) when they are missing, and otherwise only takes write access for group and others off them;
- it adds the line only when no line in the file holds that key, at the end of the file;
- no other line of the file is read back, moved or rewritten.

The server has to accept a password for that one sign-in. The password is not saved; from then on pmosh signs in with the key.

## Way 2: the key by hand

Leave **Password** empty, copy the public key under **More**, and add it as one line to `~/.ssh/authorized_keys` of the account on the server, the way you add any SSH key. Then tap **Connect**. This way works on a server that accepts keys only.

## The server's key

pmosh keeps the fingerprints of the server keys it has connected to, so a changed server key is detected.

## On more than one device

With the optional pmosh account (Sign in with Apple), your host, key rows, settings and SSH key follow you to your other iPhones and iPads through your own iCloud. Nothing requires an account. [Privacy](privacy.md) says what goes where.
