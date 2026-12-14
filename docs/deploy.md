# Deploying Nexvia

The full demos are multi-service stacks (Kafka, Postgres, Redis, Feast, MLflow, Orthanc,
FastAPI workers, and ML models). Free PaaS tiers (Vercel, Render, Netlify, Railway) cannot
run both stacks as-is. This guide deploys them to a single **Oracle Cloud Always Free**
ARM VM, or a cheap x86 VPS if Oracle capacity is unavailable.

## Why not Vercel / Render?

- Vercel is static/serverless only: no Kafka, Orthanc, Postgres, or long-running workers.
- Render free is 512 MB / 0.1 CPU, sleeps after 15 minutes, has no Kafka or Orthanc, and
  free Postgres expires after 30 days.
- The fraud API (XGBoost + Feast + pandas) and imaging API/worker (PyTorch + DenseNet)
  do not fit the 512 MB free service reliably.
- Vercel/Render are still fine for a **static showcase page** (screenshots, metrics, repo
  links). They are not suitable for the actual running stacks.

## Oracle Cloud Always Free

Oracle's Always Free Ampere A1 allowance is **2 OCPU / 12 GB RAM** and **200 GB** of block
storage as of late 2026 (older guides say 4 OCPU / 24 GB; that changed in June 2026). A
credit or debit card is required for identity verification. Capacity can be tight; try
another availability domain or region if you get "out of capacity".

### 1. Create the instance

1. Oracle Cloud → Compute → Instances → Create instance.
2. Image: **Ubuntu 24.04**.
3. Shape: **VM.Standard.A1.Flex**, 2 OCPU, 12 GB memory.
4. Boot volume: within the 200 GB free allowance.
5. Add your SSH public key and note the **public IPv4 address**.
6. After boot, open the instance's subnet **Security List** and add ingress rules:
   - For direct IP access: TCP **22, 5173, 5174, 8000, 8001, 8042**.
   - If using Caddy/HTTPS (recommended with a domain): TCP **22, 80, 443** only.
   Do not open 5432 (Postgres) or 9092/9094 (Kafka).

### 2. Install Docker and clone

```bash
ssh -i /path/to/key ubuntu@<PUBLIC_IP>
sudo apt update && sudo apt install -y git curl
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker "$USER"
newgrp docker
git clone https://github.com/OmkarAla/nexvia.git
cd nexvia
```

Add swap if you want headroom while both stacks build and run:

```bash
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

### 3. Set the public URLs

The React dashboards are built with `VITE_API_URL` baked in. Use the VM's public IP (or
your HTTPS domain) so a visitor's browser does not call its own `localhost`.

Direct-IP mode:

```bash
cd AIML-01
PUBLIC_FRAUD_API_URL=http://<PUBLIC_IP>:8000 docker compose up -d --build

cd ../AIML-02
PUBLIC_IMAGING_API_URL=http://<PUBLIC_IP>:8001 \
PUBLIC_ORTHANC_URL=http://<PUBLIC_IP>:8042 \
docker compose up -d --build
```

Or put the variables in each project's `.env` (see `.env.example`) and run the same
commands. Rebuild the dashboard image whenever you change these values:

```bash
docker compose up -d --build dashboard
```

### 4. Live URLs

- Fraud: `http://<PUBLIC_IP>:5173` (API `http://<PUBLIC_IP>:8000/health`)
- Imaging: `http://<PUBLIC_IP>:5174` (API `http://<PUBLIC_IP>:8001/health`)

The imaging dashboard uses Orthanc for DICOMweb and falls back to the committed demo
studies through the API. The fraud default is the synthetic 5k demo; imaging ships the
six real NIH ChestX-ray14 studies.

### 5. Optional real IEEE-CIS fraud mode

The real 386-feature model is in `artifacts/ieee`; the IEEE data is not in git. From your
machine that has the local files:

```bash
# on the VM
mkdir -p ~/nexvia/AIML-01/data/ieee
```

```bash
# on your local machine
scp -i /path/to/key AIML-01/data/ieee/raw_30k.parquet \
  AIML-01/data/ieee/transactions.parquet \
  ubuntu@<PUBLIC_IP>:~/nexvia/AIML-01/data/ieee/
```

On the VM, build the feature table inside the already-built `aiml-01-seed` image (the host
does not need Python data dependencies):

```bash
cd ~/nexvia/AIML-01
docker run --rm \
  -v "$PWD/data/ieee:/app/data/ieee" \
  -v "$PWD/artifacts/ieee:/app/artifacts/ieee:ro" \
  aiml-01-seed:latest python scripts/build_ieee_real_demo.py
PUBLIC_FRAUD_API_URL=http://<PUBLIC_IP>:8000 \
  docker compose -f docker-compose.yml -f docker-compose.ieee.yml down -v
PUBLIC_FRAUD_API_URL=http://<PUBLIC_IP>:8000 \
  docker compose -f docker-compose.yml -f docker-compose.ieee.yml up -d --build
```

`down -v` clears the synthetic rows before seeding 2,000 real IEEE-CIS rows. The Kaggle
data stays on your server and is never committed.

### 6. Optional HTTPS with a domain (Caddy)

Point subdomains at the VM (for example `fraud.example.com`, `fraud-api.example.com`,
`imaging.example.com`, `imaging-api.example.com`, `orthanc.example.com`), open only
22/80/443, and use a Caddyfile like [`deploy/Caddyfile.example`](../deploy/Caddyfile.example).
Caddy obtains certificates automatically. Then rebuild the dashboards with the HTTPS
URLs:

```bash
PUBLIC_FRAUD_API_URL=https://fraud-api.example.com docker compose up -d --build dashboard
PUBLIC_IMAGING_API_URL=https://imaging-api.example.com \
PUBLIC_ORTHANC_URL=https://orthanc.example.com \
docker compose up -d --build dashboard
```

The APIs allow cross-origin requests (`allow_origins=["*"]`); Orthanc browser fetches have
a demo-file fallback through the API if CORS/direct access is unavailable.

## Notes

- **Always-on:** long-running services use `restart: unless-stopped`; Docker starts on
  boot. One-shot `seed` / `feast-materialize` jobs run once per `compose up`.
- **ARM:** Kafka, Orthanc, Postgres, Redis, and MLflow images publish `arm64`; Python
  dependencies build on A1. If a Python wheel is unavailable for ARM, use an x86 VM from
  cloud credits.
- **Free tier:** the VM is free while you stay inside the Always Free allowance; avoid
  paid block volumes or extra A1 capacity. Check the Oracle console for current limits.
- **Vercel/Render static option:** if you only need a link for a form, deploy a static
  landing page with the README screenshots, metrics, and repo links. That is not the
  running application.
