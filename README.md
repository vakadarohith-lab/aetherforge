# AetherForge

A cloud-integrated agentic AI research prototype.

## First milestone goal

Deploy a containerized application on AWS EC2, collect operational metrics with Prometheus, visualize them in Grafana, and generate evidence-based recommendations from the collected telemetry.

## Architecture

- AWS EC2
- Docker and Docker Compose
- Flask application
- Prometheus
- Grafana
- k6 or Locust for controlled traffic generation
- Python analysis service

## Team responsibilities

### Rohith — Cloud infrastructure and deployment

- AWS cloud environment setup
- Docker-based application deployment
- Application hosting and networking
- Prometheus metrics collection
- Grafana monitoring dashboard

### Intern 2 — Telemetry analysis and backend

- Application metric integration
- Python analysis service
- Prometheus query integration
- Threshold-based detection
- Evidence-based recommendations

## Safety principle

The prototype can generate recommendations, but it must not automatically modify cloud infrastructure.

## Milestone 2 minimal prototype

Rohith's model configuration, client, schemas and request-only evidence are in [milestone2/model](milestone2/model/README.md). This is separate from the earlier Milestone 1 deployment and does not claim a completed model-driven end-to-end PoC.

## Milestone 2 research contribution

See the [Milestone 2 index](milestone2/README.md) for Rohith's earlier contribution, section mapping, benchmark scripts, raw model evidence and verification summaries.

## Team Milestone 2 contributions

The [team contribution index](milestone2/README.md) includes Rohith, Ritik and Sandhya, the shared report/template and the supplied experiment evidence, with pending integration and validation stated explicitly.
