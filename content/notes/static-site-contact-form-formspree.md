---
title: Add a contact form to a static site without a backend
date: 2026-12-16
summary: How to wire a plain HTML form to Formspree, add a spam trap, show success and error messages, and keep it working with JavaScript turned off.
tags: Web Development, JavaScript, Forms
---

A static site has no server of its own, so it cannot receive a form submission. The fix is a form service that does that part for you. I use Formspree. Here is how the form on this site is put together.

## Step 1: Create the endpoint

Sign up at Formspree, create a form, and copy its address. It looks like `https://formspree.io/f/yourformid`. Formspree emails you each submission and asks you to confirm your email address the first time.

## Step 2: Start with plain HTML

Build the form so it works with no JavaScript at all:

```html
<form id="contact-form" action="https://formspree.io/f/yourformid" method="POST" novalidate>
  <label>Name <input name="name" required></label>
  <label>Email <input name="email" type="email" required></label>
  <label>Message <textarea name="message" required></textarea></label>
  <input type="text" name="_gotcha" tabindex="-1" autocomplete="off" style="display:none">
  <button type="submit">Send</button>
</form>
```

If a visitor's browser blocks scripts, the form still submits to Formspree. That is the safety net.

## Step 3: Add a spam trap

The hidden `_gotcha` field is a honeypot. People never see it, but simple bots fill in every field. Formspree discards submissions where it has a value. In my own script I also check it first and quietly pretend success, so a bot gets no signal that it was caught.

## Step 4: Upgrade it with JavaScript

With a script, you can check the fields, send the form in the background, and show a message without leaving the page:

```javascript
var form = document.getElementById('contact-form');
form.addEventListener('submit', function (e) {
  e.preventDefault();
  if (form.elements._gotcha.value) return;   // a bot filled the trap

  var data = Object.fromEntries(new FormData(form));
  fetch(form.action, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
    body: JSON.stringify(data)
  })
    .then(function (r) {
      if (!r.ok) throw new Error(r.status);
      form.reset();
      alert('Thanks, your message was sent.');
    })
    .catch(function () {
      alert('Sorry, that did not send. Please try again or email me directly.');
    });
});
```

In a real page, show the message inside the page instead of an alert, and disable the button while sending so nobody submits twice.

## Two small touches that help

- **A custom subject line.** Formspree uses a field named `_subject` as the email's subject. I set it from the form, for example `[Salesforce] Question about flows`, so my inbox sorts itself.
- **A mail fallback.** If the endpoint ever stops working, opening the visitor's email program with a pre-filled message is better than a broken form.

## Don't forget

- Test it yourself after publishing. Send one message and click the confirmation link Formspree emails you.
- Check your spam folder the first time.
- If you replace your page file later, make sure the form tag keeps its `id`. A script that looks the form up by `id` will fail silently if the `id` is gone, and the rest of the page's script can stop with it.

That last one bit me once, and it is the kind of thing that looks fine until the menu or the form stops responding.
