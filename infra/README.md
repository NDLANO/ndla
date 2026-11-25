# OpenTofu + Terragrunt layout

This directory contains the OpenTofu setup for configuration of our infrastructure in AWS, orchestrated with [Terragrunt](https://terragrunt.com).

Each environment (`prod`, `staging`, `test`) is a [Terragrunt stack](https://terragrunt.gruntwork.io/docs/getting-started/terminology/#stack) of three units:

| Unit         | OpenTofu code                                    | State key                                         |
|--------------|--------------------------------------------------|---------------------------------------------------|
| `auth0`      | [roots/auth0](./roots/auth0)                     | `kubernetes/<env>-auth0.tfstate`                  |
| `main`       | [roots/main](./roots/main)                       | `kubernetes/<env>-environment.tfstate`            |
| `kubernetes` | [roots/kubernetes](./roots/kubernetes)           | `kubernetes/<env>-kubernetes-new-terraform.tfstate` |

The units depend on each other in that order: `main` gets the Auth0 login domain from `auth0`, and `kubernetes` gets the outputs of `main` as the `environment` variable.

- [root.hcl](./root.hcl) holds the S3 backend configuration and the inputs shared by every unit.
- [units/](./units) holds one Terragrunt unit template per unit type. Each points at its root in [roots/](./roots) and passes the stack's `values` on as inputs.
- `<env>/env.hcl` holds the environment name, AWS account and region.
- [units.stack.hcl](./units.stack.hcl) defines the units of an environment and the dependencies between them. Every environment includes it.
- `<env>/terragrunt.stack.hcl` holds the `values` for each unit in that environment, as `locals`.
- `terragrunt stack generate` (run automatically by `terragrunt run --all` and the `ndla` CLI) generates the units into `<env>/<unit>/`. The generated files are gitignored.
- `.tf` files in `<env>/<unit>/` are copied in alongside the shared root when Terragrunt runs. This is where resources that only exist in one environment live, like the DNS records in [prod/main](./prod/main) or the GitHub secrets in [test/main](./test/main).

The shared OpenTofu modules live in [environment/](./environment) (VPC, EKS cluster, databases etc.), [kubernetes/](./kubernetes) and [auth0/](./auth0).

[local/kubernetes](./local/kubernetes) is the local k3d environment. It uses local state and is run with plain `tofu` (see [local/README.md](./local/README.md)).

## Running

The `ndla` CLI runs Terragrunt for you (`ndla aws plan <env>`, `ndla aws apply <env>`, `ndla auth config <env>`).
To run it by hand:

```sh
# All units of an environment, in dependency order
cd infra/test
terragrunt run --all plan

# A single unit (generate the stack first if you haven't run anything in this environment yet)
cd infra/test
terragrunt stack generate
cd kubernetes
terragrunt plan
```

Terragrunt copies the code into a `.terragrunt-cache` directory in each unit before running OpenTofu, so code may not reference files outside of `infra/`.

[.terragrunt-filters](./.terragrunt-filters) keeps `terragrunt run --all` and `terragrunt hcl validate` from treating the templates in `units/` as units when run from `infra/`.

## Notes about DNS

The Kubernetes cluster exposes only one public internet facing [ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/).
This ingress is given a public domain name only after it has been created. This domain name is unique for each environment, and must be sent as input to
the [environment module](./environment/variables.tf) with the name `ingress_domain_name`.
DNS records will be created only when this variable is set.

## How to set up a new environment

1. Create a new folder in this directory and name it after the environment, with an `env.hcl` (see [test/env.hcl](./test/env.hcl)).
2. Copy `terragrunt.stack.hcl` from an existing environment. [root.hcl](./root.hcl) derives the state keys from the unit folder names.
3. Adjust the values in its `locals`.
Since we have not yet deployed the kubernetes ingress, you will not be able to set `ingress_domain_name` for the `main` unit yet.
Route53 DNS records will be created later.
4. Run `ndla aws apply <name of env>`
5. You will find the kubeconf file in the directory for your new environment. Install this in `~/.kube/config`.
    - You can use `ndla env kubeconfig` to update your local config
6. Execute `kubectl --context <name of env> get services`. You will find a service `<release name>-nginx-ingress-controller`. Copy the host name of this service (the `EXTERNAL-IP` column).
7. Put this hostname in `ingress_domain_name` under `main` in your environment's `terragrunt.stack.hcl`.
8. Run `ndla aws apply <name of env>` again. This time Route53 DNS records should be created.
9. Deploy rest of components / cronjobs.
