# Deployment Configuration

The chart deploys the React UI and, when enabled, a raw GPU-backed vLLM `Deployment`. The model pod downloads the merged model into a PVC with an S3-compatible init container before starting vLLM.

## Storage Connection

Use an existing RHOAI project Connection backed by the pipeline server's S3-compatible storage or another external S3-compatible service. The referenced Kubernetes Secret must contain:

- `MODEL_S3_URI`
- `AWS_ENDPOINT_URL`
- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`

Do not commit that Secret or its values. The optional RustFS fallback is documented in `.qs-factory/designs/rustfs-setup.md` and is only for environments without another S3-compatible option.

## GPU Scheduling

The chart requests one NVIDIA GPU but does not assume a node label or taint. Set `model.nodeSelector` and `model.tolerations` only when required by the target cluster. The 0.8B model profile needs approximately 2.5 GB GPU memory; the 4B profile needs at least 10 GB.

## Helm-Only Deployment

Build and publish the UI image, create the project Connection/Secret, set the route hosts in a values file, then run:

```bash
make deploy NAMESPACE=<project> HELM_ARGS="-f examples/deployment-values.yaml"
make verify-deploy NAMESPACE=<project>
```

The model is disabled by default so `helm lint` and UI-only previews do not require credentials. Set `model.enabled=true` and `model.existingSecret` for an OpenShift deployment with a trained model.
