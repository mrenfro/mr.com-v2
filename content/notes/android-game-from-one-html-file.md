---
title: Turn a single-file HTML game into an Android app
date: 2026-12-16
summary: How Fairway Stakes runs as an Android app: one HTML file, a thin native wrapper, offline fonts, rewarded ads and the rules that keep a coin-wagering game a game.
tags: Web Development, Android, Game Development
---

Fairway Stakes is a head-to-head mobile golf game, and the whole game is one HTML file. Getting it onto an Android phone as a real app took less work than I expected. Here is the shape of it, plus a few decisions that surprised me. The project is on GitHub at [mrenfro/FairwayStakes](https://github.com/mrenfro/FairwayStakes).

## The architecture

- **The game** is a single `index.html` with its styles and script inside it.
- **The app** is a small Android project whose main screen is a full-screen WebView that loads that file from the app's own assets.
- **Fonts are bundled** instead of loaded from Google Fonts, so the game works with no internet connection at all.

Because the game is just a web page, I can open the same game in a desktop browser to play and test quickly, and then rebuild the Android app when I am happy with it. Editing the game means editing one file and pressing Run again in Android Studio.

## Progress stays on the phone

Coins, clubs, balls, outfits and chests are saved on the device. That keeps the app simple, with no accounts or servers, with one tradeoff: uninstalling the app or clearing its data resets progress.

## Offline means no online play, for now

In the web version, recorded-round matches and a leaderboard depend on shared online storage. A standalone app cannot reach that, so in the app every match is against a computer rival. Real multiplayer would need its own backend, and Firebase is a common choice for that.

## Rewarded ads through a bridge

The game earns coins from rewarded video ads. The page cannot show an ad itself, so the Android side exposes a small bridge, `window.AndroidAds`, that the page calls when the player taps "Watch ad". Two rules make it behave:

- **Coins are granted only after the viewer earns the reward**, not when they tap the button.
- **A consent form appears on first launch** where the law requires it (GDPR and some US states), and a setting in the app reopens it later.

The project ships using Google's **test** ad IDs, so you cannot accidentally earn or show real ads while developing. You swap in your own IDs only when you are ready to release.

## Keeping a wagering game a game

Players stake coins on matches, which is the whole idea. To keep it a game and not gambling, every currency is **earn-only**: no real-money purchases and no cash-outs. Keeping it that way is part of my release checklist.

## Getting to Google Play

A few practical things I would tell anyone doing this:

- The package ID is permanent once you upload, so pick it carefully.
- Raise `versionCode` for every upload.
- Prepare the store listing, content rating, data safety answers, icon, screenshots and privacy policy early. They take longer than the code.

The biggest lesson: a web game can be a real Android app with a wrapper of only a few files. If you can build it as a web page, you are most of the way there.
