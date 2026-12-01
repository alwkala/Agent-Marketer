# Memory: seo-standards

Technical specifications for on-page SEO metadata, OpenGraph tags, and bilingual canonical alignment.

## 1. Character Budget Matrix

| Element | Target Length | Notes |
| :--- | :--- | :--- |
| `<title>` | `50 – 60` chars | Primary keyword left-loaded; matches ad headline intent |
| `<meta name="description">` | `120 – 160` chars | Clear value proposition and CTA |
| `<h1>` | `1` per page | Unique main heading matching search intent |
| `og:title` | `60 – 90` chars | Social feed preview title |
| `og:image` | `1200 x 630` px | Aspect ratio `1.91:1` (JPG/PNG/WebP) |

## 2. Multilingual Hreflang & Canonical Rules

```html
<link rel="canonical" href="https://example.com/ar/" />
<link rel="alternate" hreflang="ar" href="https://example.com/ar/" />
<link rel="alternate" hreflang="en" href="https://example.com/en/" />
<link rel="alternate" hreflang="x-default" href="https://example.com/en/" />
```
