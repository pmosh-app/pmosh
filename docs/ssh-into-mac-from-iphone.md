# SSH into a Mac from an iPhone: turn on Remote Login, find the address, and reach it away from home

To SSH into a Mac from an iPhone, turn on Remote Login on the Mac, find its address, and connect with an SSH client. At home the address is the Mac's local one; away from home you reach it through a VPN such as the Tailscale app, or through a port you forward on your router. pmosh is the iPhone client that turns each tmux session on the Mac into a tab.

## Turn on Remote Login on the Mac

Remote Login is the Mac's SSH server. Apple's guide says:

1. On your Mac, choose Apple menu > System Settings, click General in the sidebar, then click Sharing. You may need to scroll down.
2. Click the info button next to Remote Login, then turn on Remote Login.
3. Under "Allow access for," choose All users, or Only these users and pick the accounts that may log in remotely.

Apple's page says turning on Remote Login lets you "access your Mac from another computer using SSH (Secure Shell Protocol) or SFTP." Below the "Remote Login: On" indicator the panel shows the ssh command to use, which is the address and account to type on the phone.

The basic command on a computer is `ssh username@hostname`, where the hostname can be an IP address or a domain name. On the phone you type the same two things into the app's fields instead of one command.

## Find the address

On the Mac, open System Settings, click Wi-Fi, then Details next to the network you are on, then TCP/IP. On a home network it usually starts with 192.168 or 10. In Terminal, `ipconfig getifaddr en0` prints it on most Macs. This address works while the phone is on the same network.

## Away from home

A local address does not reach the Mac from across the internet. Two ways to fix that:

- **A VPN.** The Tailscale app puts the Mac and the phone on one private network over WireGuard, with no port opened on your router. You install it on both and sign in, and it gives the Mac a private address that works from anywhere. For most people this is the simpler of the two.
- **Port forwarding on the router.** Forward an external port to the Mac's port 22, and connect to your public address. This works without a VPN but exposes the port to the internet, so use a key and not only a password.

## Connect from the iPhone with pmosh

pmosh needs a server with SSH and tmux. macOS does not come with tmux. The app puts it there with one tap, as one file under your home folder, with no root. To install it yourself: `brew install tmux` on a Mac with Homebrew.

1. Install [pmosh from the App Store](https://apps.apple.com/app/id6788939205).
2. In the setup form, type the Mac's address in Host and your account in Username. The row More holds the Port, for an SSH server that does not use 22.
3. Type the account's password once, or add the key under More to `~/.ssh/authorized_keys` on the Mac. pmosh makes an ed25519 key pair on the phone and keeps its private key in the iOS Keychain; the password is used once to add the device's key and is never saved.
4. Tap Connect. The first tab is that tmux session.

Each tmux session on the Mac is then a tab. You swipe from tab to tab, and a session keeps running on the Mac when the phone sleeps or loses its connection; a tab whose connection iOS dropped connects again by itself. When the program in another tab has printed for 2 seconds or more and then stops for 3, or rings the terminal bell, that tab's number turns amber.

pmosh is $3.99 a month, $29.99 a year, or $39.99 once. A plain SSH client also reaches the Mac; pmosh is what makes the Mac's sessions into tabs you can tell apart at a glance.

More: [Signing in: the password once, then the key](signing-in.md) · [Claude Code from phone to computer: reach the agent on your own machine](claude-code-from-phone-to-computer.md)
