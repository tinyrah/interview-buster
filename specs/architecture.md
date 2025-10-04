Project uses:
- TypeScript
- Tailwind CSS
- src directory
- Shadcn UI

# Feature Slice Architecture (FSA)
This document outlines the principles and implementation of FSA.

Goal is to have the codebase be:
1. Scalable
2. Maintainable
3. Easy to navigate

We will enforce a strict, one-way data flow to prevent complex dependencies and make refactoring safer and more efficient.

IMPORTANT: Dependencies flow in ONE direction only: App → Features → Shared. Features CANNOT import from each other, and shared code CANNOT import from features or app.

## Why This Structure?
Colocating all code related to a specific feature (like "products" or "users") into its own directory, we create modular and independent units. This makes it intuitive to find and modify all logic related to a feature, as it all lives in one place.

This structure relies on a strict one-way data flow: App → Features → Shared. 

## The Three Code Categories
1. Application Layer (Red) - `app/` directory containing pages, layouts, and route handlers that compose the UI
2. Feature Layer (Green) - `features/` directory containing self-contained, modular features
3. Shared Layer (Blue) - All other top-level directories (`lib/`, `api/`, `database/`, `components/`, `utils/`, `hooks/`) containing shared code

## Main `app` Directory Role
The app directory should be kept as lean as possible. Its primary responsibility is page composition. A page file (e.g., src/app/products/page.tsx) should contain minimal logic. Instead, it should import the necessary server functions and components from the relevant feature folders and arrange them in the UI.

### Example src/app/products/page.tsx:
```tsx
// Import server logic from the products feature
import { getProducts } from '@/features/products/server/db/products';

// Import UI component from the products feature
import { ProductGrid } from '@/features/products/components/ProductGrid';

export default async function ProductsPage() {
  const products = await getProducts();

  return (
    <main>
      <h1>Our Products</h1>
      <ProductGrid products={products} />
    </main>
  );
}
```

## Patterns to Abide By (The "Do's")
1. Collocate Feature Code: Always place components, server actions, schemas, and types related to a single feature inside that feature's folder.

2. Maintain One-Way Data Flow: Strictly adhere to the App -> Feature -> Shared dependency rule.

3. Promote to Shared: If a piece of code in a feature becomes needed by another feature, promote it up to the shared layer instead of creating a cross-feature dependency.

4. Keep app as a Thin Layer: Use the app directory only for routing and composing UI from feature and shared components.

5. Use ESLint for Enforcement: Implement the eslint-plugin-boundaries package to programmatically enforce the one-way data flow and prevent incorrect imports. This turns architectural rules into automated checks.

## Anti-Patterns to Avoid (The "Don'ts")
1. NO Cross-Feature Imports: Never import code from one feature directory into another (e.g., features/users importing from features/products).

2. NO Feature Code in Shared Layers: Do not place code that is only used by one feature into a shared folder like src/components or src/lib.

3. NO Complex Logic in app: Avoid writing business logic, data fetching definitions, or complex state management directly within your page components. Delegate this to the feature layer.

4. NO Circular Dependencies: The one-way data flow naturally prevents this, but never allow shared code to import from features or app.

## Example Project Tree Structure
This Project Tree Structure is an example of how the FSA can be implemented.

