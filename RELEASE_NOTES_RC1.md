# Release Notes - Release Candidate 1 (RC1)

## Overview
ResearchOS Release Candidate 1 brings a completely overhauled production-grade frontend dashboard and a robust FastAPI backend. It transforms the initial prototype into a stable, scalable, and responsive application.

## Key Changes
- **Frontend Overhaul**: Rebuilt the Next.js frontend using an OKLCH design system, shadcn/ui components, and Framer Motion for animations.
- **Unified Application Shell**: Implemented a responsive TopNav and Sidebar with persistent state.
- **Backend API Integration**: Removed frontend mock implementations and properly hooked up `@tanstack/react-query` to Axios, bridging the UI directly to the FastAPI layer.
- **Authentication Resilience**: Standardized JWT handling in `AuthProvider` with automatic hydration and error boundary catch-blocks.
- **Real-Time Job Monitoring**: Updated the PipelineMonitor to ingest WebSocket messages dynamically and gracefully handle terminal logs.

## Security Improvements
- Strict typing and safe error unwrapping in authentication flows.
- Removal of exposed temporary mock data and hardcoded fallback strings.
- Upgraded form submission to standard `application/x-www-form-urlencoded` format for JWT compliance.

## Next Steps
This RC is intended for staging evaluation. Known limitations, particularly missing backend API endpoints (such as `/projects` and `/plugins`), must be addressed in subsequent backend development cycles prior to general availability.
