# Product requirements

## Product
A responsive Twitter-inspired social app with a React, Vite, and Tailwind CSS frontend and a FastAPI backend.

## Confirmed scope
The app includes responsive navigation, profile summary, feed, search, and trends; users can sign in with the platform's Manus OAuth flow, publish posts, reply, like, repost, bookmark, and follow accounts. The backend enforces account ownership and persists these records in the project-managed MySQL database.

## Authentication and data boundaries
The user approved enabling the managed server and MySQL database and requested account sign-up/login. Since no external identity provider was specified, use Manus OAuth as the default login provider; first-time OAuth visitors get an application user record. Do not add a separate email/password system or expose OAuth/API secrets to the browser.

Preview and published application use the same managed database. Feed records and interactions are account-owned. Seed content is not required; the API should return a useful empty-feed state for new accounts. No integration with the real Twitter/X network is requested.
