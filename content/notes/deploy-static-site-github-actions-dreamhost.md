---
title: Deploy a static site from GitHub to DreamHost with GitHub Actions
date: 2026-12-16
summary: Push to main and your site updates in about a minute. A step-by-step setup using rsync over SSH, with the SSH key mistakes that cause "Permission denied (publickey)".
tags: DevOps, GitHub Actions, DreamHost
---

This site deploys itself. I commit a change to GitHub, and about a minute later it is live on DreamHost. No FTP, no dragging files around. Here is the setup, including the part that tripped me up.

## What you need

- A GitHub repository holding your site files
- A DreamHost account with **shell access** turned on for the user that owns the site
- About 15 minutes

## Step 1: Make a deploy key

On your own computer, create a key pair used only for this job:

```bash
ssh-keygen -t ed25519 -C "github-deploy" -f deploy_key -N ""
```

This creates `deploy_key` (private) and `deploy_key.pub` (public). Never paste the private key anywhere except the GitHub secret in step 3.

## Step 2: Let DreamHost accept the key

Log in to your DreamHost shell and append the **public** key to `~/.ssh/authorized_keys`. Then tighten permissions, because SSH silently ignores keys when these are too open:

```bash
chmod 700 ~/.ssh
chmod 600 ~/.ssh/authorized_keys
```

## Step 3: Add four repository secrets

In GitHub, open Settings, then Secrets and variables, then Actions, and add:

- `DH_HOST`: your server or domain name
- `DH_USER`: your DreamHost shell username
- `DH_PATH`: the web folder, for example `/home/USERNAME/example.com`
- `DH_SSH_KEY`: the full contents of the private key file

Keeping these as secrets means nothing sensitive ever lives in the repository, which matters if the repository is public.

## Step 4: Add the workflow

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to DreamHost
on:
  push:
    branches: [main]
  workflow_dispatch:

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Upload with rsync over SSH
        env:
          DH_HOST: ${{ secrets.DH_HOST }}
          DH_USER: ${{ secrets.DH_USER }}
          DH_PATH: ${{ secrets.DH_PATH }}
          DH_SSH_KEY: ${{ secrets.DH_SSH_KEY }}
        run: |
          install -m 700 -d ~/.ssh
          printf '%s\n' "$DH_SSH_KEY" | tr -d '\r' > ~/.ssh/deploy_key
          chmod 600 ~/.ssh/deploy_key
          ssh-keyscan -H "$DH_HOST" >> ~/.ssh/known_hosts 2>/dev/null
          rsync -rltvz --chmod=D755,F644 \
            --exclude='.git/' --exclude='.github/' --exclude='README.md' \
            -e "ssh -i ~/.ssh/deploy_key -o IdentitiesOnly=yes -o BatchMode=yes" \
            ./ "$DH_USER@$DH_HOST:$DH_PATH/"
```

A few details worth knowing:

- `tr -d '\r'` removes Windows line endings that sneak in when a key is pasted. A key with stray carriage returns looks fine but fails to load.
- `ssh-keyscan` records the server's identity so the job does not stop and ask whether to trust it.
- `BatchMode=yes` makes SSH fail immediately instead of waiting for a password nobody can type.
- The `--exclude` lines keep repository files, like the README, off your live site.

## If it says "Permission denied (publickey)"

This was my problem. The job log shows the key is fine, but the server refuses it. Check these in order:

1. The **public** key line is really in `~/.ssh/authorized_keys` on the server, as one unbroken line.
2. `~/.ssh` is `700` and `authorized_keys` is `600`.
3. Shell access is enabled for that DreamHost user.
4. The secret holds the private key, the whole file including the `BEGIN` and `END` lines.

Adding a failure-only step that prints the key fingerprint and a verbose login attempt makes this much faster to diagnose.

## Result

Every push to `main` now uploads only what changed, so deploys take seconds after the first one. If a deploy ever goes wrong, you can re-run it from the Actions tab, or fix the file and push again.
