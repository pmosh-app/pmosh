# pmosh and the other ways to reach a coding agent from an iPhone

There are several ways to reach a coding agent that runs on your own computer or server from an iPhone. The table sets them side by side. Each cell of another maker's row is that maker's own words, quoted from its own pages, read on 2026-12-13; the addresses are under the table. A cell that the pages read did not answer says so. Prices are the ones on those pages, in US dollars.

| | How it connects | What runs on your server | Price | Alerts while the phone is locked | Open source |
|---|---|---|---|---|---|
| **pmosh** | SSH from the app to your server; each tmux session is a tab, attached with tmux's control mode | an SSH server and tmux; python3 for the chats and models panels; optionally the programs and the plugin in this repository | two tabs free; pmosh Pro $3.99 a month or $29.99 a year, with a 7-day free trial | none | the app: no; the programs and the plugin in this repository: yes (MIT) |
| **Remote Control** (Anthropic) | "Your local Claude Code session makes outbound HTTPS requests only and never opens inbound ports on your machine"; "All traffic travels through the Anthropic API over TLS" | "a Claude Code session running on your machine"; "When you start Remote Control, it registers with the Anthropic API and polls for work." | "available on Pro, Max, Ultra, Team, and Enterprise plans. API keys are not supported." | "When Remote Control is active, Claude can send push notifications to your phone." | not stated on the page read |
| **Happy** | the `happy` program: "Then it encrypts this information and sends it to a server."; the mobile app "gets the encrypted data from the server"; "Self-hostable - Run your own relay server" | the `happy` program: "This runs on your computer. It starts Claude Code and watches what it does." | "Yes, free. Voice has a free tier with limits and an optional subscription." | "Get push notifications when Claude Code needs your input" | "Open source (MIT)" |
| **Moshi** | "Moshi connects directly to your own Mac, Linux machine, WSL box, or VPS over SSH, Mosh, or ET. There’s no session relay" | "You don’t need a wrapper command or host daemon"; "Install moshi-hook on your machine to add structured agent context" | "Free — a complete terminal. No account, no card."; "$89.99 billed yearly"; the pricing page's title: "Pro from $14.99/mo" | "push notifications, free forever"; "Lock Screen & Watch Live Activity, Dynamic Island, Apple Watch" | not stated on the pages read |
| **Blink Shell**, a general SSH app, with tmux on the server | "Mosh & SSH clients for iOS" | "Make sure you have ssh set up on your desired destination."; for Mosh: "To use Mosh you must install it on the server." | "Get 2 weeks free. Then just $19.99/year." | its setting "Notification on background shell": "Display an alert when a BEL is received if the terminal is in the background or out of focus."; "When Blink is sent to the background the system can kill the remote connection after some time." | "Open Source" is in its list of features |

What pmosh has: each tmux session on your server is a tab, the number of a tab that waits for you turns amber, Claude Code chats and models are a swipe from the edge, and the connection is plain SSH to a server you run. What pmosh lacks: it has no alert of any kind while the phone is locked, no Mosh connection, no app for Android, and the app is not open source.

## The pages read

- pmosh: its App Store page, <https://apps.apple.com/app/id6788939205>
- Remote Control: <https://code.claude.com/docs/en/remote-control>
- Happy: <https://happy.engineering/docs/faq/> and <https://happy.engineering/docs/how-it-works/> (these pages describe the `happy` program, which they say "is in maintenance mode"; the maker's front page, <https://happy.engineering/>, is titled "Happy — All-in-one workspace for you, your agents, and your team" and links a "Desktop app" and a "Claude Code mobile app")
- Moshi: <https://getmoshi.app/> and <https://getmoshi.app/pricing>
- Blink Shell: <https://blink.sh/>, <https://docs.blink.sh/> (its Quick Start), <https://docs.blink.sh/advanced/advanced-mosh> and <https://docs.blink.sh/basics/notifications>

pmosh is not made by, endorsed by or partnered with Anthropic, OpenAI or the makers of the other products named here. Each name is its owner's.
