# ALCF Tool Server - Deployment Guide

## 🎯 Single-Command Deployment

```bash
cd /Users/adityatanikanti/Codes/openapi-servers/servers/alcf/helm-chart
./deploy.sh
```

That's it! Everything is automated.

## 📋 What the Script Does

1. **Verifies** your kubectl context is correct
2. **Builds** the Docker image
3. **Pushes** to Harbor registry  
4. **Checks** for image pull secret
5. **Deploys** to Kubernetes
6. **Waits** for pods to be ready
7. **Shows** deployment status

## 🔧 Prerequisites

Before running `deploy.sh`, ensure:

1. **Docker logged in:**
   ```bash
   docker login goharbor.alcf.anl.gov
   ```

2. **Kubectl context set:**
   ```bash
   kubectl config use-context alcf-cloud-testbed-mdclimsim
   ```

3. **Image pull secret exists** (script will warn you if missing):
   ```bash
   kubectl create secret docker-registry goharborcred \
     --docker-server=goharbor.alcf.anl.gov \
     --docker-username=<your-username> \
     --docker-password=<your-password> \
     --docker-email=<your-email> \
     --namespace=alcf-cloud-testbed-dataserviceprototype
   ```

## 🚀 Deployment Output

```
==================================
ALCF Tool Server Deployment
==================================
Version: v1.0.0
Namespace: alcf-cloud-testbed-dataserviceprototype

[1/6] Verifying Kubernetes context...
✓ Context verified

[2/6] Building Docker image...
✓ Image built

[3/6] Pushing image to registry...
✓ Image pushed

[4/6] Checking image pull secret...
✓ Secret exists

[5/6] Deploying to Kubernetes...
✓ Deployment applied

[6/6] Waiting for rollout...
✓ Deployment successful!

==================================
Deployment Complete!
==================================
```

## ✅ Verify Deployment

```bash
# Check pods are running
kubectl get pods -l app=alcf-tool-server

# View logs
kubectl logs -l app=alcf-tool-server -f

# Test the service
kubectl port-forward service/alcf-tool-server 8000:80
curl http://localhost:8000/
```

## 🔍 Troubleshooting

### Script fails at "Verifying context"
```bash
# Set correct context
kubectl config use-context alcf-cloud-testbed-mdclimsim
```

### Script fails at "Pushing image"
```bash
# Login to Harbor
docker login goharbor.alcf.anl.gov
```

### Pods stuck in ImagePullBackOff
```bash
# Check if secret exists
kubectl get secret goharborcred -n alcf-cloud-testbed-dataserviceprototype

# Create if missing (see Prerequisites above)
```

### Pods stuck in CrashLoopBackOff
```bash
# Check logs
kubectl logs -l app=alcf-tool-server --tail=50

# Check pod details
kubectl describe pod -l app=alcf-tool-server
```

### Service not responding
```bash
# Check endpoints
kubectl get endpoints alcf-tool-server

# If empty, pods aren't healthy - check logs
kubectl logs -l app=alcf-tool-server
```

## 🔄 Update Deployment

Deploy a new version:

```bash
./deploy.sh v1.1.0
```

Or manually update:

```bash
# Edit values.yaml to change image tag
vim values.yaml

# Re-run deployment
./deploy.sh
```

## 🗂️ File Structure

```
servers/alcf/
├── main.py              # FastAPI application
├── requirements.txt     # Python dependencies
├── Dockerfile          # Container build
├── README.md           # API documentation
├── DEPLOY.md           # This file
└── helm-chart/
    ├── Chart.yaml      # Helm metadata
    ├── values.yaml     # Config (edit this)
    ├── deploy.sh       # Deployment script (run this)
    ├── README.md       # Detailed K8s docs
    └── templates/
        └── alcf-tool-server.yaml  # All K8s resources
```

## 💡 Tips

- **First deployment:** Run `./deploy.sh` and follow prompts
- **Quick updates:** Just run `./deploy.sh v1.X.X` with new version
- **Check logs first:** Most issues visible in `kubectl logs`
- **Use port-forward:** Test before enabling ingress
- **Keep it simple:** Single file, single command

## 📚 More Info

- API docs: `README.md`
- K8s details: `helm-chart/README.md`
- Features: `FEATURES.md`
- Examples: `example_usage.py`

