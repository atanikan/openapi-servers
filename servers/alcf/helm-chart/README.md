# ALCF Tool Server - Kubernetes Deployment

Simple, single-file Kubernetes deployment for ALCF Tool Server.

## Prerequisites

- Docker access to `goharbor.alcf.anl.gov`
- kubectl configured with context: `alcf-cloud-testbed-mdclimsim`
- Access to namespace: `alcf-cloud-testbed-dataserviceprototype`

## Quick Deploy

```bash
cd helm-chart
./deploy.sh v1.0.0
```

That's it! The script will:
1. Verify your Kubernetes context
2. Build the Docker image
3. Push to Harbor registry
4. Check for image pull secret
5. Deploy to Kubernetes
6. Wait for pods to be ready

## Manual Deployment

If you prefer manual steps:

```bash
# 1. Set context
kubectl config use-context alcf-cloud-testbed-mdclimsim
kubectl config set-context --current --namespace=alcf-cloud-testbed-dataserviceprototype

# 2. Build and push
cd /Users/adityatanikanti/Codes/openapi-servers/servers/alcf
docker build -t goharbor.alcf.anl.gov/alcf-dataserviceprototype/alcf-tool-server:v1.0.0 .
docker login goharbor.alcf.anl.gov
docker push goharbor.alcf.anl.gov/alcf-dataserviceprototype/alcf-tool-server:v1.0.0

# 3. Deploy
cd helm-chart
helm template alcf-tool-server . --namespace alcf-cloud-testbed-dataserviceprototype > deployment.yaml
kubectl apply -f deployment.yaml

# 4. Verify
kubectl get pods -l app=alcf-tool-server
```

## Configuration

Edit `values.yaml` to change:
- Image version
- Number of replicas
- Resource limits
- Enable ingress for external access

```yaml
alcf_tool_server:
  image: goharbor.alcf.anl.gov/alcf-dataserviceprototype/alcf-tool-server:v1.0.0
  replicas: 2
  ingress:
    enabled: false  # Set to true for external access
```

## Verify Deployment

```bash
# Check status
kubectl get all -l app=alcf-tool-server

# View logs
kubectl logs -l app=alcf-tool-server -f

# Test service
kubectl port-forward service/alcf-tool-server 8000:80
curl http://localhost:8000/
```

## Troubleshooting

### Pods not starting?
```bash
kubectl describe pod -l app=alcf-tool-server
kubectl logs -l app=alcf-tool-server
```

### Image pull errors?
```bash
# Check secret exists
kubectl get secret goharborcred

# Create if missing
kubectl create secret docker-registry goharborcred \
  --docker-server=goharbor.alcf.anl.gov \
  --docker-username=<your-username> \
  --docker-password=<your-password> \
  --docker-email=<your-email> \
  --namespace=alcf-cloud-testbed-dataserviceprototype
```

### Service not responding?
```bash
# Check endpoints
kubectl get endpoints alcf-tool-server

# Test from pod
kubectl exec -it <pod-name> -- curl localhost:8000
```

## Update Deployment

```bash
# Rebuild with new version
./deploy.sh v1.1.0

# Or just update image
kubectl set image deployment/alcf-tool-server \
  alcf-tool-server=goharbor.alcf.anl.gov/alcf-dataserviceprototype/alcf-tool-server:v1.1.0

# Watch rollout
kubectl rollout status deployment/alcf-tool-server
```

## Common Commands

```bash
# Scale
kubectl scale deployment alcf-tool-server --replicas=3

# Restart
kubectl rollout restart deployment/alcf-tool-server

# Delete
kubectl delete -f deployment.yaml

# View events
kubectl get events --sort-by='.lastTimestamp' | head -20
```

## File Structure

```
helm-chart/
├── Chart.yaml              # Helm metadata
├── values.yaml             # Configuration
├── deploy.sh               # Automated deployment script
└── templates/
    └── alcf-tool-server.yaml  # All K8s resources in one file
```

## Support

Check logs first:
```bash
kubectl logs -l app=alcf-tool-server --tail=100
```

Check pod details:
```bash
kubectl describe pod -l app=alcf-tool-server
```

Check recent events:
```bash
kubectl get events --sort-by='.lastTimestamp'
```
