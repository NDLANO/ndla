# OpenTofu + Terragrunt layout

This directory contains the OpenTofu setup for configuration of our infrastructure in AWS, orchestrated with [Terragrunt](https://terragrunt.com).
It follows the layout Terragrunt recommends:

- [catalog/modules/](./catalog/modules) holds the OpenTofu modules.
- [catalog/units/](./catalog/units) holds one Terragrunt unit template per unit type. Each points at its module and passes the stack's `values` on as inputs.
- [live/](./live) holds the environments (`prod`, `staging`, `test`) and the configuration they share, as well as the local k3d environment in [live/local](./live/local).

Each environment is a [Terragrunt stack](https://terragrunt.gruntwork.io/docs/getting-started/terminology/#stack) of three units:

| Unit         | OpenTofu code                                              | State key                                           |
|--------------|------------------------------------------------------------|-----------------------------------------------------|
| `auth0`      | [catalog/modules/auth0](./catalog/modules/auth0)           | `kubernetes/<env>-auth0.tfstate`                    |
| `aws`        | [catalog/modules/aws](./catalog/modules/aws)               | `kubernetes/<env>-environment.tfstate`              |
| `kubernetes` | [catalog/modules/kubernetes](./catalog/modules/kubernetes) | `kubernetes/<env>-kubernetes-new-terraform.tfstate` |

`kubernetes` depends on `aws`, and gets its outputs as the `environment` variable.
It also depends on the [`platform` unit](#smaller-units), and gets the Gateways its HTTPRoutes attach to as the `kgateway` variable.
`auth0` and `aws` look up the Route53 zone of the [`dns` unit](#smaller-units) by name, so they don't depend on it, but it has to exist before they are applied.
The `aws` unit keeps the `environment` state key it had before it was renamed.

- [live/root.hcl](./live/root.hcl) holds the S3 backend configuration (generated into each unit as `backend.tf`) and the inputs shared by every unit.
- The [kubernetes](./catalog/units/kubernetes/terragrunt.hcl) and [platform](./catalog/units/platform/terragrunt.hcl) unit templates also generate the provider configuration, since [live/local/kubernetes](./live/local/kubernetes) uses the `kubernetes` and `platform` modules as child modules.
- `live/<env>/env.hcl` holds the environment name, AWS account and region, and the domain of its Route53 zone.
- [live/common.stack.hcl](./live/common.stack.hcl) defines the units of an environment and the dependencies between them. Every environment includes it.
- `live/<env>/terragrunt.stack.hcl` holds the `values` for each unit in that environment, as `locals`.
- `terragrunt stack generate` (run automatically by `terragrunt run --all` and the `ndla` CLI) generates the units into `live/<env>/.terragrunt-stack/<unit>/`, which is gitignored.
- Resources that only exist in some environments go in a unit of their own (see [Smaller units](#smaller-units)), or in a submodule enabled by `env_name`, like [catalog/modules/dns/prod](./catalog/modules/dns/prod).

The `aws` module holds the VPC, EKS cluster, databases etc.

## Smaller units

The `aws` and `kubernetes` units are large, so we are gradually moving parts of them into smaller units.
New units use this layout:

- The OpenTofu module goes in [catalog/modules/](./catalog/modules), and the unit template pointing at it in [catalog/units/](./catalog/units).
- A unit used by every environment goes in [live/common.stack.hcl](./live/common.stack.hcl). A unit used by only one environment goes in that environment's `terragrunt.stack.hcl`.
- [live/root.hcl](./live/root.hcl) gives each new unit the state key `<env>/<unit>/tofu.tfstate`, from the unit's path relative to `infra/live/`.

| Unit                 | Environments | OpenTofu code                                                              | Contents                                                                   |
|----------------------|--------------|----------------------------------------------------------------------------|----------------------------------------------------------------------------|
| `account`            | All          | [catalog/modules/account](./catalog/modules/account)                       | Account alias, IAM users, groups and roles                                 |
| `dns`                | All          | [catalog/modules/dns](./catalog/modules/dns)                               | Route53 zone and DNSSEC, and the records that don't belong to another unit |
| `platform`           | All          | [catalog/modules/platform](./catalog/modules/platform)                     | The cluster add-ons and operators that `kubernetes` runs on                |
| `github-org-secrets` | `test`       | [catalog/modules/github-org-secrets](./catalog/modules/github-org-secrets) | GitHub Actions secrets for the NDLANO organization                         |
| `local-s3-buckets`   | `test`       | [catalog/modules/local-s3-buckets](./catalog/modules/local-s3-buckets)     | S3 buckets used by [live/local/kubernetes](./live/local/kubernetes)        |
| `vercel`             | `test`       | [catalog/modules/vercel](./catalog/modules/vercel)                         | Vercel team settings, projects, domains and environment variables          |

The IAM resources differ between the accounts, so the `account` module has a submodule per environment, enabled by `env_name`.

`platform` holds Karpenter, the AWS Load Balancer Controller, cert-manager and its issuers, the Gateway API CRDs, kgateway with the `kgateway-edge-v2` and `kgateway-internal` Gateways, the ECK operator, metrics-server and the storage classes.
It depends on `aws`, and [live/local/kubernetes](./live/local/kubernetes) uses it too, with the AWS-only parts disabled.
The HTTPRoutes and the Elasticsearch cluster stay in `kubernetes`.

The `ndla` CLI runs these units along with `aws` and `kubernetes` (see [Running](#running)).

### Moving resources into a new unit

`moved` blocks don't work across states, so let the new unit import the resources and the old unit forget them:

1. In the old unit, replace the resources with `removed` blocks with `lifecycle { destroy = false }`, so that applying the old unit can't destroy them.
2. In the new unit, add an `import` block for each resource. The provider docs give the import ID of each resource type.
   `import` blocks are only allowed in the root module, so if [live/local/kubernetes](./live/local/kubernetes) uses the new module as a child module, put them in the unit template's folder instead, like `catalog/units/platform/imports.tf`. Terragrunt copies the unit's files into the module.
   [live/local/kubernetes](./live/local/kubernetes) keeps its own state, so give it `moved` blocks for the resources that move between modules there.
3. Apply both units, in any order, unless the old unit reads outputs of the new one: then apply the new unit first. Once both have been applied in every environment, the `import`, `removed` and `moved` blocks can be deleted.

Resources that can't be imported can instead be moved between local copies of the two states with `tofu state mv`, in place of step 2 and 3.
The state files contain secrets in plain text, so work in a private temporary directory and delete it afterwards.
Terragrunt runs OpenTofu in `.terragrunt-cache`, so give `state push` absolute paths.

```sh
tmp=$(mktemp -d)
(cd infra/live/<env>/.terragrunt-stack/<old unit> && terragrunt run -- state pull > "$tmp/old.tfstate")
(cd "$tmp" && tofu state mv -state=old.tfstate -state-out=new.tfstate <address> <address>)  # Once per resource
(cd infra/live/<env>/.terragrunt-stack/<new unit> && terragrunt run -- state push "$tmp/new.tfstate")
(cd infra/live/<env>/.terragrunt-stack/<old unit> && terragrunt run -- state push "$tmp/old.tfstate")
rm -rf "$tmp"
```

Both units should then plan without changes, and the `removed` blocks can be deleted.

[live/local/kubernetes](./live/local/kubernetes) is the local k3d environment. It uses local state and is run with plain `tofu` (see [live/local/README.md](./live/local/README.md)).

## Running

The `ndla` CLI runs Terragrunt for you.
`ndla aws plan <env>` and `ndla aws apply <env>` run every unit in the environment with `terragrunt run --all`, in dependency order.
Units that don't depend on each other run in parallel, except when `apply` and `destroy` ask for approval in each unit.
Use `-u <unit>` to run only some of them (passed on as `--filter <unit>`), e.g. `ndla aws plan test -u aws -u github-org-secrets`.

To run Terragrunt by hand:

```sh
# All units of an environment, in dependency order
cd infra/live/test
terragrunt run --all plan

# A single unit (generate the stack first if you haven't run anything in this environment yet)
cd infra/live/test
terragrunt stack generate
cd kubernetes
terragrunt plan

# The units of an environment affected by the commits between main and HEAD
cd infra/live/test
terragrunt run --all --filter '[main...HEAD] | ./infra/live/test/**' -- plan
```

`--filter-affected` is short for `--filter '[main...HEAD]'`, and selects the affected units of every environment, no matter which directory it's run from.
Both compare the whole repository, so the `.terragrunt-filters` files exclude the unit templates in `catalog/units/`.
Terragrunt only reads the file in the current directory, so `live/` and each environment have their own.

Terragrunt copies the code into a `.terragrunt-cache` directory in each unit before running OpenTofu, so module code may not reference files outside of `catalog/modules/`.

Run `terragrunt run --all` and `terragrunt hcl validate` from `live/` or an environment in it, not from `infra/`, since the unit templates in `catalog/units/` aren't units on their own.

## Notes about DNS

The Kubernetes cluster exposes only one public internet facing gateway, `kgateway-edge-v2`, behind an NLB created by the AWS Load Balancer Controller.
The NLB is created by the `platform` unit, so the [aws](./catalog/modules/aws/ingress.tf) and [dns](./catalog/modules/dns/ingress.tf) modules look it up by its tags to get its hostname.
`ingress_domain_name` can be set under `aws` and `dns` to override the looked up hostname.
The `aws` unit creates its DNS records only when a hostname is found or set, and so does the `dns` unit for the records pointing at the NLB.

The zone is in the `dns` unit, along with the records and redirect sites in the `ndla.no` zone that only exist in `prod`, which are in [catalog/modules/dns/prod](./catalog/modules/dns/prod).
The `login` record of the Auth0 custom domain is in the `auth0` unit, so that it exists before Auth0 verifies the domain.

## How to set up a new environment

1. Create a new folder in [live/](./live) and name it after the environment, with an `env.hcl` (see [live/test/env.hcl](./live/test/env.hcl)).
2. Copy `terragrunt.stack.hcl` and `.terragrunt-filters` from an existing environment. [live/root.hcl](./live/root.hcl) derives the state keys from the unit folder names.
3. Adjust the values in its `locals`.
Since the edge NLB doesn't exist yet, set `lookup_ingress_domain_name = false` under `aws` and `dns` for now.
Route53 DNS records will be created later.
4. Run `ndla aws apply <name of env> -u dns` to create the Route53 zone, which `auth0` and `aws` look up.
5. Run `ndla aws apply <name of env>`
6. You will find the kubeconf file in the directory for your new environment. Install this in `~/.kube/config`.
    - You can use `ndla env kubeconfig` to update your local config
7. Check that `kubectl --context <name of env> -n kgateway-system get svc kgateway-edge-v2` shows a hostname in the `EXTERNAL-IP` column.
8. Remove `lookup_ingress_domain_name = false` from your environment's `terragrunt.stack.hcl`.
9. Run `ndla aws apply <name of env>` again. This time Route53 DNS records should be created.
10. Deploy rest of components / cronjobs.
