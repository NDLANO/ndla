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
    - You can use `KUBECONFIG=/path/to/old/config:/path/to/new/config kubectl config view --raw` to print a merged version.
6. Initialize tiller (helm backend):
  - `kubectl --context <env> create serviceaccount --namespace kube-system tiller`
  - `kubectl --context <env> create clusterrolebinding tiller-cluster-rule --clusterrole=cluster-admin --serviceaccount=kube-system:tiller`
  - `kubectl --context <env> patch deploy --namespace kube-system tiller-deploy -p '{"spec":{"template":{"spec":{"serviceAccount":"tiller"}}}}'`
  - `helm --kube-context <env> init --service-account tiller`
7. Deploy the [ndla-cert-manager](../../charts/ndla-cert-manager) helm chart to the new environment
8. Deploy the [ndla-ingress](../../charts/ndla-ingress) helm chart.
  - Might need to label the namespace to disable validation. (`kubectl --context <env> label namespace default certmanager.k8s.io/disable-validation="true"`)
9. Execute `kubectl --context <name of env> get services`. You will find a service `<release name>-nginx-ingress-controller`. Copy the host name of this service (the `EXTERNAL-IP` column).
10. Put this hostname in the `ingress_domain_name` field for your environment.
11. Run `ndla aws apply <name of env>` again. This time Route53 DNS records should be created.
12. Deploy "internal" components:
  - cluster-autoscaler
  - ndla-metrics-server
  - prometheus-adapter
  - ndla-fluentd-cloudwatch
  - ndla-chartmuseum (This should probably only be deployed in one environment).
13. Deploy rest of components / cronjobs.
