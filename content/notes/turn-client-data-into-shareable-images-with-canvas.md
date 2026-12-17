---
title: Turn client data into shareable images with the Canvas API
date: 2026-12-16
summary: How Gainboard draws branded Instagram and TikTok posts in the browser from check-in data, and how client approval keeps sharing respectful.
tags: JavaScript, Canvas, Web Development
---

Fitness coaches have a steady stream of real results from their clients, but turning a weigh-in into a good-looking post takes time. Gainboard does that step automatically: it draws a branded image from a client's check-in data, right in the browser. The project is on GitHub at [mrenfro/gainboard](https://github.com/mrenfro/gainboard). This note covers the drawing part and the consent part.

## Drawing the image with Canvas

The HTML Canvas API lets you draw shapes, text and photos onto a pixel surface with JavaScript, then save the result as an image. For a social post that means:

1. **Pick the size.** A feed post is 1080 by 1350 pixels. A story is 1080 by 1920.
2. **Fill the background** with the coach's brand color.
3. **Draw the content.** For a milestone post, a big number such as the change in weight, the time it took, and a small line chart of the check-ins. For a before and after post, two photos side by side with labels. For a consistency post, a grid of weekly squares showing workouts.
4. **Add the coach's handle and name** along the bottom.
5. **Export** the canvas as an image.

A story is made by drawing the finished post onto a taller canvas and adding the coach's call to action underneath, so there is one set of drawing code for both formats.

## Details that make it look right

- **Load fonts before drawing.** Canvas will happily draw text in a fallback font if your web font is not ready yet. Waiting for the fonts to load first avoids a post that looks different on every device.
- **Fit text to its space.** Measure the text and reduce the size until it fits, so a long number never runs off the edge.
- **Choose readable text colors automatically.** The code checks how light the background is and picks dark or white text, so any brand color works.
- **Crop photos to fill.** Photos are scaled and centered so they cover their box without stretching.

## Sharing with permission

Posting a client's body and progress is personal, so the app builds consent in:

- **Clients do not need an account.** Each gets a private link where they log their weight, workouts and photos, and choose whether their coach may share their progress.
- **The coach cannot save a post until sharing is approved.**
- **Ask for approval first.** The coach can send the client the exact image and caption. The client taps to approve, or asks for changes with a note.
- **Batch save.** Once posts are approved, the coach can save them all at once, with a text file of captions.

## The rest of the app

Behind the drawing sits a Node.js and SQLite server that stores coach accounts, check-ins and photos, and the same web app is packaged for iPhone and Android with Capacitor. Most of what makes it useful, though, is the small step in the middle: turning numbers into something a person is proud to post.
