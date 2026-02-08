# `firefox-tabs-to-gmail`

Dumps all open (unpinned) Firefox tabs into emails to myself. It's not going to be public, it's for my personal use only.

Firefox runs on Wayland (Hyprland). The email target is Gmail.com.

There is one email per tab. The tab title becomes the subject, and the URL goes in the message body.

## Usage example

```
./extract_firefox_tabs.py | ./dump_to_gmail.sh you@example.com
```

## Firefox data extraction

We parse Firefox's `sessionstore` (robust, local, no extensions) with `./extract_firefox_tabs.py`.

How? Firefox keeps current window/session state in your profile's `sessionstore-backups/` (files like `recovery.jsonlz4` / `recovery.baklz4`).

We output a JSON like (default: stdout, or use `-o ./firefox-tabs.json`):

```json
[
  {
    "title": "Wikipedia, the free encyclopedia",
    "url": "https://en.wikipedia.org/wiki/Main_Page"
  },
  {
    "title": "Sarah Mullally - Wikipedia",
    "url": "https://en.wikipedia.org/wiki/Sarah_Mullally"
  },
  {
    "title": "Anglicanism - Wikipedia",
    "url": "https://en.wikipedia.org/wiki/Anglicanism"
  }
]
```

## Gmail data dump

We use `wtype` to create the emails. The assumption is that Gmail.com is open in the browser and the window is focused. This way, we don't need OAuth2, tools like `imapsync`, etc. Keep it simple.

For each title + URL pair, do this (there's a short sleep, like 0.5s, between list items):

- first, type `c` to create a new message,
- then the recipient address (myself),
- then `<TAB>` to accept the recipient,
- then `<TAB>` to move to the Subject field,
- then the subject (title),
- then `<TAB>` to move to the message body,
- then the URL,
- then send Ctrl+Enter,
- and sleep for ~3 seconds.

It's a little silly, but it works.
