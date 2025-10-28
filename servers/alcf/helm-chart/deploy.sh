#!/bin/bash
# Simple deployment script for ALCF Tool Server

set -e

# Configuration
CONTEXT="alcf-cloud-testbed-mdclimsim"
NAMESPACE="alcf-cloud-testbed-dataserviceprototype"
IMAGE="goharbor.alcf.anl.gov/inference-service/alcf-tool-server"
VERSION="${1:-v1.0.0}"

echo "=================================="
echo "ALCF Tool Server Deployment"
echo "=================================="
echo "Version: $VERSION"
echo "Namespace: $NAMESPACE"
echo ""

# Step 1: Verify context
echo "[1/6] Verifying Kubernetes context..."
CURRENT_CONTEXT=$(kubectl config current-context)
if [ "$CURRENT_CONTEXT" != "$CONTEXT" ]; then
    echo "ERROR: Current context is '$CURRENT_CONTEXT'"
    echo "Expected: '$CONTEXT'"
    echo "Run: kubectl config use-context $CONTEXT"
    exit 1
fi
kubectl config set-context --current --namespace="$NAMESPACE"
echo "✓ Context verified"
echo ""

# Step 2: Build image
echo "[2/6] Building Docker image..."
cd "$(dirname "$0")/.."
docker build -t "${IMAGE}:${VERSION}" .
docker tag "${IMAGE}:${VERSION}" "${IMAGE}:latest"
echo "✓ Image built"
echo ""

# Step 3: Push image
echo "[3/6] Pushing image to registry..."
if ! docker push "${IMAGE}:${VERSION}"; then
    echo "ERROR: Failed to push image"
    echo "Login with: docker login goharbor.alcf.anl.gov"
    exit 1
fi
docker push "${IMAGE}:latest"
echo "✓ Image pushed"
echo ""

# Step 4: Check secret
echo "[4/6] Checking image pull secret..."
if ! kubectl get secret goharborcred -n "$NAMESPACE" &>/dev/null; then
    echo "WARNING: Image pull secret 'goharborcred' not found"
    echo "Create it with:"
    echo "kubectl create secret docker-registry goharborcred \\"
    echo "  --docker-server=goharbor.alcf.anl.gov \\"
    echo "  --docker-username=<username> \\"
    echo "  --docker-password=<password> \\"
    echo "  --docker-email=<email> \\"
    echo "  --namespace=$NAMESPACE"
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo "✓ Secret exists"
fi
echo ""

# Step 5: Deploy
echo "[5/6] Deploying to Kubernetes..."
cd "$(dirname "$0")"
helm template alcf-tool-server . \
    --namespace "$NAMESPACE" \
    --set alcf_tool_server.image="${IMAGE}:${VERSION}" \
    > deployment.yaml

echo "Applying deployment..."
kubectl apply -f deployment.yaml
echo "✓ Deployment applied"
echo ""

# Step 6: Wait and verify
echo "[6/6] Waiting for rollout..."
if kubectl rollout status deployment/alcf-tool-server --timeout=180s; then
    echo "✓ Deployment successful!"
else
    echo "ERROR: Deployment failed"
    echo "Check with: kubectl get pods -l app=alcf-tool-server"
    echo "View logs: kubectl logs -l app=alcf-tool-server"
    exit 1
fi
echo ""

# Show status
echo "=================================="
echo "Deployment Complete!"
echo "=================================="
kubectl get deployment alcf-tool-server
kubectl get pods -l app=alcf-tool-server
kubectl get svc alcf-tool-server
echo ""
echo "Test with:"
echo "  kubectl port-forward service/alcf-tool-server 8000:80"
echo "  curl http://localhost:8000/"
echo ""
echo "View logs:"
echo "  kubectl logs -l app=alcf-tool-server -f"
echo ""
