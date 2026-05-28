# Nenifix Brand System
# Nenifax — Brand Engineering + STEM Hub
# Founder: Godwin Appiah (Neni)

## Brand Identity

**Mission:** Brand engineering and STEM education hub. Making technology
accessible through training, branding, and innovation.

**Voice:** Professional, confident, warm, direct. No fluff.
Anti-glaze communication — say what matters, skip the filler.

**Tagline Options:**
- "Engineering Brands. Empowering Minds."
- "Where Brand Meets Brain."
- "Build. Brand. Belong."

## Color Palette

### Primary
| Name        | Hex       | RGB           | Use                    |
|-------------|-----------|---------------|------------------------|
| Deep Blue   | `#1a365d` | 26, 54, 93    | Primary, headings, nav |
| Accent Gold | `#d4a843` | 212, 168, 67  | CTAs, highlights, links|
| White       | `#ffffff` | 255, 255, 255 | Backgrounds, text      |
| Dark        | `#1a1a2e` | 26, 26, 46    | Dark mode bg, footer   |

### Secondary
| Name        | Hex       | RGB           | Use                    |
|-------------|-----------|---------------|------------------------|
| Light Blue  | `#3182ce` | 49, 130, 206  | Secondary buttons      |
| Soft Gold   | `#e8c96a` | 232, 201, 106 | Hover states           |
| Light Gray  | `#f5f5f5` | 245, 245, 245 | Section backgrounds    |
| Medium Gray | `#718096` | 113, 128, 150 | Body text, captions    |
| Border Gray | `#e2e8f0` | 226, 232, 240 | Borders, dividers      |

### Semantic
| Name    | Hex       | Use                     |
|---------|-----------|-------------------------|
| Success | `#38a169` | Success states, confirm |
| Warning | `#d69e2e` | Warnings, attention     |
| Error   | `#e53e3e` | Errors, destructive     |
| Info    | `#3182ce` | Info, links             |

## Typography

### Font Families
```css
/* Headings */
font-family: 'Montserrat', 'Segoe UI', system-ui, sans-serif;

/* Body */
font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;

/* Code */
font-family: 'JetBrains Mono', 'Fira Code', monospace;
```

### Google Fonts Import
```html
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Montserrat:wght@600;700;800&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
```

### Type Scale
| Level | Size  | Weight | Line Height | Use              |
|-------|-------|--------|-------------|------------------|
| H1    | 48px  | 800    | 1.1         | Hero, landing    |
| H2    | 36px  | 700    | 1.2         | Section headings |
| H3    | 24px  | 700    | 1.3         | Sub-sections     |
| H4    | 20px  | 600    | 1.4         | Card titles      |
| Body  | 16px  | 400    | 1.6         | Paragraph text   |
| Small | 14px  | 400    | 1.5         | Captions, meta   |
| Code  | 14px  | 500    | 1.5         | Code blocks      |

## Spacing System
Base unit: 8px

| Token | Value | Use                  |
|-------|-------|----------------------|
| xs    | 4px   | Tight gaps           |
| sm    | 8px   | Inline spacing       |
| md    | 16px  | Component padding    |
| lg    | 24px  | Section spacing      |
| xl    | 32px  | Large gaps           |
| 2xl   | 48px  | Section separators   |
| 3xl   | 64px  | Page-level spacing   |

## Component Styles

### Buttons
```css
/* Primary */
.btn-primary {
  background: #1a365d;
  color: #ffffff;
  padding: 12px 24px;
  border-radius: 8px;
  font-weight: 600;
  border: none;
  cursor: pointer;
  transition: all 200ms ease;
}
.btn-primary:hover { background: #234a7a; }

/* Accent */
.btn-accent {
  background: #d4a843;
  color: #1a1a2e;
  padding: 12px 24px;
  border-radius: 8px;
  font-weight: 700;
  border: none;
  cursor: pointer;
  transition: all 200ms ease;
}
.btn-accent:hover { background: #e8c96a; }
```

