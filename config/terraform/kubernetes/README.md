# Terraform layout

This directory contains the terraform setup for configuration of our infrastructure in AWS.
Each environment has its own separate directory (f.eks [test/](./test) for the test environment). These directories contains
environment *specific configuration* only. Each environment uses a shared terraform module located in [environment/](./environment).
This module contains configuration which is shared by all environments. Some examples are the kubernetes cluster, VPC, subnets, databases etc.

All environments uses Kubernetes. The kubernetes cluster itself is created in [environment/main.tf](./environment/main.tf).

## Notes about DNS

The Kubernetes cluster exposes only one public internet facing [ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/).
This ingress is given a public domain name only after is has been created. This domain name is unique for each environment, and must be sent as input to
the [environment module](./environment/variables.tf) with the name `ingress_domain_name`.
DNS records will be created only when this variable is set.

## How to set up a new environment

1. Create a new folder in this directory and name it after the environment.
2. Create a `main.tf` in the directory you created in step 1.
3. Declare a new module using [environment](./environment) as source, with all required inputs.
Since we have not yet deployed the kubernetes ingress, you will not be able to define the `ingress_domain_name` field yet.
Route53 DNS records will be created later.
4. Run `ndla aws apply <name of env>`
5. You will find the kubeconf file in the directory for your new environment. Install this in `~/.kube/config`. Merge it with any pre-existing config file.
6. Deploy the [ndla-cert-manager](../../charts/ndla-cert-manager) helm chart to the new environment
7. Deploy the [ndla-ingress](../../charts/ndla-ingress) helm chart.
8. Execute `kubectl --context <name of env> get services`. You will find a service `<release name>-nginx-ingress-controller`. Copy the host name of this service (the `EXTERNAL-IP` column).
9. Put this hostname in the `ingress_domain_name` field for your environment.
10. Run `ndla aws apply <name of env>` again. This time Route53 DNS records should be created.

