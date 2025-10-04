## **UI Design System: Core Principles for Color & Depth**

### **Introduction**

This document outlines the core principles for building clean, professional, and visually hierarchical user interfaces. Our philosophy is to use a systematic, low-effort approach to achieve a "Good" design that is consistent, maintainable, and visually appealing. The goal is not pixel-perfection, but a robust system that works reliably across the entire application.

---

### **1. Color System**

Our color system is built on roles, not a large, arbitrary palette. This ensures consistency and makes implementing themes straightforward.

#### **1.1 The Role-Based Color Palette**

**Principle:** Assign colors based on their function within the UI.

**Implementation (Do):**
*   **Neutral Colors:** Form the foundation. Use a scale of neutral grays for backgrounds, text, and borders.
*   **Primary/Brand Color:** Use for primary actions like main buttons, active states, and key brand elements.
*   **Semantic Colors:** Use for communicating universal states:
    *   **Danger:** `red` for errors, deletion warnings.
    *   **Warning:** `yellow/amber` for non-critical alerts.
    *   **Success:** `green` for confirmations.
    *   **Info:** `blue` for informational tips.

**Anti-Pattern (Don't):**
*   Avoid creating one-off colors like `--light-blue`, `--darker-blue`, or `--header-blue`. Instead, use the systematic shades defined below. This prevents inconsistency and "color soup."

---

#### **1.2 Generating Color Shades with OKLCH & HSL**

**Principle:** Generate shades predictably by manipulating a single value. We prefer **OKLCH** for its perceptual uniformity, with HSL as a fallback.

**Implementation (Do):**
*   Create shades by keeping the Hue (H) and Chroma (C) / Saturation (S) constant and only adjusting the Lightness (L).
*   For our neutral gray palette, Chroma/Saturation is always `0`.

**Anti-Pattern (Don't):**
*   Do not use HEX or RGB to create color palettes. It's impossible to create consistent, perceptually uniform shades by manually adjusting their values.

---

#### **1.3 Implementing Dark & Light Mode**

**Principle:** All colors must be defined as CSS variables to allow for seamless theme switching.

**Implementation (Do):**
*   Define the default theme (Dark Mode) in the `:root` selector.
*   Define the Light Mode theme by overriding these variables within a class (e.g., `.light`) or a media query (`@media (prefers-color-scheme: light)`).
*   **To convert dark to light:** Invert the lightness values (e.g., `100% - 10% = 90%`) as a starting point, then tweak manually for better aesthetics.
*   Use semantic variable names (`--text`, `--bg-light`) that are consistent across both themes.

**Code Example: Neutral Color Palette (HSL)**
```css
/* Default Dark Theme */
:root {
  /* Backgrounds (Darker -> Lighter) */
  --bg-dark:  hsl(0 0% 0%);
  --bg:       hsl(0 0% 5%);
  --bg-light: hsl(0 0% 10%);

  /* Text (Lighter -> Darker) */
  --text:       hsl(0 0% 95%); /* Use off-white for less harshness */
  --text-muted: hsl(0 0% 70%);
}

/* Light Theme Overrides */
body.light {
  --bg-dark:  hsl(0 0% 90%);
  --bg:       hsl(0 0% 95%);
  --bg-light: hsl(0 0% 100%);

  --text:       hsl(0 0% 5%);
  --text-muted: hsl(0 0% 30%);
}
```

---

### **2. Layout & Depth**

We create visual hierarchy and polish by establishing a sense of depth. This is achieved through systematic layering of backgrounds and realistic shadows.

#### **2.1 Creating Hierarchy with Background Layers**

**Principle:** Lighter surfaces appear closer to the user. Use this to guide attention to more important or interactive elements.

**Implementation (Do):**
*   Use the 3-tier background system consistently:
    *   **Bottom Layer (`--bg-dark`):** The main page background.
    *   **Middle Layer (`--bg`):** Main content areas, sidebars, and standard cards.
    *   **Top Layer (`--bg-light`):** Interactive elements like buttons, search bars, and selected/active items.

**Anti-Pattern (Don't):**
*   Avoid using a single background color for all surfaces. This makes the UI feel flat, boring, and lacks clear visual hierarchy.

**Code Example: Applying Background Layers**
```css
body {
  background-color: var(--bg-dark); /* Furthest away */
}

.card, .sidebar {
  background-color: var(--bg); /* Middle layer */
}

button, .search-input, .active-tab {
  background-color: var(--bg-light); /* Closest, most interactive */
}
```

---

#### **2.2 Using Shadows for Realistic Elevation**

**Principle:** Shadows should simulate a natural light source from above, creating a soft, realistic sense of depth.

**Implementation (Do):**
*   **Combine Shadows:** Always use at least two `box-shadow`s: a sharp, darker one close to the element, and a soft, lighter one further away.
*   **Add a Top Highlight:** For an even better effect, add a light-colored `inset` shadow at the top to simulate a light source catching the edge.
*   **Create a Shadow Scale:** Define a few shadow levels (e.g., small, medium, large) to be used consistently for different levels of elevation.

**Anti-Pattern (Don't):**
*   Avoid single, harsh black shadows (`box-shadow: 0 5px 10px black;`). They look fake and heavy.

**Code Example: A Reusable Shadow Scale**
```css
:root {
  /* Small shadow for buttons, inputs */
  --shadow-s: 
    inset 0 1px 2px #ffffff30, /* highlight */
    0 1px 2px #00000030,       /* dark shadow */
    0 2px 4px #00000015;       /* soft shadow */

  /* Medium shadow for cards */
  --shadow-m: 
    inset 0 1px 2px #ffffff30,
    0 2px 4px #00000030,
    0 4px 8px #00000015;

  /* Large shadow for modals, pop-ups */
  --shadow-l: 
    inset 0 1px 2px #ffffff70,
    0 4px 6px #00000030,
    0 6px 10px #00000015;
}
```

By adhering to these systematic principles for color and depth, we can efficiently build UIs that are not only aesthetically pleasing but also intuitive and easy for users to navigate.