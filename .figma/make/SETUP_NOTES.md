# Initial Make setup

- The live preview runs `InsightLystics.py` from the repository root so it can load its original assets and Streamlit pages. It runs the bundled FastAPI service from `MarketApi/` on loopback port 8000, as expected by the app. No user-provided environment variables are required for this setup.
- There is no static entrypoint or production build. Both Streamlit (including WebSockets) and FastAPI need a running Python environment. The available Make deploy adapters target static sites or Next.js; neither can package this app as-is.
- Deploy verification is blocked; there is no `.figma/make/deploy` script for this runtime. Deploy-preview was explicitly skipped. To publish the existing app unchanged, use a Python/container host that supports WebSockets and can run both processes together. Confirm the target before adding any deployment configuration.
