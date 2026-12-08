# Deployment research

Checked on 8 December 2026.

## Continuous delivery and continuous deployment

- **Continuous delivery:** every change on `main` produces a releasable artifact; a person
  decides when to release it.
- **Continuous deployment:** every change that passes the pipeline goes to production
  automatically.

This project deploys continuously: tests, then image build and smoke test, then publication,
then a call to the host. A failing step stops the chain, so a broken version is not deployed.

## Image registry

| Registry | Notes |
|---|---|
| **GitHub Container Registry** (chosen) | Next to the code; GitHub Actions logs in with its own token, no extra secret |
| Docker Hub | Widely used, but needs a separate account and access token |

Each image is tagged `latest` and with the commit SHA, so a previous version can be redeployed.

## Hosting

| Solution | Open source | Cost | Assessment |
|---|---|---|---|
| **Render** (chosen) | No | Free instance type | Runs a public Docker image, HTTPS included, deploy hook for CD |
| Hugging Face Spaces (Docker) | No | The documentation says Docker Spaces now require a paid plan | Discarded |
| Coolify | Yes | Free software, but needs your own server | Discarded: no server available |
| Dokku | Yes | Free software, but needs your own server | Discarded: no server available |

The assignment asks for an open source hosting solution. Coolify and Dokku are the open source
options, but both only provide the platform software: a server still has to be paid for. Render
is not open source; it was chosen because it hosts this open source stack for free.

### Limits of the Render free instance

- The service stops after 15 minutes without traffic; the next request takes about a minute.
- 750 instance hours per workspace per month.
- The file system is not persistent (no impact: the API stores nothing).
- An image-based service is not redeployed when the `latest` tag changes, hence the deploy hook.

For a real production use, we would need a paid instance, authentication, monitoring of
predictions and data drift, and a staging environment.

## Setting up the deployment

1. Merge into `main`: the pipeline publishes the image.
2. On GitHub, make the `car-pricing-api` package public.
3. On Render: New, then Blueprint, select this repository and apply.
4. In the service settings, copy the deploy hook URL.
5. Add it as the GitHub Actions secret `RENDER_DEPLOY_HOOK_URL`.
6. Check: `uv run python scripts/smoke_test.py https://<service>.onrender.com`

## Sources

- <https://render.com/docs/free>
- <https://render.com/docs/deploying-an-image>
- <https://render.com/docs/blueprint-spec>
- <https://huggingface.co/docs/hub/en/spaces-overview>
- <https://coolify.io/docs>
- <https://dokku.com/docs>
