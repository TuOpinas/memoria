# Decisionbits Local

Decisionbits Local is your organization's memory: a working method and per-project documentation that AI reads and teams build on. Its skills write and maintain a shared folder structure (Google Drive, OneDrive, iCloud or any other), with sessions, decisions and deliverables in Markdown, so that the folder is the memory AI reads before it helps anyone.

What it writes in your folder is in Spanish. Since version 2.0.0 the skills have English names, and their text is moving to English; `review` and `development` already are.

## Install

It needs the Claude desktop app with Cowork (macOS 14 or later, or Windows 10 version 2004 or later), a paid plan, and a computer that can reach GitHub (github.com and raw.githubusercontent.com), from which sessions download their scripts.

In the app, in Cowork: Customize › Plugins, the arrow on the Add button › Add marketplace › Add from a repository. Type `decisionbits/plugins`, leave Sync automatically on and select Sync. Then, in the Discover tab, find Decisionbits Local and select Add.

By command, in Claude Code or in the app:

```
/plugin marketplace add decisionbits/plugins
/plugin install decisionbits-local@memoria-marketplace
```

If you installed it under its former name, `memoria`, install Decisionbits Local as above; if `memoria` still appears among your plugins, remove it.

## Source and license

The source, the tests and the version history are in [decisionbits/plugins](https://github.com/decisionbits/plugins), where issues are welcome. Maintained by [Decisionbits](https://github.com/decisionbits), a TuOpinas brand. MIT license. Published as is, with no support and no warranty.
