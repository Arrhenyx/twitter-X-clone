# Twitter X Clone

A full-stack, responsive social media application inspired by Twitter (X), built with **React, Vite, Tailwind CSS, FastAPI, and MySQL**.

The project recreates the core social networking experience, allowing users to publish posts, interact with other users, follow accounts, and explore a personalized social feed.

The application follows a client-server architecture with a React frontend and a Python-based REST API, using persistent database storage and server-side authentication.

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Environment Configuration](#environment-configuration)
- [Running the Application](#running-the-application)
- [Docker Deployment](#docker-deployment)
- [API Documentation](#api-documentation)
- [Authentication and Security](#authentication-and-security)
- [Database and Migrations](#database-and-migrations)
- [Testing](#testing)
- [Available Scripts](#available-scripts)
- [Development Guidelines](#development-guidelines)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

Twitter X Clone is a full-stack web application designed to reproduce the essential functionality of a modern social networking platform.

The application provides a familiar social feed experience with a clean, responsive interface. Users can create accounts through the configured authentication provider, publish content, interact with posts, and discover other accounts.

The project emphasizes:

- Separation of frontend and backend responsibilities.
- RESTful API communication.
- Persistent data storage.
- Server-side authentication and authorization.
- Responsive user interface design.
- Maintainable application architecture.

## Features

### Social Networking

- **User Authentication:** Sign in using the integrated Manus OAuth authentication flow.
- **Create Posts:** Publish text-based posts to the social feed.
- **Social Feed:** Browse posts and interact with content.
- **Replies:** Respond to existing posts.
- **Likes:** Like posts and manage engagement.
- **Reposts:** Share existing posts with your audience.
- **Bookmarks:** Save posts for later access.
- **Follow System:** Follow other accounts and manage social connections.

### Discovery and Navigation

- **Search:** Search the social application.
- **Trends:** Explore trending topics.
- **Responsive Navigation:** Access the application through desktop and mobile layouts.
- **Profile Summary:** View account-related information and social context.

### Backend and Data Management

- RESTful API powered by FastAPI.
- Pydantic-based request and response validation.
- SQLAlchemy-based database operations.
- MySQL persistence.
- Alembic database migrations.
- Server-side ownership and authorization checks.
- Authenticated user-specific interactions.

### Security

- Server-side OAuth code exchange.
- JWT session validation.
- CSRF protection for unsafe requests.
- Secure cookie configuration.
- Server-side authorization for user-owned resources.
- Sensitive credentials kept outside the frontend bundle.

---

## Tech Stack

| Layer                      | Technology          |
| -------------------------- | ------------------- |
| Frontend                   | React 19            |
| Build Tool                 | Vite 8              |
| Styling                    | Tailwind CSS 4      |
| Icons                      | Lucide React        |
| Backend                    | Python 3.12         |
| API Framework              | FastAPI             |
| Data Validation            | Pydantic            |
| ORM                        | SQLAlchemy 2        |
| Database                   | MySQL               |
| Database Migrations        | Alembic             |
| Authentication             | Manus OAuth / JWT   |
| ASGI Server                | Uvicorn             |
| Python Package Manager     | uv                  |
| JavaScript Package Manager | pnpm                |
| Containerization           | Docker              |
| Frontend Testing           | Node.js Test Runner |
| Backend Testing            | Pytest              |

---

## Architecture

The application follows a separated frontend-backend architecture.

```mermaid
flowchart TB
    U[User / Browser]

    subgraph Frontend
        R[React Application]
        V[Vite Development Server]
        T[Tailwind CSS]
    end

    subgraph Backend
        F[FastAPI REST API]
        P[Pydantic Schemas]
        S[SQLAlchemy ORM]
        A[Authentication and Authorization]
    end

    subgraph Persistence
        DB[(MySQL Database)]
        M[Alembic Migrations]
    end

    O[Manus OAuth]

    U --> R
    R --> V
    R --> T
    V -->|/api requests| F
    F --> P
    F --> A
    A --> O
    F --> S
    S --> DB
    M --> DB
```

### Frontend

The frontend is implemented using React and Vite.

Its primary responsibilities include:

- Rendering the social feed and application interface.
- Handling user interactions.
- Managing navigation and responsive layouts.
- Communicating with backend API endpoints.
- Displaying application and authentication states.

Tailwind CSS provides utility-first styling, while Lucide React supplies interface icons.

### Backend

The backend is built with FastAPI and provides the application's REST API.

Its responsibilities include:

- Handling HTTP requests.
- Validating incoming data.
- Enforcing authentication and authorization.
- Managing posts and social interactions.
- Performing database operations.
- Returning structured API responses.

Pydantic schemas are used for data validation, while SQLAlchemy manages database access.

### Database

MySQL is used as the persistent storage layer.

The application manages data associated with:

- Users
- Posts
- Replies
- Follow relationships
- User-specific engagement and interactions

Alembic is used to manage database schema migrations.

---

## Project Structure

The repository is organized into separate frontend and backend directories.

```text
twitter-X-clone/
│
├── assets/
│   └── images/
│
├── backend/
│   └── app/
│       └── main.py
│
├── public/
│   └── manus-routes.json
│
├── src/
│   └── # React frontend source
│
├── .gitignore
├── Dockerfile
├── README.md
├── architecture.md
├── requirements.md
├── app.config.ts
├── index.html
├── package.json
├── pnpm-lock.yaml
├── pnpm-workspace.yaml
├── pyproject.toml
├── uv.lock
└── vite.config.js
```

*Note: The structure above highlights the main repository components rather than every source file.*

---

## Getting Started

Follow these instructions to set up the project locally.

### Prerequisites

Make sure the following tools are installed:

| Requirement | Version                              |
| ----------- | ------------------------------------ |
| Node.js     | Compatible with pnpm 11              |
| pnpm        | 11.25.0                              |
| Python      | 3.12.x                               |
| uv          | Compatible with the project lockfile |
| MySQL       | Supported MySQL server               |
| Git         | Latest stable version                |
| Docker      | Optional                             |

### 1. Clone the Repository

```bash
git clone https://github.com/Arrhenyx/twitter-X-clone.git

cd twitter-X-clone
```

### 2. Install Frontend Dependencies

```bash
pnpm install --frozen-lockfile
```

### 3. Install Backend Dependencies

Install the Python dependencies using uv:

```bash
uv sync --locked
```

The Python dependencies are defined in `pyproject.toml`, while `uv.lock` ensures reproducible dependency installation.

---

## Environment Configuration

The backend requires environment variables for database connectivity and authentication.

Configure the following values in your backend environment:

| Variable           | Description                                   |
| ------------------ | --------------------------------------------- |
| `DATABASE_URL`     | MySQL database connection string              |
| `MANUS_JWT_SECRET` | Secret used for validating Manus session JWTs |
| `MANUS_PROJECT_ID` | Manus project identifier                      |

Example configuration:

```env
DATABASE_URL=mysql+pymysql://USER:PASSWORD@HOST:3306/DATABASE_NAME

MANUS_JWT_SECRET=your_session_secret

MANUS_PROJECT_ID=your_project_id
```

**Important:**

- Replace the example values with your actual configuration.
- Keep secrets out of source control.
- Never expose backend credentials through frontend environment variables.
- Use HTTPS and secure cookie settings in production.
- Configure the OAuth provider according to the Manus project settings.

The application uses Manus OAuth as its authentication provider. It does not implement a separate email/password authentication system.

---

## Running the Application

The frontend and backend run as separate development services.

### 1. Start the Backend

From the repository root:

```bash
uv run uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

The backend API will be available at:

```text
http://localhost:8000
```

### 2. Start the Frontend

Open another terminal:

```bash
pnpm dev
```

The Vite development server will be available at:

```text
http://localhost:3000
```

The frontend development server proxies `/api` requests to the FastAPI backend.

### 3. Access the Application

Open your browser:

```text
http://localhost:3000
```

Make sure the backend, database, and authentication configuration are available before testing authenticated functionality.

---

## Docker Deployment

The repository includes a Dockerfile for containerizing the FastAPI backend.

### Build the Docker Image

```bash
docker build -t twitter-x-clone-api .
```

### Run the Container

Provide the required environment variables:

```bash
docker run -d \
  --name twitter-x-clone-api \
  -p 8000:3000 \
  -e DATABASE_URL="your_database_url" \
  -e MANUS_JWT_SECRET="your_session_secret" \
  -e MANUS_PROJECT_ID="your_project_id" \
  twitter-x-clone-api
```

The container runs Uvicorn and listens on port `3000` internally by default.

The command above maps that port to `8000` on the host.

### Production Architecture

For production deployment:

1. Build the React application using Vite.
2. Deploy the generated static frontend assets.
3. Deploy the FastAPI backend as a Docker container.
4. Configure `/api/*` requests to reach the backend.
5. Configure the SPA fallback to serve the frontend application.
6. Provide the required environment variables through the deployment environment.

The provided Dockerfile targets the backend service; it does not build the React frontend.

---

## API Documentation

The backend exposes a REST API through FastAPI.

When the backend is running, the standard FastAPI interactive documentation is available at:

```text
http://localhost:8000/docs
```

The alternative ReDoc interface is available at:

```text
http://localhost:8000/redoc
```

These interfaces can be used to inspect registered endpoints, request schemas, and API responses when the corresponding documentation routes are enabled.

### API Responsibilities

The API handles the following application domains:

| Domain         | Responsibility                                  |
| -------------- | ----------------------------------------------- |
| Authentication | User session validation and identity resolution |
| Users          | Application user management                     |
| Posts          | Creating and retrieving posts                   |
| Replies        | Managing post replies                           |
| Likes          | Managing post likes                             |
| Reposts        | Managing repost interactions                    |
| Bookmarks      | Saving posts                                    |
| Follows        | Managing account relationships                  |
| Feed           | Retrieving social feed content                  |
| Search         | Supporting application discovery                |

The exact endpoint paths and HTTP methods are defined by the backend implementation.

---

## Authentication and Security

Authentication is handled through Manus OAuth.

The authentication architecture follows these principles:

1. The OAuth authorization code is exchanged on the server.
2. Session JWTs are validated using the configured signing secret and project identifier.
3. The authenticated Manus identity is resolved to an application user.
4. A new application user record is created for first-time authenticated visitors.
5. Authentication state is maintained through secure session cookies.
6. State and nonce values are treated as single-use.
7. Unsafe API requests are protected through CSRF double-submit validation.

### Authorization

The backend enforces ownership rules for user-specific resources.

Create, update, and delete operations are authorized against the authenticated database user.

The frontend cannot choose another user's identity to perform protected operations.

### Security Considerations

- Never commit `.env` files or authentication secrets.
- Use HTTPS in production.
- Keep OAuth token validation on the server.
- Validate and sanitize user input.
- Enforce resource ownership on the backend.
- Restrict database credentials to the required application permissions.

---

## Database and Migrations

The project uses MySQL for persistent application data.

SQLAlchemy is responsible for database access, while Alembic manages schema migrations.

To inspect the available Alembic commands:

```bash
uv run alembic --help
```

To apply existing migrations:

```bash
uv run alembic upgrade head
```

To inspect the current migration revision:

```bash
uv run alembic current
```

Database connection settings must be configured before running migration commands.

---

## Testing

The project uses separate testing tools for frontend-independent JavaScript logic and backend functionality.

### Frontend Tests

Run the Node.js built-in test runner:

```bash
pnpm test
```

### Backend Tests

Run Pytest:

```bash
uv run pytest
```

The backend test suite covers authentication/session validation and authenticated resource ownership.

### Production Build

To verify the frontend production build:

```bash
pnpm build
```

To preview the production build locally:

```bash
pnpm preview
```

---

## Available Scripts

### Frontend

| Command        | Description                       |
| -------------- | --------------------------------- |
| `pnpm dev`     | Start the Vite development server |
| `pnpm build`   | Build the frontend for production |
| `pnpm preview` | Preview the production build      |
| `pnpm test`    | Run JavaScript tests              |

### Backend

| Command                                                    | Description                          |
| ---------------------------------------------------------- | ------------------------------------ |
| `uv sync --locked`                                         | Install Python dependencies          |
| `uv run uvicorn backend.app.main:app --reload --port 8000` | Start the FastAPI development server |
| `uv run pytest`                                            | Run backend tests                    |
| `uv run alembic upgrade head`                              | Apply database migrations            |
| `uv run alembic current`                                   | Display current migration revision   |

---

## Development Guidelines

Contributions and future development should follow these principles:

- Keep frontend and backend responsibilities separate.
- Validate API inputs using Pydantic schemas.
- Keep database operations within the backend.
- Enforce authorization on the server.
- Avoid exposing secrets to the client.
- Use Alembic migrations for database schema changes.
- Maintain responsive layouts across screen sizes.
- Add tests when introducing new functionality.

---

## Contributing

Contributions, suggestions, and bug reports are welcome.

To contribute:

1. Fork the repository.
2. Create a feature branch.

```bash
git checkout -b feature/your-feature-name
```

3. Implement your changes.
4. Run the relevant tests.
5. Commit your changes.

```bash
git add .
git commit -m "feat: add your feature"
```

6. Push your branch.

```bash
git push origin feature/your-feature-name
```

7. Open a Pull Request describing your changes.

---

## License

No license is currently specified in the repository.

Unless a license is added, the project should not be assumed to grant permission for redistribution, modification, or commercial use.

---

## Author

**Arrhenyx**

GitHub: [@Arrhenyx](https://github.com/Arrhenyx)

Project Repository: [twitter-X-clone](https://github.com/Arrhenyx/twitter-X-clone)

---

\<p align="center">   Built with React, FastAPI, and MySQL. \</p>

\<p align="center">   A full-stack implementation of a modern social networking experience. \</p>
