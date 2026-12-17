---
title: Build an offline encrypted vault with the Web Crypto API
date: 2026-12-16
summary: How my Card Vault encrypts data in the browser with a master password, works with no network, and why "no password recovery" is a design decision.
tags: Security, JavaScript, Web Development
---

I wanted somewhere to keep card details and logins that was private, simple and entirely under my control: no accounts, no servers, no cloud sync. So I built Card Vault, a small app that encrypts everything on the device with a master password. The code is on GitHub at [mrenfro/CardVault](https://github.com/mrenfro/CardVault). Here is how it works and the choices behind it.

## Encryption in the browser

Modern browsers include the Web Crypto API, so you do not need a library to do this properly. The recipe the app uses:

1. **Derive a key from the password.** The master password goes through PBKDF2 with SHA-256, 600,000 iterations and a random 16-byte salt. The slow, repeated hashing makes guessing passwords expensive.
2. **Encrypt with AES-256-GCM.** GCM both encrypts and checks integrity, so a wrong password or tampered data fails to decrypt instead of producing garbage.
3. **Store only ciphertext.** What is saved on the device is the encrypted blob plus the salt and a per-save random value. The password and the key are never stored.

Opening the vault is the same steps in reverse. If the decrypt step throws, the password was wrong.

One practical note: the Web Crypto API only works on secure pages, so serve a web version over HTTPS or from `localhost`.

## No network on purpose

A vault that can phone home is a vault that can leak. Two layers keep this one offline:

- The web page sets a strict Content-Security-Policy that blocks all outgoing requests.
- The Android app does not ask for the `INTERNET` permission at all.

## Small details that matter

- **Auto-lock** after two minutes idle, and whenever the app goes to the background.
- **Clipboard clearing.** Anything you copy is cleared after 30 seconds. On Android it is also marked sensitive so it does not show up in clipboard previews.
- **Screenshot protection on Android.** The app blocks screenshots and the recent-apps preview, and turns off cloud backup and device transfer for its data.
- **Encrypted backups.** You can export the vault as a JSON file that is still encrypted, and restore from it later.

## Why there is no recovery

If you forget the master password, the data cannot be opened. That is not a missing feature. Any recovery mechanism, such as a reset email or a stored hint that unlocks the data, is a second way in, and a second way in is something an attacker can also use. For a vault with no server, the honest design is: your password or nothing. The app says so plainly when you create the vault, so nobody is surprised later.

The flip side is that backups matter. Export one, and keep it somewhere safe.

## The structure

The whole app lives in one HTML file. A web version runs as an installable offline app, and the Android version wraps the same file, so there is one source to maintain. The README notes that the Android copy must always match the web copy.
