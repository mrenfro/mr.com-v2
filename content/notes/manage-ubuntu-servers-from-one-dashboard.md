---
title: Manage all your Ubuntu servers from one web page over SSH
date: 2026-12-16
summary: Why I built a small dashboard that updates, checks and runs commands on every Ubuntu server at once, and how it differs from Webmin.
tags: DevOps, Ubuntu, Python
---

If you run more than a couple of Ubuntu servers, the same chores repeat: check for updates, read the security fixes, reboot when needed, make sure services came back. Logging in to each machine gets old quickly. I built a small dashboard to do those chores for all of them from one page.

## What it is

Server Dashboard is a Python web app (Starlette) that runs on a separate machine, such as a PC, a Raspberry Pi or a small VM. It reaches your servers over SSH. The only things added to each server are one user account and a sudo rule. There is no agent running on the servers.

The source is on GitHub: [mrenfro/server-dashboard](https://github.com/mrenfro/server-dashboard).

## What it does

- **Status at a glance.** For each server: online or not, CPU, memory and disk use, uptime, Ubuntu version, how many updates are waiting (security fixes counted separately) and whether a reboot is needed.
- **Updates.** Check for or install updates on one server or all of them, including security fixes only, and see exactly which packages will change.
- **Apps.** Install from apt or Snap on several servers at once, or start Docker containers from templates.
- **Security checklist.** Side by side for every server: SSH password and root login, firewall, fail2ban, automatic security updates, failed services and open ports.
- **Commands.** Run one command on every server you pick and read each server's output side by side.
- **Alerts.** Notifications to your phone or inbox when a server stops responding, a disk fills up, a service stops or an update fails.

## The part I care about most: updating safely

Automatic updates run on the days and time you choose, and they go **one server at a time**. After each server the dashboard reboots it if needed, waits for it to come back, and checks that its services are running again. It **stops at the first problem**, so one bad update cannot take down every server at once.

That ordering matters more than any single feature. Updating everything in parallel is faster, but if an update goes wrong you find out when all of it is broken.

## Webmin or this dashboard?

I use both. Webmin is excellent when you want to go deep on one server. This dashboard is for anything you want to do to all of them. They do not compete, and the dashboard even has a button that opens each server's Webmin.

## What you need

- A machine for the dashboard with Python 3.10 or newer and the OpenSSH client
- Servers running Ubuntu 20.04 or newer, with an account you can already SSH into that has sudo

Automatic updates and alerts only run while the dashboard is running, so put it on something that stays on.

## Setup in short

An install script creates the dashboard's own SSH key and asks you to choose a sign-in password. Then you run one prepare script per server, which creates the dedicated user and the sudo rule and checks that everything works. After that you add the server in the web page and press Test.

I wrote more about why that sudo rule is limited in [a separate note](/notes/limited-sudo-for-management-tools/).