```
mdai/
├── src/
│   ├── app/                          # 🔴 Application Layer (Red)
│   │   ├── (auth)/                   # Route group for auth pages
│   │   │   ├── login/
│   │   │   │   └── page.tsx
│   │   │   ├── register/
│   │   │   │   └── page.tsx
│   │   │   └── layout.tsx
│   │   ├── (protected-pages)/        # Route group for protected pages
│   │   │   ├── dashboard/            # Actual route: /dashboard
│   │   │   │   └── page.tsx
│   │   │   ├── book-consultation/    # Actual route: /book-consultation
│   │   │   │   └── page.tsx
│   │   │   └── layout.tsx
│   │   ├── (public)/                  # Route group for public pages
│   │   │   ├── about/
│   │   │   │   └── page.tsx
│   │   │   ├── pricing/
│   │   │   │   └── page.tsx
│   │   │   ├── services/
│   │   │   │   └── page.tsx
│   │   │   └── layout.tsx
│   │   ├── api/                      # API routes (centralized)
│   │   │   └── [endpoint]/
│   │   │       └── route.ts
│   │   ├── globals.css
│   │   ├── layout.tsx                # Root layout
│   │   └── page.tsx                  # Homepage
│   │
│   ├── features/                     # 🟢 Feature Layer (Green)
│   │   └── foo/                      # Example feature (replace with actual features)
│   │       ├── api/                  # Feature-specific API logic
│   │       │   ├── routes.ts         # API route handlers
│   │       │   ├── validators.ts     # Request/response validation
│   │       │   └── transformers.ts   # Data transformation logic
│   │       ├── components/           # Feature-specific components
│   │       │   ├── FooList.tsx
│   │       │   ├── FooCard.tsx
│   │       │   ├── FooForm.tsx
│   │       │   └── index.ts          # Public exports
│   │       ├── database/             # Feature-specific database logic
│   │       │   ├── queries.ts        # Database queries
│   │       │   ├── mutations.ts      # Database mutations
│   │       │   └── schema.ts         # Feature-specific schema
│   │       ├── hooks/                # Feature-specific hooks
│   │       │   ├── useFoo.ts
│   │       │   └── useFooQuery.ts
│   │       ├── lib/                  # Feature-specific libraries
│   │       │   ├── constants.ts      # Feature constants
│   │       │   └── helpers.ts        # Feature helper functions
│   │       ├── utils/                # Feature-specific utilities
│   │       │   ├── formatters.ts     # Data formatting
│   │       │   ├── validators.ts     # Business logic validation
│   │       │   └── calculations.ts   # Feature calculations
│   │       ├── types/                # Feature-specific types
│   │       │   └── foo.types.ts
│   │       └── index.ts              # Feature public API
│   │
│   ├── api/                          # 🔵 Shared Layer (Blue)
│   │   ├── client.ts                 # Shared API client
│   │   ├── interceptors.ts           # Request/response interceptors
│   │   └── errors.ts                 # API error handling
│   │
│   ├── components/                   # 🔵 Shared Layer (Blue)
│   │   ├── layout/                   # Layout components
│   │   │   ├── Header.tsx
│   │   │   ├── Footer.tsx
│   │   │   └── Sidebar.tsx
│   │   └── ui/                       # Reusable UI components
│   │       ├── Button.tsx
│   │       ├── Card.tsx
│   │       ├── Modal.tsx
│   │       └── Input.tsx
│   │
│   ├── database/                     # 🔵 Shared Layer (Blue)
│   │   └── supabase/                 # Database configuration
│   │       ├── client.ts             # Supabase client
│   │       ├── migrations/           # Database migrations
│   │       └── types.ts              # Generated DB types
│   │
│   ├── hooks/                        # 🔵 Shared Layer (Blue)
│   │   ├── useAuth.ts
│   │   ├── useDebounce.ts
│   │   └── useLocalStorage.ts
│   │
│   ├── lib/                          # 🔵 Shared Layer (Blue)
│   │   ├── analytics.ts              # Analytics setup
│   │   ├── sentry.ts                 # Error tracking
│   │   └── config.ts                 # App configuration
│   │
│   └── utils/                        # 🔵 Shared Layer (Blue)
│       ├── constants.ts              # Global constants
│       ├── types.ts                  # Global types
│       └── utils.ts                  # Global utilities
│
├── README.md
├── next.config.ts
├── package.json
├── postcss.config.mjs
└── tsconfig.json
```

### Key Principles:

1. **Feature Folder Mirroring**: Each feature in `features/` can contain subdirectories that mirror the top-level shared folders (`api/`, `components/`, `database/`, `hooks/`, `lib/`, `utils/`). Not every feature needs every folder - only create what's needed.

2. **Import Rules**:
   - ✅ `app/` can import from `features/` and shared folders
   - ✅ `features/` can import from shared folders
   - ✅ Shared folders can import from other shared folders
   - ❌ `features/` CANNOT import from other features
   - ❌ Shared folders CANNOT import from `features/` or `app/`
   - ❌ Cross-feature imports are STRICTLY FORBIDDEN

3. **When to Create Feature Subfolders**:
   - `api/`: When the feature has specific API logic or transformations
   - `components/`: When the feature has UI components used only within that feature
   - `database/`: When the feature has specific database queries/mutations
   - `hooks/`: When the feature has custom React hooks
   - `lib/`: When the feature has specific business logic or constants
   - `utils/`: When the feature has utility functions specific to its domain
   - `types/`: Always create for TypeScript type definitions

4. **Feature Public API**: Each feature should export its public interface through an `index.ts` file. This makes it clear what parts of the feature are meant to be used by the app layer.

5. **Promotion Strategy**: If code in a feature becomes needed by another feature, move it to the appropriate shared folder rather than creating cross-feature dependencies.