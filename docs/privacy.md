# Privacy: what the app sends, and to whom

The App Store text of pmosh says, in its privacy paragraph:

> Privacy: pmosh does not collect analytics or usage data. It connects to the server you enter in setup and, at each start, reads from pmosh's website where problem reports go. Nothing is sent to the developer unless you tap Send on a problem report (from Settings, or one a program in a tab drafts), which carries its text and, if you leave the option on, pmosh's own connection log — never what is on your screen. The optional account syncs through your own iCloud, which we cannot read.

The App Store page shows the privacy label "Data Not Collected". This page lists each thing the app sends, and where it goes.

## To your server, over SSH

- what you type and paste into a tab (its output comes back over the same connection);
- the photos you send with the camera and photos keys, and pictures you paste or drop into a tab, into `~/.pmosh/inbox`, with their paths typed at the prompt;
- the app's own small programs that list your Claude Code chats and models, run with the server's python3 each time and not installed;
- in the environment of each tab's tmux session, so that programs on your server can read them: `PMOSH_CLIENT` (the app's version, the device model and the iOS version), `PMOSH_REPORT_URL` (the address problem reports go to), and `PMOSH_REPORT_HOWTO` and `PMOSH_AGENT_GUIDE` (the addresses of two pages of pmosh's website); and the app's settings, in a tmux option of each tab's session (`@pmosh_settings`);
- for the password sign-in, the password once, and the device's public key line. See [Signing in](signing-in.md).

All of this goes over the app's SSH connection to the server you entered in setup. There is no pmosh service in between.

## To pmosh's website, at each start

The app reads one small file from pmosh's website, which says where problem reports go. Like any web request, it reaches the website's host from your device's internet address.

## To the developer, only when you tap Send

A problem report leaves the phone only when you tap **Send**, whether you wrote it in Settings › Report a problem or a program in a tab drafted it. It carries what you or the program in the tab wrote in it, pmosh's version and build, the device model (such as `iPhone16,1`), the iOS version, the kind of connection (`ssh`) with its round-trip time and number of reconnects when the app has them, the kind of network the device is on (Wi-Fi, the cellular generation such as LTE or 5G, wired, VPN or offline, and whether iOS marks it metered or low-data), and, if you leave the option on, the last 24,000 characters of pmosh's own log: its lines on connects, sizes and timings, some of which name your server's address and a tab's session.

The report goes over HTTPS to the developer's intake, where it is kept as a file: the report's text and fields, the time it arrived, and the User-Agent line of the program that sent it. The intake uses the internet address a report comes from to limit how many reports one address can send in an hour, and since 2026-12-13 it does not keep that address. Reports are not published.

## Your own iCloud, with the optional account

If you sign in with Apple, your host, port, username, tmux session name, key rows, settings and the fingerprints of your server keys are kept in iCloud key-value storage, and your SSH private key in iCloud Keychain. This is your own iCloud account; the developer cannot read it. Every feature works without the account.

## Apple

pmosh Pro is bought through the App Store, so Apple handles the payment. Handing a tab to another of your devices with Handoff goes through Apple's Handoff. The app's request for a rating is StoreKit's own. To decide when to ask, the app keeps three things in its own settings on the device, not in iCloud, not in the settings it writes to your server and not in its log: the first three calendar days on which a tab attached, how many times (up to 8) the app came to the foreground and a tab attached, and which version of the app asked. It asks after 3 such days and 8 such times, at most once for each version, and iOS decides whether its sheet is shown.

## The programs and the plugin in this repository

- `show` and `show-in-reply` write files under `~/.pmosh/outbox` on your server and a short escape to the pane's terminal; the app fetches the files over its own SSH connection. They send nothing to any other place, except that `show` fetches a picture from a web address (`http://` or `https://`) when you give it one.
- The plugin's hook prints one line of JSON for Claude Code. Once `pmosh-alert` is set up (it reads `~/.pmosh/alert.conf`), the hook also starts that program.
- `pmosh-alert` sends, at an event and only when you have set it up, a title with your server's short host name and one line with the tmux session's name and the kind of event, to the notification service you picked (ntfy, Pushover, or a command of your own). It sends nothing of the terminal's content, and nothing to the developer. See [Alerts on the lock screen](alerts-on-the-lock-screen.md).

## The plugin pmosh guide

The second plugin in this repository, `pmosh-guide` (its folder [directory-plugin](../directory-plugin/README.md)), is text only: it reads, stores and sends nothing. It has no hook, no program and no server. Its four skills hold instructions for Claude Code, and a command that one of them names runs only when Claude Code runs it, under the same permission rules as any other command.
