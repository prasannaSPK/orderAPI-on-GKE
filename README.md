# orderAPI-on-GKE
Code → Cloud Build → Artifact Registry → GKE → Test

# Orders API on GKE

A small FastAPI service, built with Cloud Build, stored in Artifact Registry and deployed to GKE with health probes.

## Flow

```
Code → Cloud Build → Artifact Registry → GKE → Test
```

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Liveness check |
| GET | `/ready` | Readiness check |
| POST | `/orders` | Create an order |
| GET | `/orders` | List orders |

Orders are kept in memory, so they are lost when the pod restarts.

## Files

- `main.py`: the API
- `Dockerfile`: how the image is built
- `gke.yaml`: the Kubernetes Deployment

## Steps

### 1. Create and connect to the cluster

```bash
gcloud services enable container.googleapis.com artifactregistry.googleapis.com cloudbuild.googleapis.com
gcloud container clusters create-auto orders-lab --region us-central1   # skip if it exists
gcloud container clusters get-credentials orders-lab --region us-central1
kubectl create namespace orders
```

### 2. Build and push the image

```bash
PROJECT=$(gcloud config get-value project)
gcloud artifacts repositories create orders-repo --repository-format=docker --location=us-central1   # skip if it exists
gcloud builds submit --tag us-central1-docker.pkg.dev/$PROJECT/orders-repo/orders-api:v1
```

### 3. Deploy

`gke.yaml` sets the image, CPU and memory requests, and the two probes.

```bash
kubectl apply -f gke.yaml
kubectl get pods -n orders -w
```

### 4. Test (once the pod is 1/1 Running)

```bash
kubectl port-forward -n orders deployment/orders-api 8000:8000
```

Open http://localhost:8000/docs.

## Issue fixed along the way

| Problem | Cause | Fix |
|---|---|---|
| Cloud Build failed with 403 | The build service account could not read the uploaded source | Granted it `roles/cloudbuild.builds.builder` |

## Status

- [x] Image built and pushed
- [x] Deployment manifest applied
- [ ] Pod confirmed `1/1 Running` (last seen `Pending`)
- [ ] API tested
- [ ] Probe failure exercises

## Clean up

This deletes the cluster and the image repository:

```bash
gcloud container clusters delete orders-lab --region us-central1
gcloud artifacts repositories delete orders-repo --location=us-central1
```
