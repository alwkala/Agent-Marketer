# Memory: schema-templates

Sanitized Schema.org JSON-LD templates adaptable across business models.

## 1. Organization Schema (`B2B / Agency / Brand`)

```json
{
  "@context": "https://schema.org",
  "@type": "Organization",
  "name": "Example Organization",
  "url": "https://example.com",
  "logo": "https://example.com/logo.png",
  "sameAs": [
    "https://linkedin.com/company/example"
  ],
  "contactPoint": {
    "@type": "ContactPoint",
    "telephone": "+00-000-000-0000",
    "contactType": "Customer Support",
    "availableLanguage": ["Arabic", "English"]
  }
}
```

## 2. Product Schema (`E-Commerce`)

```json
{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "Example Product",
  "image": "https://example.com/product.jpg",
  "description": "Concise product summary.",
  "offers": {
    "@type": "Offer",
    "priceCurrency": "USD",
    "price": "99.00",
    "availability": "https://schema.org/InStock"
  }
}
```

## 3. SoftwareApplication & FAQPage (`SaaS / Landing Pages`)

```json
{
  "@context": "https://schema.org",
  "@type": "SoftwareApplication",
  "name": "Example SaaS Platform",
  "applicationCategory": "BusinessApplication",
  "operatingSystem": "Web",
  "offers": {
    "@type": "Offer",
    "price": "0",
    "priceCurrency": "USD"
  }
}
```