### Cards
```css
.card {
  background: #ffffff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.08), 0 1px 2px rgba(0,0,0,0.06);
  border: 1px solid #e2e8f0;
}
```

### Navigation
```css
.nav {
  background: #1a365d;
  padding: 16px 32px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.nav a {
  color: #ffffff;
  text-decoration: none;
  font-weight: 500;
  padding: 8px 16px;
  border-radius: 6px;
  transition: background 200ms ease;
}
.nav a:hover { background: rgba(255,255,255,0.1); }
```

## Logo Usage

Primary Logo: "Nenifix" in Montserrat Bold, Deep Blue (#1a365d)
with Accent Gold (#d4a843) accent mark or underline.

Minimum size: 120px width (digital), 30mm (print)
Clear space: Equal to the height of the "N" on all sides.

## CSS Custom Properties (Design Tokens)

```css
:root {
  /* Colors */
  --nf-primary: #1a365d;
  --nf-primary-light: #234a7a;
  --nf-accent: #d4a843;
  --nf-accent-light: #e8c96a;
  --nf-white: #ffffff;
  --nf-dark: #1a1a2e;
  --nf-gray-50: #f5f5f5;
  --nf-gray-100: #e2e8f0;
  --nf-gray-500: #718096;
  --nf-success: #38a169;
  --nf-warning: #d69e2e;
  --nf-error: #e53e3e;
  --nf-info: #3182ce;

  /* Typography */
  --nf-font-heading: 'Montserrat', system-ui, sans-serif;
  --nf-font-body: 'Inter', system-ui, sans-serif;
  --nf-font-mono: 'JetBrains Mono', monospace;

  /* Spacing */
  --nf-space-xs: 4px;
  --nf-space-sm: 8px;
  --nf-space-md: 16px;
  --nf-space-lg: 24px;
  --nf-space-xl: 32px;
  --nf-space-2xl: 48px;
  --nf-space-3xl: 64px;

  /* Radii */
  --nf-radius-sm: 4px;
  --nf-radius-md: 8px;
  --nf-radius-lg: 12px;
  --nf-radius-full: 9999px;

  /* Shadows */
  --nf-shadow-sm: 0 1px 2px rgba(0,0,0,0.05);
  --nf-shadow-md: 0 4px 6px rgba(0,0,0,0.07);
  --nf-shadow-lg: 0 10px 15px rgba(0,0,0,0.1);
  --nf-shadow-xl: 0 20px 25px rgba(0,0,0,0.1);

  /* Motion */
  --nf-transition-fast: 150ms ease;
  --nf-transition-normal: 200ms ease;
  --nf-transition-slow: 300ms ease;
}
```

## Page Templates

### Landing Page Structure
```
1. Navigation (logo + links + CTA)
2. Hero (headline + subheadline + CTA button)
3. Features/Services (3-4 cards)
4. About/Story
5. Testimonials/Social Proof
6. CTA Section
7. Footer (links, contact, social)
```

### Dashboard Structure
```
1. Sidebar (navigation + logo)
2. Top Bar (search + user menu)
3. Main Content Area
   - Stats/Metrics Row
   - Charts/Graphs
   - Data Table
   - Action Panel
```

### Document Structure
```
1. Cover Page (title, date, author, logo)
2. Table of Contents
3. Executive Summary
4. Main Content (sections with clear hierarchy)
5. Conclusion/Next Steps
6. Appendix (if needed)
```

## File Naming Conventions

Websites:
  `index.html`, `about.html`, `services.html`
  `css/style.css`, `js/app.js`

Documents:
  `nifix-report-YYYY-MM-DD.pdf`
  `nifix-proposal-[client]-YYYY-MM-DD.pdf`
  `nifix-brand-guide-v[version].pdf`

Presentations:
  `nifix-presentation-[topic]-YYYY-MM-DD.pptx`
