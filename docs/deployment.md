# Deployment Configuration

The chart deploys the React UI and, when enabled, a raw GPU-backed vLLM `Deployment`. The model pod downloads the merged model into a PVC with an S3-compatible init container before starting vLLM.

## Storage Connection

The recommended path is an OpenShift AI project Connection. Users should not need to hand-author a Kubernetes Secret.

1. Open the target OpenShift AI project.
2. Create a Connection for the pipeline server's S3-compatible storage or another external S3-compatible service.
3. Enter the S3 endpoint, bucket, region if required, access key, and secret key.
4. Configure the Connection to create or reference a Secret in the project namespace.
5. Set `model.existingSecret` in the deployment values file to that Secret name.

The referenced Secret must contain:

- `MODEL_S3_URI`
- `AWS_ENDPOINT_URL`
- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`

Do not commit that Secret or its values. The optional RustFS fallback is documented in `.qs-factory/designs/rustfs-setup.md` and is only for environments without another S3-compatible option.

For environments where a project Connection cannot be created, start from `examples/model-storage-secret.example.yaml`, populate it through the team's approved secret-management process, and use its Secret name as `model.existingSecret`. Do not apply the example unchanged.

## GPU Scheduling

The chart requests one NVIDIA GPU but does not assume a node label or taint. Set `model.nodeSelector` and `model.tolerations` only when required by the target cluster. The 0.8B model profile needs approximately 2.5 GB GPU memory; the 4B profile needs at least 10 GB.

## Helm-Only Deployment

Build and publish the UI image, create the project Connection/Secret, and create a local deployment values file:

```bash
cp examples/deployment-values.example.yaml examples/deployment-values.local.yaml
```

Set the UI Route host, model Route host, and `ui.vllmEndpoint` in the local file. The local file is gitignored and must never be committed. Then run:

```bash
make deploy NAMESPACE=<project>
make verify-deploy NAMESPACE=<project>
```

The `publish-ui-image` GitHub Actions workflow publishes `main` and commit-SHA tags to GHCR. The example values file uses the `main` tag. Make the GHCR package public for the simplest deployment, or provide an `imagePullSecrets` entry in the Helm values when the package is private.

The model is disabled by default in the base chart so `helm lint` and UI-only previews do not require credentials. The deployment template enables it and references `decision-model-storage`; change that name if the project Connection creates a different Secret. `make deploy` refuses to run until the gitignored local values file exists.
