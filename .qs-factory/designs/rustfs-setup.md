# Optional RustFS Storage Setup

RustFS is an optional fallback only. Use it when the RHOAI pipeline server is not configured with an S3-compatible storage service and the team has no external S3-compatible storage option.

Do not deploy RustFS when the pipeline server already provides usable S3-compatible storage or when an external object-storage service is available. The quickstart uses exactly one artifact-storage backend at a time.

## Setup Flow

1. Deploy RustFS in the project namespace using the approved RustFS deployment method for the target OpenShift environment.
2. Allocate persistent storage for the RustFS data and configure the service endpoint for in-cluster S3 API access.
3. Create a dedicated bucket or prefixes for the pinned Defect Spectrum dataset, KFP pipeline artifacts, trained model artifacts, and evaluation results.
4. Create least-privilege access credentials scoped to those buckets or prefixes.
5. Create an OpenShift AI project Connection containing the RustFS S3 endpoint, bucket information, access key, secret key, and region where required.
6. Configure the Kubeflow training pipeline to use that Connection for dataset access and artifact output.
7. Configure the vLLM model-staging init container to use the same Connection and the merged-model S3 URI produced by the training run.
8. Verify that the training component can write artifacts and that the serving init container can read the selected model before starting vLLM.

## Operational Boundaries

- RustFS is a development and quickstart fallback, not a requirement for production deployments.
- Keep credentials in OpenShift Secrets or project Connections; never commit them to values files or model artifacts.
- Restrict access to the required bucket or prefixes and use TLS for the S3 API when available.
- If the pipeline server or an external S3-compatible service becomes available, disable RustFS and migrate the artifact URI and Connection configuration rather than running both stores.
