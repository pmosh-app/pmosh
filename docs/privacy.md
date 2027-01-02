# Privacy: what the app sends, and to whom

This page says what pmosh sends, and to whom. The [App Store page](https://apps.apple.com/app/id6788939205) shows the privacy label "Data Not Linked to You", with two kinds of data: User Content (Customer Support) and Diagnostics (Other Diagnostic Data). Both are what a problem report carries.

## To your server, over SSH

- what you type and paste into a tab (its output comes back over the same connection);
- the photos you send with the camera and photos keys, and pictures you paste or drop into a tab, into `~/.pmosh/inbox`, with their paths typed at the prompt;
- the app's own small programs that list your Claude Code chats and models, run with the server's python3 each time and not installed;
- in the environment of each tab's tmux session, so that programs on your server can read them: `PMOSH_CLIENT` (the app's version, the device model and the iOS version), `PMOSH_REPORT_URL` (the address problem reports go to), and `PMOSH_REPORT_HOWTO` and `PMOSH_AGENT_GUIDE` (the addresses of two pages of pmosh's website); and the app's settings, in a tmux option of each tab's session (`@pmosh_settings`);
- when your server has no tmux and you tap **Put tmux there**: one file, tmux itself, an open-source program built from its unchanged 3.6b release and carried in the app. It is uploaded to `~/.pmosh/inbox` and moved from there to `~/.pmosh/bin/tmux`. Without the tap nothing is put there;
- when pmosh has no tmux for that kind of server but Homebrew is there and you tap **Install tmux**: the command `brew install tmux`, which runs on your server and leaves its output in `~/.pmosh/brew-install-tmux.log`;
- about every 12 seconds while a tab is connected, the last lines of pmosh's own log and its scroll timings, into tmux buffers on your server, and after each connect its last connects, into a tmux option there;
- for the password sign-in, the password once, and the device's public key line. See [Signing in](signing-in.md).

All of this goes over the app's SSH connection to the server you entered in setup. There is no pmosh service in between. The app keeps copies of the pictures, videos and pages that programs on your server showed in it, in its cache on the device.

## To pmosh's website, at each start

The app reads one small file from pmosh's website, which says where problem reports go. Like any web request, it reaches the website's host from your device's internet address.

## To the developer, only when you tap Send

A problem report leaves the phone only when you tap **Send**, whether you wrote it in Settings › Report a problem or a program in a tab drafted it. It carries what you or the program in the tab wrote in it, pmosh's version and build, the device model (such as `iPhone16,1`), the iOS version, the kind of connection (`ssh`) with its round-trip time and number of reconnects when the app has them, the kind of network the device is on (Wi-Fi, the cellular generation such as LTE or 5G, wired, VPN or offline, and whether iOS marks it metered or low-data), and, if you leave **Include pmosh's log** on, lines from the last 24,000 characters of pmosh's own log. From version 1.5.67 on these are only pmosh's own lines on connects, sizes and timings. They name your server's address, your user name there and your tabs' sessions; no other word of your server or your screen is in them. Every other line is left out before the report leaves the phone, and the report says only how many were left out. Versions before 1.5.67 send that part of the log whole. Some of its lines can also name file paths on your server, and some can repeat words from your server: the line and buttons a program puts on a tab and its answer to a press, names of pages and models, error messages, and in a rare case the first 14 characters of a terminal row. The log goes to the developer only when you tap **Send** with **Include pmosh's log** on.

The report goes over HTTPS to the developer's intake, where it is kept as a file: the report's text and fields, the time it arrived, and the User-Agent line of the program that sent it. Since 2026-12-27 it keeps, of pmosh's log, only the lines whose words are pmosh's or iOS's own: a line with a file path or with words from your server is dropped as the report arrives, before anything is written down, and only the number of dropped lines is kept. Your server's address, your user name there and a tab's session can still stand in the lines it keeps. The intake uses the internet address a report comes from to limit how many reports one address can send in an hour, and since 2026-12-13 it does not keep that address. Reports are not published.

## Your own iCloud, with the optional account

If you sign in with Apple, your host, port, username, tmux session name, key rows, settings and the fingerprints of your server keys are kept in iCloud key-value storage, and your SSH private key in iCloud Keychain. This is your own iCloud account; the developer cannot read it. Every feature works without the account.

## Apple

pmosh Pro is bought through the App Store, so Apple handles the payment. Handing a tab to another of your devices with Handoff goes through Apple's Handoff. The first use of the mic key can make iOS download Apple's speech model; the words are made on the device, and pmosh keeps no sound and sends none. The app's request for a rating is StoreKit's own. To decide when to ask, the app keeps three things in its own settings on the device, not in iCloud, not in the settings it writes to your server and not in its log: the first three calendar days on which a tab attached, how many times (up to 8) the app came to the foreground and a tab attached, and which version of the app asked. It asks after 3 such days and 8 such times, at most once for each version, and iOS decides whether its sheet is shown.

## The programs and the plugin in this repository

- `show` and `show-in-reply` write files under `~/.pmosh/outbox` on your server and a short escape to the pane's terminal; the app fetches the files over its own SSH connection. They send nothing to any other place, except that `show` fetches a picture from a web address (`http://` or `https://`) when you give it one.
- The plugin's hook prints one line of JSON for Claude Code. Once `pmosh-alert` is set up (it reads `~/.pmosh/alert.conf`), the hook also starts that program.
- `pmosh-alert` sends, at an event and only when you have set it up, a title with your server's short host name and one line with the tmux session's name and the kind of event, to the notification service you picked (ntfy, Pushover, or a command of your own). It sends nothing of the terminal's content, and nothing to the developer. See [Alerts on the lock screen](alerts-on-the-lock-screen.md).

## The plugin pmosh guide

The second plugin in this repository, `pmosh-guide` (its folder [directory-plugin](../directory-plugin/README.md)), is text only: it reads, stores and sends nothing. It has no hook, no program and no server. Its four skills explain: for them Claude runs no command, installs nothing, changes no file or setting and opens no web address. The commands that two of them show only print something, such as a version number, and you type them yourself.
