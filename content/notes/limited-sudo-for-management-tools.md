---
title: Give a server management tool limited sudo, not root
date: 2026-12-16
summary: How my server dashboard gets only the access it needs: a dedicated user, key-only login and a short list of allowed commands.
tags: DevOps, Security, Linux
---

Any tool that manages your servers needs some power on them. The question is how much. When I built my Ubuntu server dashboard, I wanted it to be able to update packages and restart services without holding the keys to everything. (The full tool is described in [this note](/notes/manage-ubuntu-servers-from-one-dashboard/).) Here is the approach.

## The principle

Give a tool the least access it needs to do its job, and no more. If the tool or its credentials are ever compromised, that limit is what keeps a small problem small.

## What the dashboard adds to each server

A prepare script runs once per server. Using your normal account, it:

1. **Creates a dedicated user**, `serverdash`, that can only log in with the dashboard's own SSH key. The account is created without a password.
2. **Adds a sudo rule** that lets that user run `apt-get`, `snap`, `docker`, `reboot` and `systemctl start/stop/restart/reload`, and nothing else.
3. **Allows reading service logs**, so the dashboard can show why something failed.
4. **Checks its own work.** The last step logs in as the new user with the key and confirms sudo works, so you find out immediately if something is wrong.

You can re-run the script any time to change a server's permissions.

## An opt-in for more power

Some people want to run any command as root from the dashboard's Commands page. That is available, but only if you ask for it with a flag:

```bash
scripts/prepare-server.sh --full-sudo you@192.168.1.10
```

The default stays limited. Making the powerful option explicit, per server, means nobody ends up with broad access by accident, and you can switch a server back to limited by running the script again without the flag.

## Other small safeguards

- **One job at a time per server**, so two actions cannot collide.
- **Password sign-in** for the dashboard itself.
- **Updates go one server at a time** and stop at the first problem.

## What it does not remove

Limited does not mean harmless. A tool that can install packages and restart services is still powerful, so the machine running the dashboard and its SSH key deserve real care: keep it updated, do not expose it to the internet without protection, and back up and guard that key like any other credential.

## A habit worth copying

Whenever you write or install something that touches your servers, ask three questions: does it need its own account, can it use a key instead of a password, and can I list the exact commands it needs? Answering those usually takes a few minutes and removes most of the risk.
