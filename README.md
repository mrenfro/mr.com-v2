# mr.com-v2

New website and personal portfolio for mattrenfro.com.

## Files

| File | Purpose |
|---|---|
| `index.html` | The whole site (HTML, CSS and JavaScript in one file) |
| `og-image.png` | Preview image shown when the link is shared (LinkedIn, Slack, etc.) |
| `robots.txt`, `sitemap.xml` | Search engine files |
| `.github/workflows/deploy.yml` | Uploads the site to DreamHost whenever `main` changes |

## Adding portfolio projects

Open `index.html`, find `var PROJECTS = [];` and add entries. The Portfolio section and its menu link stay hidden until the list has at least one entry.

```js
var PROJECTS = [
  { repo: 'my-repo', title: 'My Project', blurb: 'One or two sentences.',
    tags: ['PHP', 'MySQL'], category: 'Web', demo: 'https://example.com' },
  { title: 'Org Cleanup', blurb: 'Work that is not on GitHub.',
    tags: ['Flows', 'SOQL'], category: 'Salesforce', url: 'https://example.com/write-up' }
];
```

Entries with a `repo` also show the live star count, language and last-updated date from GitHub. Filter buttons appear automatically when there is more than one `category`.

## Deploying to DreamHost

Add these repository secrets (Settings > Secrets and variables > Actions):

- `DH_HOST`: server name, for example `mattrenfro.com`
- `DH_USER`: DreamHost shell username
- `DH_PATH`: web folder, for example `/home/USERNAME/mattrenfro.com`
- `DH_SSH_KEY`: private deploy key; put the matching public key in `~/.ssh/authorized_keys` on DreamHost

After that, every push to `main` uploads the site automatically.
