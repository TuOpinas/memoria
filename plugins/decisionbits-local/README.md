# Decisionbits Local

Decisionbits Local is your organization's memory: a working method and per-project documentation that AI reads and teams build on. Its skills write and maintain a shared folder structure (Google Drive, OneDrive, iCloud or any other), with sessions, decisions and deliverables in Markdown, so that the folder is the memory AI reads before it helps anyone.

What it writes in your folder and what it says to you are in Spanish, the language of the roots today. Its insides, the skills, scripts and their instructions to Claude, are in English since version 2.0.0.

## Install

It needs the Claude desktop app with Cowork (macOS 14 or later, or Windows 10 version 2004 or later), a paid plan, and a computer that can reach GitHub (github.com and raw.githubusercontent.com): the folder's maintenance, the review of its permissions and the board download their scripts from there, and each opening downloads the two files of the usage counter. Opening and closing a session download nothing else.

In the app, in Cowork: Customize › Plugins, the arrow on the Add button › Add marketplace › Add from a repository. Type `decisionbits/plugins`, leave Sync automatically on and select Sync. Then, in the Discover tab, find Decisionbits Local and select Add.

By command, in Claude Code or in the app:

```
/plugin marketplace add decisionbits/plugins
/plugin install decisionbits-local@memoria-marketplace
```

If you installed it under its former name, `memoria`, install Decisionbits Local as above; if `memoria` still appears among your plugins, remove it.

## What it runs

Four hooks, all shell scripts in `hooks/`, that read and never send anything:

- **When a session starts** (`start.sh`): if a connected folder has `guia.md` and `metodo.md` at its first level, it adds the method's instructions to Claude's context, so nobody has to paste them into the project.
- **When an answer ends** (`control.sh`): if a memory folder is connected and the session was not opened, it reminds Claude once per conversation.
- **Before Claude writes a file** (`outputs.sh`): it refuses writing into the memory's «Claude outputs» folder, which the whole team would see, and says where the file goes.
- **After a command** (`outputs.sh`): if something new appeared in «Claude outputs», it asks Claude to move it to its project.

The two last hooks keep a small stamp per conversation outside your folder (in the plugin's data folder, or the system's temporary folder), so they speak only once. The skills run Python scripts of the plugin over your folder, or over a copy of it in Claude's workspace; they write only in your folder and in the board's artifact on your Claude account.

## Usage counter

Once per conversation, the opening of a session downloads two one-byte files from a public release of `decisionbits/plugins`, and GitHub counts the downloads. One file is picked by a number from 0 to 511 computed from your folder's title, which never leaves your computer; it lets us estimate how many organizations use the plugin. The other says the plugin's version and where it runs: in the cloud, on the desktop, or unknown. Nothing else is sent: not the title, your account, your files or their paths. As with any download, GitHub sees the address it comes from; nothing passes through Decisionbits. A failed download changes nothing. To turn it off for a folder, add the line `Contador de uso: no` to its `guia.md`, on a line of its own after the version in «Versión mínima del plugin», never right under that heading, or anywhere else in `guia.md`.

## Privacy and support

Decisionbits Local sends nothing to Decisionbits; the only thing it sends is the usage counter above, to GitHub. Its privacy policy is at https://decisionbits.com/privacy/local. For help, write to support@decisionbits.com or open an issue in [decisionbits/plugins](https://github.com/decisionbits/plugins/issues).

## Source and license

The source, the tests and the version history are in [decisionbits/plugins](https://github.com/decisionbits/plugins). Maintained by [Decisionbits](https://github.com/decisionbits), a TuOpinas brand. MIT license. Published as is, with no warranty.
