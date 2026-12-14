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

## No credit card: run on your PC + Tailscale Funnel

Tailscale Funnel is free on the Personal plan and needs no credit card. It gives stable
HTTPS URLs on `*.ts.net` while your PC, Docker, and Tailscale are running. Funnel only
allows three public ports (**443, 8443, 10000**), so use Caddy to put each project's
dashboard + API + Orthanc behind one port.

```bash
# from the repo root, with both stacks already running
docker run -d --name nexvia-caddy --restart unless-stopped \
  -p 8443:8443 -p 8444:8444 \
  -v "${PWD}/deploy/Caddyfile.funnel:/etc/caddy/Caddyfile:ro" \
  caddy:2
```

Rebuild the dashboards so they call the same-origin `/api` paths (and `/orthanc` for
imaging):

```bash
cd AIML-01
PUBLIC_FRAUD_API_URL=/api docker compose up -d --build dashboard

cd ../AIML-02
PUBLIC_IMAGING_API_URL=/api PUBLIC_ORTHANC_URL=/orthanc docker compose up -d --build dashboard
```

Install Tailscale and expose the two Caddy ports:

```powershell
winget install -e --id Tailscale.Tailscale
tailscale up
tailscale funnel --bg --https=443 http://localhost:8443
tailscale funnel --bg --https=8443 http://localhost:8444
tailscale funnel status
```

The status output gives your public URLs:

- **Fraud:** `https://<machine>.<tailnet>.ts.net`
- **Imaging:** `https://<machine>.<tailnet>.ts.net:8443`

Tailscale may open a browser to enable HTTPS certificates/Funnel for the tailnet; follow
that prompt. The free plan is for non-commercial use and has unspecified bandwidth limits.
The links stay live only while the PC, Docker Desktop, the stacks, Caddy, and Tailscale are
running. Shut down or sleep the PC and the links stop.

## Oracle Cloud Always Free (requires a credit/debit card)

Oracle's Always Free Ampere A1 allowance is **2 OCPU / 12 GB RAM** and **200 GB** of block
storage as of late 2026 (older guides say 4 OCPU / 24 GB; that changed in June 2026).
Capacity can be tight; try another availability domain or region if you get "out of
capacity".

**Card requirement:** Oracle accepts a credit card or a debit card that works like a
credit card — a major logo (Visa, Mastercard, Amex, Discover) and **no PIN required for
the transaction**. It rejects PIN-only debit cards, prepaid cards, virtual cards, and
single-use cards. The card is only for identity verification: Oracle may place a temporary
authorization hold (around US$1), which the bank usually reverses in 3–5 days. Make sure
your bank has online/international transactions enabled for the card, and use a card in
your own name. You do **not** need to upgrade to Pay As You Go inside the free tier.

### 1. Create the instance (console walkthrough)

Sign in, open the hamburger menu → **Compute → Instances → Create instance**. The form has
several collapsible sections; use these values for each.

**Instance information**
- Name: `nexvia`
- Compartment: your root compartment
- Availability domain: pick the first one. If creation later fails with capacity, pick
  another AD.
- Capacity type: `On-demand` if shown

**Image and shape**
- Click **Change image** → **Platform images** → **Canonical Ubuntu** → **24.04** (22.04
  also works) → **Select image**.
- Click **Change shape** → **Ampere** → **VM.Standard.A1.Flex**.
- Set **OCPU count: 1**, **Memory: 6 GB**. If the console allows 2 OCPU / 12 GB and shows
  Always Free eligible, use that instead.
- Confirm the **Always Free eligible** label.
- Click **Select shape**.

**Networking / Primary VNIC**
- Virtual cloud network compartment: root
- Virtual cloud network: choose your default VCN. If there is none, choose **Create new
  virtual cloud network**, accept its default name, and let it create a **public subnet**
  (Internet Gateway is created automatically).
- Subnet: choose a **public** subnet.
- **Use network security groups to control traffic**: leave unchecked.
- **Assign a public IPv4 address**: select this.
- Leave private IP address, hostname, and any "Show advanced options" fields at defaults.

**Add SSH keys**
- Recommended: **Generate a key pair for me**, then click **Save private key** and **Save
  public key**. The private key downloads as something like `ssh-key-2026-...key`; keep it.
- Or choose **Upload public key** and paste your `.pub`.
- Do not close this page until both downloads complete.

**Boot volume**
- Enable **Use a custom boot volume size** (or **Specify a custom boot volume size**).
- Size: **100 GB** (200 GB is the free cap; 100 is plenty).
- Performance: Balanced/default. Encryption: default. Add no block volumes.

**Tags / Advanced options**
- Leave tags blank and all Advanced options/defaults unchanged. You do not need Oracle
  Cloud Agent or Monitoring for this deployment.

Click **Create**. Wait for the instance to change from **Provisioning** to **Running**.
Open the instance and copy the **Public IPv4 address** under **Primary VNIC**. The Ubuntu
login user is `ubuntu`.

### 2. Open the ports in the subnet's Security List

Instance page → click the VCN link → **Subnets** → your subnet → **Security Lists** →
**Default Security List** → **Add Ingress Rules**. Add one rule per port:

| Field | Value |
|---|---|
| Stateless | unchecked |
| Source Type | CIDR |
| Source CIDR | `0.0.0.0/0` |
| IP Protocol | TCP |
| Source Port Range | All |
| Destination Port Range | `5173` (then repeat for `5174`, `8000`, `8001`, `8042`) |

Leave the existing SSH (22) rule. Add the rules and save. Do not open 5432, 5433, 9092,
9094, or 5000.

### 3. Install Docker and clone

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

### 4. Set the public URLs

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

### 5. Live URLs

- Fraud: `http://<PUBLIC_IP>:5173` (API `http://<PUBLIC_IP>:8000/health`)
- Imaging: `http://<PUBLIC_IP>:5174` (API `http://<PUBLIC_IP>:8001/health`)

The imaging dashboard uses Orthanc for DICOMweb and falls back to the committed demo
studies through the API. The fraud default is the synthetic 5k demo; imaging ships the
six real NIH ChestX-ray14 studies.

### 6. Optional real IEEE-CIS fraud mode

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

### 7. Low-memory mode: 1 OCPU / 6 GB

Both stacks together used about **5.5 GB** with MLflow running; MLflow alone was ~2.2 GB.
On a 1 OCPU / 6 GB A1 instance:

1. Add 4–6 GB swap (commands above).
2. Build one stack at a time; first builds are slow on one vCPU.
3. Start the fraud stack, then stop MLflow to free ~2.2 GB:
   ```bash
   cd ~/nexvia/AIML-01
   docker compose stop mlflow
   # optional: redis is not used by the demo
   docker compose stop redis
   ```
   If you later run `docker compose up -d` for that project, stop MLflow again.
4. Start imaging. Check memory:
   ```bash
   free -h
   docker stats --no-stream --format '{{.Name}}\t{{.MemUsage}}'
   ```
5. If it is still tight, stop the fraud producer (`docker compose stop producer`) while
   presenting — the seeded alerts remain, only the live feed stops. Or run one stack at a
   time.
6. If your tenancy allows a second Always Free 1/6 instance, splitting fraud and imaging
   across two VMs gives each stack its own CPU/RAM.

With 1 vCPU, image builds and the first Torch inference are slow; that is expected. Do not
add paid shapes or block volumes.

### 8. Optional HTTPS with a domain (Caddy)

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
