# Local k3d Terraform Environment

This directory contains the Terraform configuration used to recreate a production-like NDLA Kubernetes environment on top of a local [k3d](https://k3d.io) cluster. Running it gives you the same Kubernetes resources that are deployed in production, but backed by local PostgreSQL, Redis, and Elasticsearch instances and container images that you control.

## Prerequisites

- [`k3d`](https://k3d.io/#installation) available on your `PATH`
- [`jq`](https://jqlang.github.io/jq/) available on your `PATH` (used when resolving multi-arch image manifests)

## Bootstrapping the k3d cluster

The helper commands live in `scripts/pyshare/k3d/k3d.py` and are exposed through the `ndla` CLI. If you have registered the CLI (`eval "$($NDLA_DEPLOY/scripts/bin/ndla init -)"`) you can run:

```sh
uv run ndla k3d bootstrap
```

This creates (or restarts) a cluster named `ndlalocal` with:

- Traefik disabled (Kong ingress controller from Terraform takes over ingress)
- Host ports `80` and `443` forwarded from the k3d load balancer
- Node ports `31000-31040` exposed for internal services (PostgreSQL, Redis, etc.)
- A custom resolver (`scripts/pyshare/k3d/k3d-resolv.conf`) that keeps pod DNS resolution working when CoreDNS rewrites `local.ndla.no`

Flags from `bootstrap.py` can be used to skip exposing the HTTP or HTTPS ports:

```sh
ndla k3d bootstrap --disable-http-port --disable-https-port
```

After bootstrapping, the `k3d-ndlalocal` environment behaves like any other NDLA environment when using the `ndla` CLI. Typical commands include:

```sh
ndla deploy k3d-ndlalocal article-api
ndla migrate db test k3d-ndlalocal -c article-api
```

To tear everything down later, run `k3d cluster delete ndlalocal`.

## Configure `local.ndla.no`

The Terraform module configures CoreDNS to rewrite `local.ndla.no` and `api.local.ndla.no` to the Kong ingress. Add matching host entries so that requests from your machine go to the local load balancer:

```
127.0.0.1 local.ndla.no
127.0.0.1 api.local.ndla.no
```

Save the lines to `/etc/hosts`. After this you can reach the local environment at `https://local.ndla.no`.

## Export and trust certificates

The local cluster issues self-signed TLS certificates. Run the export helper after the cluster is up:

```sh
uv run ndla k3d certificate-export
```

This pulls the `kong/kic-certificate` and `cert-manager/root-ca-secret` secrets, writes them to a temporary directory, and prints the path (for example `/var/folders/.../tmpabcd`). Import the `root-ca-*.crt` file into your operating system or browser trust store:

- **macOS**: open Keychain Access → System → File → Import Items…, then mark the certificate as “Always Trust”.
- **Linux** (with `p11-kit`/`trust`): `sudo trust anchor /path/to/root-ca-tls.crt`.
- **Windows**: run `certmgr.msc`, import into “Trusted Root Certification Authorities”.
- **Firefox**: Preferences → Privacy & Security → Certificates → View Certificates → Authorities → Import.

Trusting the root CA removes HTTPS warnings for `local.ndla.no` in Chrome, Firefox, and other browsers.

## Optional: load extra container images

Use the `load-image` helper when you want to import locally built images into k3d without relying on Terraform’s ECR automation:

```sh
uv run ndla k3d load-image ndla/some-component:tag another/image:latest
```

Behind the scenes this runs `k3d image import --mode direct ... -c k3d-ndlalocal` for each image.

## Apply the Terraform state

1. Make sure `kubectl config get-contexts` shows `k3d-ndlalocal`. Terraform providers in `provider.tf` expect that context.
2. Change to the configuration directory:
   ```sh
   cd $NDLA_DEPLOY/config/terraform/kubernetes/local/kubernetes
   ```
3. Initialise Terraform and apply the state:
   ```sh
   terraform init
   terraform apply
   ```

Terraform provisions:

- Kong ingress, frontend, API backends, and supporting config identical to production modules
- Local PostgreSQL (`local_postgres.tf`) and Redis (`local_redis.tf`) services exposed on node ports (`31020`, `31021`, …)
- A single-node Elasticsearch cluster (`local_elasticsearch.tf`) plus search configuration
- Image preloading logic (`k3d_preload.tf`) that builds `ndla/search-engine:SNAPSHOT` under `$NDLA_HOME` and imports it into k3d

When `terraform apply` completes, verify the deployment with:

```sh
kubectl --context k3d-ndlalocal get pods
open https://local.ndla.no
```

If `terraform apply` fails while building or importing images, confirm that `$NDLA_HOME` points to the folder that contains the component repositories and that your AWS credentials can pull from `950645517739.dkr.ecr.eu-central-1.amazonaws.com`.

## Helper command summary

| Command                          | Location                                                 | Purpose                                                                                                                    |
| -------------------------------- | -------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| `ndla k3d bootstrap`             | `scripts/pyshare/k3d/subcommands/bootstrap.py`           | Creates or restarts the `ndlalocal` k3d cluster with required port mappings and resolver configuration.                    |
| `ndla k3d certificate-export`    | `scripts/pyshare/k3d/subcommands/export_certificates.py` | Fetches Kong and root CA certificates from the cluster and writes them to disk so they can be trusted by your browsers/OS. |
| `ndla k3d load-image <image...>` | `scripts/pyshare/k3d/subcommands/load_image.py`          | Imports one or more Docker images into the cluster (`k3d image import`) for rapid iteration.                               |

All helpers assume the cluster is called `ndlalocal` and therefore use the Kubernetes context `k3d-ndlalocal`.
