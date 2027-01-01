# Smigle lagom

[![Test and release](https://github.com/ceso/smigle-lagom/actions/workflows/release.yml/badge.svg?branch=main)](https://github.com/ceso/smigle-lagom/actions/workflows/release.yml)

## Overview

Smigle lagom is a minimalist Hugo theme focused on simplicity, performance, and privacy. It was created as a streamlined alternative to the original [Smigle](https://gitlab.com/ian-s-mcb/smigle-hugo-theme) theme, removing unnecessary elements while maintaining the core principles of being lightweight with no JavaScript (except for a script insisting to NOT use JavaScript, but it's disabled by default. You need to enable it) or tracking.

### Core Principles

* **No JavaScript** - Pure HTML and CSS. The only exception is a [nag](#javascript-nag) that tells visitors to NOT use JavaScript, disabled by default
* **No Tracking** - No Google analytics, cookies, or any user tracking
* **No External Dependencies** - No external fonts, comment sections, or CDN resources (only the `youtube` shortcode loads a thumbnail from YouTube)
* **Minimal Design** - Focus on content without distractions

## Features

### Key Differences from Original Smigle-Lite

Smigle lagom streamlines the original theme by:

* [Shortcodes](#shortcodes): `big_text`, `image`, `notice`, `terminal` and `youtube`
* [Wiki layout](#wiki-pages) with a sidebar
* Table of contents of every post, drawn as a text tree
* Optional [nag](#javascript-nag) against JavaScript, from [disable-javascript.org](https://disable-javascript.org)
* Self-Customizations for my usage

### Theme Structure

```
smigle-lagom/
├── archetypes/         # Template files for new content
├── example-site/       # Demo site with example content
├── layouts/            # Hugo template files
│   ├── _default/       # Base template and default pages
│   ├── _partials/      # Header, footer, table of contents, etc.
│   ├── _shortcodes/    # Shortcodes
│   ├── categories/     # Category pages
│   ├── posts/          # Blog posts
│   ├── shortcodes/     # Shortcode image
│   ├── tags/           # Tag pages
│   ├── wiki/           # Wiki pages
│   └── all.html        # Generic template for any other page
├── static/             # CSS, images and scripts
├── tests/              # Tests of the theme
├── example-config.yaml # Example configuration
└── theme.toml          # Theme information
```

## Requirements

Hugo 0.158.0 or newer. The theme is tested with 0.158.0 and 0.172.4.

## Installation

### As a Git Submodule (Recommended)

From the root of your Hugo site:

```bash
git submodule add https://github.com/ceso/smigle-lagom themes/smigle-lagom
```

Then, update your site's configuration file to use the theme:

```yaml
# hugo.yaml
theme: smigle-lagom
```

Or for TOML:

```toml
# hugo.toml
theme = "smigle-lagom"
```

### Direct Download

1. Download the [latest release](https://github.com/ceso/smigle-lagom/releases/latest)
2. Extract into your site's `themes` directory
3. Update your site's configuration file as shown above

## Quick Start Guide

### Creating a New Site with Smigle lagom

```bash
# Create a new Hugo site
hugo new site mysite --format yaml
cd mysite

# Add theme
git init
git submodule add https://github.com/ceso/smigle-lagom themes/smigle-lagom

# Set the theme and the section listed on the homepage
cat >> hugo.yaml << 'EOF'
theme: smigle-lagom
params:
  mainSections:
  - posts
EOF

# Create a new post
hugo new content content/posts/my-first-post.md

# Start development server, including drafts
hugo server --buildDrafts
```

### Running the Example Site

To see a demo of the theme:

```bash
git clone https://github.com/ceso/smigle-lagom
cd smigle-lagom/example-site
hugo server --themesDir ../.. --theme smigle-lagom
```

Then visit [http://localhost:1313](http://localhost:1313) in your browser.

## Configuration Reference

Smigle lagom offers extensive configuration options to customize your site. Below is a complete reference.

### Basic Configuration

```yaml
baseURL: localhost  # Your site's base URL
locale: en-gb  # Language code for your site
title: Site Title  # Your site's title
theme: smigle-lagom  # Theme name

pagination:
  pagerSize: 10  # Number of posts per page
```

### Menu Configuration

Configure the main navigation menu that appears at the top of your site:

```yaml
menu:
  main:
  - identifier: home  # Unique identifier for the menu item
    name: Home  # Display name
    url: /  # URL path
    weight: 1  # Order in menu (lower values appear first)
  - identifier: about
    name: About
    url: /about/
    weight: 2
  - identifier: posts
    name: Posts
    url: /posts/
    weight: 3
  - identifier: categories
    name: Categories
    url: /categories/
    weight: 5
  - identifier: tags
    name: Tags
    url: /tags/
    weight: 6
```

### Theme Parameters

Smigle lagom provides several customization parameters:

```yaml
params:
  # Site description (appears in metadata)
  description: "This is the example site description. From Configuration"

  # Text below the site title
  subtitle: "Description about Blog Author"

  # Name in the copyright of the footer
  author: "Blog Author"

  # Sections listed on the homepage and in the latest posts
  mainSections:
  - posts

  # Logo of the header and SVG icon of the site, inside static/
  brandIconFile: "images/logo.svg"

  # Extra CSS files, inside static/
  customStylesheets:
  - css/custom.css

  # Nag that tells visitors to NOT use JavaScript
  javascriptNag:
    enabled: false  # Enable/disable the nag
    messageFile: "static/files/disable-javascript.html"  # Optional message, path from the root of the site

  # Latest posts section below every post
  latest:
    enabled: true  # Enable/disable latest posts section
    count: 3  # Number of posts to display

  # Content license information (appears in footer)
  license:
    name: CC BY-SA 4.0
    url: https://creativecommons.org/licenses/by-sa/4.0/#main-content-marker

  # Date format configurations
  abbrDateFmt: "01/02"  # Abbreviated date format for lists
  dateFmt: "06/01/02"  # Full date format for post meta
  timeFmt: "15:04"  # Time shown after the date, only for posts with a time

  # Social links (appears in footer)
  social:
  - name: GitHub
    url: https://github.com/ceso/smigle-lagom
  - name: "RSS"
    url: /index.xml

  # Post navigation options
  post_nav:
    enabled: true  # Enable/disable previous/next navigation
    show_title: false  # Show post titles in navigation
```

All of them are optional, but without `mainSections` the homepage lists no posts.

#### Site Icons

`brandIconFile` only changes the logo and the SVG icon. The theme also has its own PNG icons, and browsers can choose those. To replace them, add files with the same name to your site:

* `static/images/favicon-16x16.png`
* `static/images/favicon-32x32.png`
* `static/images/apple-touch-icon.png`
* `static/images/safari-pinned-tab.svg`

#### JavaScript Nag

The theme has no JavaScript and no option to add it. The only exception is this nag from [disable-javascript.org](https://disable-javascript.org), which tells visitors to NOT use JavaScript. It's disabled by default. To enable it, set `javascriptNag.enabled` to `true`.

When the visitor has JavaScript enabled and goes to another tab, the title and the icon of the tab change to something embarrassing. When they come back, a message recommends disabling JavaScript. `javascriptNag.messageFile` replaces that message with your own HTML file.

#### Date Format Reference

The date format uses Go's time formatting syntax:

- `01`: Month (numeric)
- `02`: Day (numeric)
- `06`: Year (2-digit)
- `2006`: Year (4-digit)
- `Jan`: Month (abbreviated)
- `January`: Month (full name)
- `15:04`: Hour (24-hour) and minutes

Examples:
- `"01/02"` becomes "07/15" for July 15
- `"06/01/02"` becomes "23/07/15" for July 15, 2023
- `"January 2, 2006"` becomes "July 15, 2023"

With `timeFmt`, a post with `date: 2023-07-15T10:00:00` also shows its time. A post with only a date, or with a time of exactly `00:00:00`, shows only the date.

### Taxonomies Configuration

Configure how content is categorized:

```yaml
taxonomies:
  tags: tags  # URL will be /tags/tag-name/
  category: categories  # URL will be /categories/category-name/
```

You can add custom taxonomies or rename existing ones through this configuration.

## Complete Example Configuration

For reference, here's a complete example configuration that demonstrates the available options:

```yaml
baseURL: localhost
locale: en-gb
title: Site Title
theme: smigle-lagom

pagination:
  pagerSize: 10

menu:
  main:
  - identifier: home
    name: Home
    url: /
    weight: 1
  - identifier: about
    name: About
    url: /about/
    weight: 2
  - identifier: posts
    name: Posts
    url: /posts/
    weight: 3
  - identifier: categories
    name: Categories
    url: /categories/
    weight: 5
  - identifier: tags
    name: Tags
    url: /tags/
    weight: 6

params:
  description: "This is the example site description. From Configuration"
  subtitle: "Description about Blog Author"
  author: "Blog Author"
  mainSections:
  - posts
  brandIconFile: "images/logo.svg"
  customStylesheets:
  - css/custom.css
  latest:
    enabled: true
    count: 3
  license:
    name: CC BY-SA 4.0
    url: https://creativecommons.org/licenses/by-sa/4.0/#main-content-marker
  abbrDateFmt: "01/02"
  dateFmt: "06/01/02"
  social:
  - name: GitHub
    url: https://github.com/ceso/smigle-lagom
  - name: "RSS"
    url: /index.xml
  post_nav:
    enabled: true
    show_title: false

taxonomies:
  tags: tags
  category: categories
```

This configuration should be saved as `hugo.yaml` in your Hugo site's root directory.

## Content Configuration

### Front Matter Examples

Each content file in Hugo can have front matter that determines how it's processed and displayed:

```yaml
---
title: "My First Post"
date: 2023-07-15T10:00:00
draft: false
categories: ["Technology"]
tags: ["hugo", "tutorial"]
subtitle: "Shown below the title"
description: "Shown on the homepage, in search engines and in link previews"
summary: "Used in the metadata of the page"
---
```

For pages that should appear in the menu:

```yaml
---
title: "About Me"
menu:
  main:
    weight: 2
---
```

## Customization

### Custom CSS

To add your own CSS customizations, create a file inside `static/` and add it to `customStylesheets`:

```yaml
params:
  customStylesheets:
  - css/custom.css
```

Example custom CSS, changing the colors of the theme:

```css
/* static/css/custom.css */
:root {
  --bgcolor: #000;
  --fontcolor: #00ff00;
  --linkcolor: #ff0000;
  --hovercolor: #ff7d00;
  --visitedcolor: #5bf;
  --headingcolor: #fff;
  --brandcolor: #fefefe;
}
```

The wiki pages don't load `customStylesheets`.

### Custom Footer

To add something at the end of the footer, create `layouts/_partials/blank_footer.html` in your site.

### Content Organization

Smigle lagom works best with the following content structure:

```
content/
├── posts/           # Blog posts
├── about/           # About page
│   └── index.md
├── cheatsheets/     # Wiki pages
│   └── _index.md    # Needs type: wiki
└── resources/       # Wiki pages
    └── _index.md    # Needs type: wiki
```

#### Other Sections

`posts` and the pages of type `wiki` have their own templates. Any other page or section, for example `content/projects/`, uses a generic one (`layouts/all.html`): the title, the content and, for a section, the list of its pages.

### Wiki Pages

The wiki pages have a sidebar with all the pages and subsections of their section. The sidebar only works in the sections `cheatsheets` and `resources`.

Set the type once in the `_index.md` of the section, for all its pages:

```yaml
---
title: "Cheatsheets"
cascade:
  type: wiki
---
```

## Advanced Usage

### Shortcodes

Besides the built-in shortcodes of Hugo, the theme has these:

| Shortcode | What it does | Parameters |
|-----------|--------------|------------|
| `big_text` | Text twice as big, in orange | |
| `image` | Image | `src`, `alt`, `position` (`left` by default, or `center`) |
| `notice` | Highlighted box, accepts Markdown | |
| `terminal` | [Terminal](#terminal) that types its commands, made with CSS | `prompt` (`user@localhost:~$` by default) |
| `terminal_image` | Image with text next to it, only inside `terminal` | `src`, `alt`, `colors` |
| `youtube` | Thumbnail with a link to the video, without an embedded player | `id`, `title` |

```markdown
Channel {{< big_text >}}128{{< /big_text >}}

{{< image src="/images/my-image.jpg" alt="Image description" position="center" >}}

{{< notice >}}Something **important**{{< /notice >}}

{{< youtube id="VIDEO_ID" title="Video title" >}}
```

You can add your own in the `layouts/_shortcodes` directory of your site.

#### Terminal

```markdown
{{< terminal prompt="me@host:~$" >}}
$ whoami
A nerd

$ fastfetch
{{< terminal_image src="images/photo.jpg" alt="Me" >}}
OS: Linux
Shell: bash
{{< /terminal_image >}}
{{< /terminal >}}
```

- A line that starts with `$ ` is a command: it gets the prompt and is typed when the page opens. Any other line is output.
- Everything is shown as plain text: HTML, Markdown and other shortcodes don't work inside.
- On small screens, a list such as `one,two,three` at the end of a line continues below its first item.
- `terminal_image` draws the image with few colors, like an old screen. `src` is a path in the `assets` directory of your site, so the original isn't published.
- `colors` is a list of at least 2 colors, such as `"000000,ff8000"`. Without it, the image is green.
- In the text next to the image, `Name:` at the start of a line is highlighted.
- The animations are only CSS, and are off for visitors who prefer reduced motion.

### Taxonomies

Customize how taxonomies are displayed by editing your site's configuration:

```yaml
taxonomies:
  category: categories
  tag: tags
  series: series
```

## Updating the Theme

To update the theme to a [release](https://github.com/ceso/smigle-lagom/releases) when used as a git submodule:

```bash
cd themes/smigle-lagom
git fetch --tags
git checkout v1.0.0
```

Then commit the change of `themes/smigle-lagom` in your site.

## Troubleshooting

### Common Issues

1. **Theme not loading**: Ensure your `hugo.yaml` has `theme: smigle-lagom` (or `theme = "smigle-lagom"` in TOML)

2. **Styling problems**: Check for CSS conflicts with custom CSS

3. **Missing content**: Verify your content is not marked as `draft: true` unless using the `--buildDrafts` flag

4. **Empty homepage**: Set `mainSections` in the parameters

## Contributing

Contributions to Smigle lagom are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-new-feature`
3. Commit your changes: `git commit -am 'feature: add something'`
4. Push to the branch: `git push origin feature/my-new-feature`
5. Submit a pull request

Before submitting your PR, please:
- Ensure your code follows the project's style
- Run the tests, they need `hugo` and Python 3: `python3 -m unittest discover --start-directory tests`
- Update documentation as needed

### Versions

Every push to `main` that passes the lint and the tests publishes a new version. The commit messages decide which one:

| Commit | New version |
|--------|-------------|
| `feature!:`, `fix!:` or a line starting with `BREAKING CHANGE:` | v**2**.0.0 |
| `feature:` | v1.**1**.0 |
| Anything else (`fix:`, `docs:`, `test:`...) | v1.0.**1** |

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgements

* [Joe McCarthy](https://github.com/joe-mccarthy) - Author and maintainer of the Hugo [Smigle-Lite](https://github.com/joe-mccarthy/smigle-lite) theme
* [Ian S. McBride](https://gitlab.com/ian-s-mcb) - Author and maintainer of the Hugo [Smigle](https://gitlab.com/ian-s-mcb/smigle-hugo-theme) theme
* [colorchestra](https://github.com/colorchestra) - Maintainer of [smol](https://github.com/colorchestra/smol) theme
* [Hugo](https://gohugo.io/) - The static site generator that makes this all possible
