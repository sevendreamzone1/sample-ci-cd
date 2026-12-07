# Sample CI/CD project

A small Python HTTP service with real HTTP tests, Docker packaging, and a GitHub Actions continuous integration and delivery pipeline. Python's standard library is sufficient; there are no packages to install.

## Run locally

Requires Python 3.12 or later. From this directory:

```powershell
python app.py
```

Open <http://localhost:8000> for the greeting and version, or <http://localhost:8000/health> for the health endpoint. Stop with Ctrl+C. Unknown routes return JSON with HTTP 404. Configure the service with `HOST`, `PORT`, and `APP_VERSION` environment variables.

## Run tests

```powershell
python -m unittest discover -s tests -v
```

The tests start a real HTTP server on a temporary port and check the greeting, version, response headers, health endpoint, query handling, and missing routes.

## Run with Docker

Requires Docker Engine or Docker Desktop with Linux containers:

```powershell
docker compose up --build -d
docker compose ps
docker compose logs app
docker compose down
```

The container runs as an unprivileged user and includes a health check. This uses Python's demonstration HTTP server; use a production application server when adapting the sample for production traffic.

## Enable the pipeline

Create an empty GitHub repository, then run the following with your repository URL:

```powershell
git init -b main
git add .
git commit -m "Add sample CI/CD project"
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Open the repository's **Actions** tab to watch the pipeline:

1. Pull requests targeting `main`, pushes to `main`, and `v*` tags run HTTP tests on Python 3.12 and 3.13.
2. After tests pass, Docker builds the image and runs HTTP smoke checks against a live container.
3. Successful pushes to `main` publish `ghcr.io/owner/repository:latest` and `:sha-<full-commit-sha>`. Version tags also publish their tag, such as `:v1.0.0`, without changing `latest`.

The workflow can also be started manually from the Actions tab. Publishing requires a run on `main` or a `v*` tag. Pull requests never publish. The workflow uses GitHub's built-in `GITHUB_TOKEN`; no custom registry secret is needed. Your repository or organization must allow GitHub Actions to write packages. Configure branch protection to require the test and container checks before merging if desired.

Create a release image after pushing your code:

```powershell
git tag v1.0.0
git push origin v1.0.0
```

## Deploy a published image

This sample automates **continuous delivery** to a container registry. Running a persistent deployment is an explicit step on your chosen Docker host; the workflow does not configure a cloud account or server.

Copy `compose.yaml` to your Docker host. In PowerShell, replace the image placeholder with the lowercase owner/repository and a published commit tag:

```powershell
$env:APP_IMAGE = "ghcr.io/owner/repository:sha-FULL_COMMIT_SHA"
docker compose pull
docker compose up -d --no-build
Invoke-RestMethod http://localhost:8000/health
```

For a private package, first run `docker login ghcr.io` using a credential with package read access. For public pulls, change the package visibility to public in GitHub's package settings. To roll back, set `APP_IMAGE` to a previously published commit tag and repeat the deployment commands. Save `APP_IMAGE=ghcr.io/owner/repository:sha-FULL_COMMIT_SHA` in a local `.env` file to retain the selection across shell sessions.

Workflow action documentation: [checkout](https://github.com/actions/checkout) and [setup-python](https://github.com/actions/setup-python).
