# Architecture and design

## Project
Twitter Clone — a responsive social-feed experience with React, Vite, and Tailwind CSS, backed by FastAPI and the project-managed MySQL database. The existing clear-sky editorial design and responsive navigation remain the approved visual direction.

## Design direction
No exact visual reference or style was supplied. Considered three low-probability alternatives: **Graphite after-hours (0.07)**, a dark, high-contrast creator network; **Warm paper journal (0.05)**, an intimate editorial timeline; and **Clear-sky editorial (0.08)**, a familiar bright feed with an airy, polished blue identity. Selected **Clear-sky editorial** to make the clone immediately legible while giving the interface a calmer, cleaner finish.

- **Design movement:** contemporary editorial product design, with the directness of a social timeline and the restraint of a well-typeset reading app.
- **Core principles:** familiar at a glance; content before chrome; generous breathing room; crisp, meaningful feedback for every control.
- **Color philosophy:** a soft near-white canvas and subtle cool-gray borders reduce visual weight; ink-colored typography keeps posts readable; a vivid sky-blue is reserved for identity and primary actions. Success and repost states use a small mint accent.
- **Layout paradigm:** persistent navigation rail, a broad single reading column, and a contextual discovery rail on wide screens. The center feed remains the visual anchor; on compact screens, secondary rails collapse and navigation moves to a bottom bar.
- **Signature elements:** a circular sky-blue bird mark; a fine blue active-tab indicator; compact pill-shaped action states.
- **Interaction philosophy:** controls respond in place, preserve context, and show state changes without modal detours. Posts and account state are server-owned rather than browser-only.
- **Animation:** brief 150–220 ms color/opacity transitions; a subtle scale tap response on engagement; respect reduced-motion preferences; avoid continuous or decorative movement.
- **Typography system:** a modern system sans stack for clean, platform-native reading. Strong semibold display hierarchy for page headings, 15–16 px body copy with comfortable leading, and smaller muted labels for metadata.
- **Brand essence:** a relaxed, fast-moving place for short updates and thoughtful replies; **clear, lively, welcoming**.
- **Brand voice:** concise, conversational, and specific. Examples: “What’s happening?” and “A little more signal, a little less noise.”
- **Wordmark & logo:** a custom-feeling outlined bird built from a simple feather/bird icon beside a lowercase, letter-spaced `twitter` wordmark; use the icon in the nav and wordmark in the brand lockup.
- **Signature brand color:** clear sky blue (`#1D9BF0`).

## Full-stack architecture
- **Frontend:** React with Vite, JavaScript/JSX, Tailwind CSS, and lucide-react icons in `src/`.
- **Backend:** FastAPI under `backend/app/`, with Pydantic request/response schemas and SQLAlchemy queries.
- **Database:** managed MySQL via the server-only `DATABASE_URL`. Use Alembic migrations; persist users mapped to Manus OAuth identities, posts, replies, follows, and per-user engagement.
- **Authentication:** Manus OAuth by default. Exchange codes only on the server, validate `webdev_app_session` HS256 JWTs against `MANUS_JWT_SECRET` and `MANUS_PROJECT_ID`, and resolve `openId` into an application user. State/nonce is single-use. Unsafe API requests use a CSRF double-submit token. Cookie attributes support the HTTPS cross-site Preview iframe (`SameSite=None; Secure`).
- **Ownership:** all create/update/delete and private interaction state is authorized against the authenticated database user; the browser never chooses another owner's ID.
- **Development:** Vite stays on port 3000 and proxies `/api` to FastAPI on port 8000; the Python service is a managed development command on the named `api` endpoint. No API secret or database credential enters the Vite bundle.
- **Production:** build the React app to `dist/` for the static side; deploy FastAPI as a container for `/api/*`; published routing sends `/api/*` to the server and the SPA fallback to static assets. The container honors `PORT` and exposes an unauthenticated health endpoint.
- **Tests:** Node's built-in test runner covers frontend-independent feed helpers; Python tests exercise OAuth/session validation and authenticated ownership with isolated database fixtures.
- **Route manifest:** declare `/` and `/auth/callback` in `public/manus-routes.json`.
