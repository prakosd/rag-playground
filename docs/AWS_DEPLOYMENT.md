# AWS Deployment Runbook (hands-on, beginner-friendly)

← Back to [README](../README.md) · concepts & architecture: [CLOUD_DEPLOYMENT.md](CLOUD_DEPLOYMENT.md) · security: [SECURITY.md](SECURITY.md)

This is the **how-to**. [CLOUD_DEPLOYMENT.md](CLOUD_DEPLOYMENT.md) explains *why* the
architecture is shaped the way it is (and validates the three-tier split); this page gives
**exact, copy-pasteable steps** to get `rag-playground` running on AWS, written for someone
new to AWS. Work top-to-bottom.

## TL;DR

| | |
| --- | --- |
| **Goal** | Copy-pasteable steps to get `rag-playground` live on AWS, written for someone new to AWS. |
| **Stage 1 (main goal)** | The whole app in **one container** + **S3** for files + a **disk volume** for the index → a working, shareable URL. |
| **Stage 2 (scale-out)** | Split the **frontend** and **backend** once you need to scale them independently. |
| **Don't skip** | Keep API keys in **Secrets Manager** (never in an image), and **delete resources** when done — you are billed while they run. |

> 💡 **New to AWS? Read this first.** You are renting three kinds of thing: **compute**
> (something that runs the app — EC2 or ECS/Fargate), **storage** (durable files — S3 and a
> disk volume), and **secrets** (API keys — Secrets Manager). Everything below is just
> wiring those together. **You will be charged** while resources run — see
> [§ Costs & cleanup](#costs--cleanup) and delete things when you are done.

## Contents

- [What you'll build](#what-youll-build)
- [Prerequisites](#prerequisites)
- [Step 0 — test the whole stack locally first](#step-0--test-the-whole-stack-locally-first)
- [Stage 1 — get it live (pick one)](#stage-1--get-it-live-pick-one)
  - [Option A — one EC2 instance (gentlest)](#option-a--one-ec2-instance-gentlest)
  - [Option B — ECS Fargate (no servers to manage)](#option-b--ecs-fargate-no-servers-to-manage)
- [Storage: S3 + a volume for the index](#storage-s3--a-volume-for-the-index)
- [Secrets: never bake keys into an image](#secrets-never-bake-keys-into-an-image)
- [Stage 2 — split frontend and backend (scale-out)](#stage-2--split-frontend-and-backend-scale-out)
- [Mapping to your "3 frontend / 2 backend / 1 storage" idea](#mapping-to-your-3-frontend--2-backend--1-storage-idea)
- [Costs & cleanup](#costs--cleanup)
- [Security checklist](#security-checklist)
- [Troubleshooting](#troubleshooting)

---

## What you'll build

**Stage 1 (this guide's main goal):** the whole app in **one container** on AWS, with durable
files in **S3** and the vector index on a **disk volume**. This is the fastest way to get a
working, shareable URL.

```mermaid
flowchart LR
  User(("User")) --> HTTPS["HTTPS"]
  HTTPS --> App["rag-playground container<br/>(EC2 or ECS Fargate)<br/>Streamlit + libraries in-process"]
  App --> Vol["Disk volume<br/>EBS / EFS<br/>Chroma index + sessions"]
  App --> S3["S3 bucket<br/>durable + exported artifacts"]
  App --> Sec["Secrets Manager<br/>AWS_* · OPENAI_API_KEY · ZIP_SIGNING_SECRET"]
  App --> LLM["Amazon Bedrock / OpenAI"]
```

**Stage 2 (later):** split the UI from the compute so they scale independently — covered in
[§ Stage 2](#stage-2--split-frontend-and-backend-scale-out). The Stage-1/Stage-2 reference
diagrams live in [CLOUD_DEPLOYMENT.md § 4](CLOUD_DEPLOYMENT.md#4-reference-architecture).

## Prerequisites

1. **An AWS account.** The [free tier](https://aws.amazon.com/free/) covers a *small* instance
   (`t3.micro`/`t2.micro`) for 12 months; note the `t3.large` recommended below for crawling is
   **not** free-tier eligible (see [§ Costs & cleanup](#costs--cleanup)).
2. **AWS CLI v2** installed and configured: `aws configure` (set your access key, secret, and
   default region, e.g. `ap-southeast-1`). Verify with `aws sts get-caller-identity`.
3. **Docker** installed locally (to build the image).
4. This repo cloned locally.

Throughout, replace the placeholders: `<ACCOUNT_ID>` (12 digits), `<REGION>` (e.g.
`ap-southeast-1`), `<BUCKET>` (a globally-unique S3 name).

## Step 0 — test the whole stack locally first

Before touching AWS, prove the container works with the bundled
[`docker-compose.yml`](../docker-compose.yml) (frontend + backend + a MinIO object store that
behaves like S3):

```bash
docker compose up frontend      # Stage 1: just the app in one container → http://localhost:8501
# or the full split to rehearse Stage 2:
docker compose up               # frontend + backend + MinIO (S3-compatible)
```

If that works, AWS is mostly "the same container, somewhere else."

## Stage 1 — get it live (pick one)

Both options run the **same** image built from the repo's
[`Dockerfile`](../Dockerfile) (crawl-capable: it bundles Chromium + Tesseract and needs a
large `/dev/shm`). Start with **Option A** if you are new; move to **Option B** when you want
AWS to manage the servers for you.

### Option A — one EC2 instance (gentlest)

One virtual machine, running Docker. Easiest to picture, cheapest to start.

1. **Launch an instance.** EC2 → Launch instance → Amazon Linux 2023, size `t3.large` (crawling
   needs memory — note this size is **not** free-tier eligible), 30 GB disk. Create/download a
   key pair. In the security group, allow inbound **22** (SSH, your IP only) and **8501** (the app).
2. **Connect and install Docker:**
   ```bash
   ssh -i your-key.pem ec2-user@<PUBLIC_IP>
   sudo dnf update -y && sudo dnf install -y docker git
   sudo systemctl enable --now docker
   sudo usermod -aG docker ec2-user   # log out/in so `docker` works without sudo
   ```
3. **Get the image onto the box.** Either `git clone` the repo and `docker build -t rag-playground .`,
   or pull from ECR (see [Option B step 1](#option-b--ecs-fargate-no-servers-to-manage)).
4. **Run it** with a persistent volume for the index/sessions and your region for Bedrock:
   ```bash
   docker run -d --restart unless-stopped \
     --shm-size=2g -p 8501:8501 \
     -v /home/ec2-user/data:/data/sessions \
     -e SESSIONS_ROOT=/data/sessions \
     -e AWS_REGION=<REGION> \
     --name rag rag-playground
   ```
   The `-v` maps a host directory (persisted on the instance's EBS disk) so your Chroma index
   and session files survive restarts.
5. **Open** `http://<PUBLIC_IP>:8501`. 🎉
6. **Add HTTPS** (recommended before sharing): put the instance behind an **Application Load
   Balancer** with an ACM certificate, or run Caddy/Nginx on the box for TLS. Keep port 8501
   private once the LB terminates TLS.

> For real durability and credentials, add [S3](#storage-s3--a-volume-for-the-index) and
> [Secrets Manager](#secrets-never-bake-keys-into-an-image) (next sections) instead of baking
> keys into the `docker run` line.

### Option B — ECS Fargate (no servers to manage)

Fargate runs your container without you managing a VM. More moving parts, but the standard
production shape.

1. **Create a registry and push the image** (ECR):
   ```bash
   aws ecr create-repository --repository-name rag-playground --region <REGION>
   aws ecr get-login-password --region <REGION> \
     | docker login --username AWS --password-stdin <ACCOUNT_ID>.dkr.ecr.<REGION>.amazonaws.com
   docker build -t rag-playground .
   docker tag rag-playground <ACCOUNT_ID>.dkr.ecr.<REGION>.amazonaws.com/rag-playground:latest
   docker push <ACCOUNT_ID>.dkr.ecr.<REGION>.amazonaws.com/rag-playground:latest
   ```
2. **Create an ECS cluster** (Fargate): ECS console → Create cluster → *Networking only*.
3. **Create a task definition** (Fargate, 2 vCPU / 4+ GB). Container image = the ECR URI above,
   port **8501**. Add environment variables (`SESSIONS_ROOT=/mnt/data/sessions`, `AWS_REGION`,
   `STORAGE_BACKEND=s3`, `STORAGE_S3_BUCKET=<BUCKET>`) and the secrets (next section). **Mount an
   EFS volume** at `/mnt/data` so the Chroma index persists (Fargate's own disk is ephemeral):
   create an EFS file system in the service's VPC (EFS console → Create), add it as an **EFS
   volume** on the task definition, mount that volume at `/mnt/data` in the container, and allow
   NFS (port **2049**) from the task's security group to the EFS mount targets.
4. **Create a service** with an **Application Load Balancer** (HTTPS via an ACM cert) targeting
   port 8501, in **private subnets** with the ALB public.
5. **Verify** at the ALB's HTTPS URL.

> **Crawling (Step 1) on Fargate** needs the crawl-capable image and ~2 GB shared memory, but
> Fargate's `/dev/shm` is small and **cannot be resized** (the `shm-size` / `sharedMemorySize`
> task setting is EC2-launch-type only), so Chromium may crash on heavy pages. Prefer the **EC2
> option** (which can set `--shm-size=2g`) or run the browser with `--disable-dev-shm-usage`.

> **Automate the build & rollout (CI/CD).** Once the ECR repo + ECS service exist, you need not
> run the `docker build`/`push`/`update-service` by hand: the opt-in, manual-trigger
> [`deploy-frontend.yml`](../.github/workflows/deploy-frontend.yml) does it for you — mirroring the
> backend's [`deploy-backend.yml`](../.github/workflows/deploy-backend.yml) and sharing its OIDC
> role, region, and cluster. See
> [CICD_GITHUB_ACTIONS.md § Deploy the frontend](CICD_GITHUB_ACTIONS.md#deploy-the-frontend).

## Storage: S3 + a volume for the index

Two different needs, two different stores (this is the one AWS subtlety worth understanding):

| What | Where | How |
| --- | --- | --- |
| **Durable artifacts** — crawl Markdown, exported zips, histories | **S3** | Set `STORAGE_BACKEND=s3` + `STORAGE_S3_BUCKET` (+ optional `STORAGE_S3_PREFIX`). The app uses the opt-in [`artifact_store_s3`](../src/artifact_store_s3/README.md) backend. |
| **The vector index** — ChromaDB (SQLite + files) | **A disk volume** (EBS on EC2, **EFS** on Fargate) | ChromaDB **cannot be pointed directly at S3**; mount a volume and set `SESSIONS_ROOT` to it. |

```bash
aws s3 mb s3://<BUCKET> --region <REGION>          # create the bucket
# then run the container with:
#   -e STORAGE_BACKEND=s3 -e STORAGE_S3_BUCKET=<BUCKET> -e AWS_REGION=<REGION>
```

> ⚠️ Turning on `STORAGE_BACKEND=s3` (like `BACKEND_MODE=http`) makes the app **refuse to start**
> until you also override `ZIP_SIGNING_SECRET` — do the [§ Secrets](#secrets-never-bake-keys-into-an-image)
> step at the same time.

Grant the instance/task an **IAM role** with least-privilege access to just that bucket (and
let the role — not keys — provide AWS credentials). See
[CLOUD_DEPLOYMENT.md § 5](CLOUD_DEPLOYMENT.md#5-storage-abstraction-design-b2b4) for the design.

## Secrets: never bake keys into an image

Store `AWS_*` (if not using a role), `OPENAI_API_KEY`, and **`ZIP_SIGNING_SECRET`** in AWS
Secrets Manager (or SSM Parameter Store), and inject them as environment variables at runtime.

```bash
aws secretsmanager create-secret --name rag/openai --secret-string '{"OPENAI_API_KEY":"sk-..."}'
aws secretsmanager create-secret --name rag/zip --secret-string '{"ZIP_SIGNING_SECRET":"<long-random-string>"}'
```

- In an **ECS task definition**, reference them under `secrets:` so they arrive as env vars.
- On **EC2**, fetch them at boot (e.g. `aws secretsmanager get-secret-value`) and export before
  `docker run`.
- `ZIP_SIGNING_SECRET` is **dual-purpose** (it signs downloadable zips *and* derives the
  credential-encryption key), so you **must** override the shipped development default per
  deployment. On a networked deployment (`BACKEND_MODE=http` or `STORAGE_BACKEND=s3`) the app
  **refuses to start** while the default is in use; only single-user local runs continue (with a
  loud warning). See [SECURITY.md](SECURITY.md).

## Stage 2 — split frontend and backend (scale-out)

Stage 2 runs the **UI** and the **compute** as separate services so they scale independently —
this is the "3 frontend / 2 backend" shape. It becomes fully useful once the app's HTTP offload
covers every step (`BACKEND_MODE=http`); see the roadmap in
[CLOUD_DEPLOYMENT.md § 9](CLOUD_DEPLOYMENT.md#9-staged-roadmap).

1. **Deploy the backend** as its own service from [`Dockerfile.backend`](../Dockerfile.backend)
   (query-only, no browser — stays small) on ECS Fargate, reading `ARTIFACTS_ROOT` from the
   shared store. This image serves the Step 2 index job and the Steps 3–5 read path; to **also**
   offload the Step 1 crawl, build a crawl-capable backend image (add the `[crawl]` extra +
   Chromium/Tesseract — see the [`Dockerfile.backend`](../Dockerfile.backend) header) and point
   its `ARTIFACTS_ROOT` at the same shared store as the frontend's `SESSIONS_ROOT`.
2. **Point the frontend at it:** set `BACKEND_MODE=http` and `BACKEND_URL=https://<backend-host>`
   on the frontend. The frontend then calls the backend over HTTP instead of running compute in-process.
3. **Host the UI cheaply (optional):** keep the Streamlit UI on **Streamlit Community Cloud**
   (it auto-deploys from GitHub — see [CICD_GITHUB_ACTIONS.md](CICD_GITHUB_ACTIONS.md)) and set
   `BACKEND_URL` to your AWS backend. The UI stays light; AWS does the heavy lifting. **A public
   backend must be authenticated** — set `BACKEND_AUTH_TOKEN` (the same value on the backend and
   the frontend) so every route except `/health` requires an `X-Backend-Token` header, and still
   keep it behind the ALB; never expose it open.
4. **Scale-out needs shared state:** multiple frontend instances must share session/conversation
   state and jobs (a distributed queue + a state DB) — the Stage-2 future items in
   [CLOUD_DEPLOYMENT.md § 4](CLOUD_DEPLOYMENT.md#4-reference-architecture).

## Mapping to your "3 frontend / 2 backend / 1 storage" idea

Your instinct is sound and is exactly Stage 2:

| Your node | AWS shape |
| --- | --- |
| 3 × frontend | 3 Streamlit tasks behind one ALB (or Streamlit Community Cloud instances) with `BACKEND_MODE=http` |
| 2 × backend | 2 FastAPI/Fargate tasks behind an internal ALB, auto-scaled |
| 1 × storage | **S3** (durable artifacts) + **EFS** (shared Chroma index) — "storage" is managed services, not a node you run |

One nuance: "storage" on AWS is **managed services** (S3/EFS), not a server you operate — so you
don't run a storage "node," you just point the others at S3/EFS.

## Costs & cleanup

- **Biggest costs:** the compute (EC2/Fargate running 24/7), the ALB (~hourly), and NAT/egress.
  S3 and Secrets Manager are cheap at this scale; LLM calls bill separately (Bedrock/OpenAI).
- **Stop paying** when experimenting: `docker stop rag` and **stop/terminate the EC2 instance**,
  or set the ECS service desired count to 0. Delete the ALB, EFS, and ECR images you don't need.
- Tear down everything with: terminate EC2 / delete ECS service + cluster, `aws s3 rb
  s3://<BUCKET> --force`, delete the ALB, EFS, ECR repo, and the secrets.

## Security checklist

Full audit and the canonical [deployment hardening checklist](SECURITY.md#deployment-hardening-checklist)
live in [SECURITY.md](SECURITY.md); the operational essentials for this runbook:

- Secrets in Secrets Manager/SSM, injected as env vars — **never** in the image or git.
- Override `ZIP_SIGNING_SECRET` per deployment.
- Terminate **TLS at the ALB**; keep container ports (8501/8000) private.
- Least-privilege **IAM roles** for S3/EFS; no long-lived keys on the box when a role works.
- For shared/multi-tenant crawl, enable the crawler's SSRF guard (`BLOCK_PRIVATE_NETWORKS=true`
  on the backend) **and** restrict **network egress** (deny RFC1918/link-local/metadata ranges)
  as defense in depth.
- A public Stage-2 backend **must** require auth — set `BACKEND_AUTH_TOKEN` on the backend and
  frontend, and leave `ALLOW_PAGE_SCRIPTS` unset. See
  [SECURITY.md](SECURITY.md#networked-backend-hardening).

## Troubleshooting

- **App starts but crawling crashes** → `/dev/shm` too small; ensure `--shm-size=2g` (EC2) or
  enough task memory (Fargate).
- **`SSL: CERTIFICATE_VERIFY_FAILED`** → a TLS-intercepting proxy; provide a correct CA bundle in
  the container environment rather than disabling verification.
- **Semantic search over an imported sample fails** → the bundled index embeds with Amazon Titan,
  so the task/instance role needs Bedrock access in `AWS_REGION` (see the detailed note below).
- **Index disappears after a redeploy** → it was on ephemeral disk; mount EBS/EFS and point
  `SESSIONS_ROOT` at it.

### Bedrock embeddings: `ValidationException: Operation not allowed`

If **semantic search / RAG chat** fails — and on Step 5 the chat shows the generic *"Something got
in the way…"* reply — the real cause is usually the **embedding** model, **not** the chat model.
Confirm by reading the terminal or the session log (`outputs/streamlit_sessions/<session>/…`): a
line like

```text
rag_engine.retrieval Semantic search failed …: An error occurred (ValidationException) when
calling the InvokeModel operation: Operation not allowed
```

(with a traceback through `langchain_aws/embeddings/bedrock.py`) means Amazon Bedrock refused to
run the Titan **embedding** model `amazon.titan-embed-text-v2:0` — used to embed your query — in
the configured region. `Operation not allowed` means the model is **not authorized / not available
for on-demand `InvokeModel`** there. This is common after AWS retired the Bedrock "Model access"
page (the console can say access is auto-enabled while the API still refuses). The **chat** model
is fine here; retrieval just returns 0 chunks and the turn is reported as failed.

**Diagnose** (use your `AWS_REGION`):

```bash
aws bedrock get-foundation-model-availability \
  --region <REGION> --model-id amazon.titan-embed-text-v2:0
```

`authorizationStatus: NOT_AUTHORIZED` confirms the cause.

**Fix (easiest first):**

1. **Go local for retrieval (recommended for dev):** re-build the index in **Step 2** with the
   **local offline embedder** (`all-MiniLM-L6-v2`). Semantic search / RAG then need no Bedrock at
   all; the chat model still answers Steps 4–5. One-time ~80 MB download. (If you only have the
   sample *index*, import a **Crawl results** sample first, then index it with the local embedder.)
2. **Enable the model:** Bedrock console → your region → **Model access** → enable **Titan Text
   Embeddings V2**, then re-run the CLI above until it reports `AUTHORIZED`. The IAM role also needs
   `bedrock:InvokeModel` on the model ARN — see [Bedrock IAM policy (least privilege)](BEDROCK_IAM_POLICY.md)
   for a ready-to-use policy (with placeholders) and how to keep it in sync as models change.
3. **Mind the region/profile split:** the chat catalog uses `apac.*` cross-region inference
   profiles tuned for `ap-southeast-2`, but the embedding model uses the plain id
   `amazon.titan-embed-text-v2:0`. Simply switching `AWS_REGION` can fix embeddings but break the
   `apac.*` chat profiles — so prefer (1) or (2). Embeddings are model-specific, not
   region-specific: an index built with Titan queries fine from any region that can invoke the
   same model id.

---

See also: [CLOUD_DEPLOYMENT.md](CLOUD_DEPLOYMENT.md) (architecture & readiness) ·
[CICD_GITHUB_ACTIONS.md](CICD_GITHUB_ACTIONS.md) (automate the build/deploy) ·
[CONFIGURATION.md](CONFIGURATION.md) (every setting) ·
[BEDROCK_IAM_POLICY.md](BEDROCK_IAM_POLICY.md) (least-privilege Bedrock policy).
