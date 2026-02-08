# `firefox-tabs-to-gmail`

Dumps all open (unpinned) Firefox tabs into emails to myself. It's not going to be public, it's for my personal use only.

Firefox runs on Wayland (Hyprland). The email target is Gmail.com.

There is one email per tab. The tab title becomes the subject, and the URL goes in the message body.

## Firefox data extraction

We parse Firefox's `sessionstore` (robust, local, no extensions).

Firefox keeps current window/session state in your profile's `sessionstore-backups/` (files like `recovery.jsonlz4` / `recovery.baklz4`).

> TODO: any better ideas?

> TODO: write the Bash script to save the pairs to a local minimal JSON file for inspection.

## Gmail data dump

We use `wtype` to create the emails. The assumption is that Gmail.com is open in the browser and the window is focused. This way, we don't need OAuth2, tools like `imapsync`, etc. Keep it simple.

For each title + URL pair, do this (add a short sleep, like 0.2s, before each item):

- first, type `c` to create a new message,
- then the recipient address (myself),
- then `<TAB>` to move to the Subject field,
- then the subject (title),
- then `<TAB>` to move to the message body,
- then the URL,
- then send Ctrl+Enter,
- and sleep for ~3 seconds.

It's a little silly, but it should work.

> TODO: write the Bash script.
