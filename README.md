# Langfuse evidence

This folder is reserved for genuine evidence captured from your own Langfuse project.

## Capture steps
1. Create a Langfuse project and copy its public key, secret key, and host.
2. Add the values to a local `.env` file (never commit `.env`).
3. Run the app and analyse the sample resume/JD.
4. Open the corresponding Langfuse session/trace.
5. Capture screenshots showing the trace, callback metadata/tags, latency, and any available token metrics.
6. Save screenshots here, e.g. `careerpilot_trace.png`.

**Evidence status in this starter repository:** not yet captured. Do not present this README as proof of a completed trace. The app initializes a Langfuse callback when credentials are configured; verify the current SDK trace view after running.
