# Unit Converter API (ESOF401 Final Assignment)

## Team

| Name | Student ID | Responsibilities |
|---|---|---|
| Abdulaadhim Khaled Rajab Tiriki | 20222022783 | Application, logs, tests, Docker, Docker Compose |
| Moaad Sifelesllam Eruwab | 20222022782 | GitHub Actions, metrics, Prometheus, Grafana |

## Tools
- **Packaging:** Docker and Docker Compose
- **CI/CD:** GitHub Actions (build, test, package)
- **Monitoring:** Prometheus and Grafana

## Architecture

```mermaid
flowchart LR
    Dev[Developers] -->|git push| Repo[GitHub repository]
    Repo --> CI[GitHub Actions: build, test, package]
    User[User / curl] -->|HTTP requests| App
    subgraph Compose[Docker Compose]
        App[Unit Converter API :8000]
        Prom[Prometheus :9090]
        Graf[Grafana :3000]
        Prom -->|scrapes /metrics| App
        Graf -->|queries metrics| Prom
    end
    App -->|JSON logs| Logs[Container logs]
```

## Endpoints

| Endpoint | Description |
|---|---|
| `/` | Application and team information |
| `/health` | Health status |
| `/convert?value=10&from_unit=km&to_unit=miles` | Unit conversion |
| `/metrics` | Metrics for Prometheus |

Supported units: km/miles, kg/pounds, celsius/fahrenheit (both directions).

## How to run

Requirements: Docker with Docker Compose (GitHub Codespaces includes both).

```bash
git clone https://github.com/AbdulaadhimKhaledRajabTiriki/esof401-unit-converter.git
cd esof401-unit-converter
docker compose up -d --build
```

| Service | Address |
|---|---|
| Application | http://localhost:8000 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

In Codespaces, open these from the **Ports** tab. Grafana's first login is `admin` / `admin`. Keep the port private. The dashboard is under **Dashboards**.

## Generate traffic

```bash
for i in $(seq 1 60); do
  for q in "health" "convert?value=10&from_unit=km&to_unit=miles" "convert?value=10&from_unit=km&to_unit=kg" "convert?value=inf&from_unit=km&to_unit=miles"; do
    curl -s -o /dev/null "http://127.0.0.1:8000/$q"
  done
  sleep 1
done
```

## View logs

```bash
docker compose logs app
```

## Run the tests

```bash
pip install -r requirements.txt
pytest -v
```

## Stop

```bash
docker compose down
```

## AI assistance

We used an AI assistant (Claude) to write code and configuration files, explain concepts and debug errors. We ran and verified the system ourselves.
