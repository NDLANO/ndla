# Linkerd service mesh
To learn about linkerd see: https://linkerd.io/

For NDLA, linkerd is mainly used to gain some observability into our applications health and performance.

## Enabling linkerd
To enable auto-injection of linkerd sidecar proxy the namespace must have the `linkerd.io/inject` annotation set to `enabled`:
```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: default
  annotations:
    linkerd.io/inject: enabled
```

A simple way to restart all applications in a namespace to allow for autoinjection after installation or an upgrade is using the rollout command in kubectl:
`kubectl -n default rollout restart deployment`
Keep in mind that this only restarts deployments and not statefulsets or daemonsets (Ex: fluentd-cloudwatch daemonset).

## Updating linkerd
- https://linkerd.io/2/tasks/upgrade/
- https://linkerd.io/2/tasks/install-helm/#helm-upgrade-procedure
## High availability
The [values-ha.yaml](./values-ha.yaml) file is fetched from the linkerd chart with `helm fetch --untar linkerd/linkerd2`
It probably makes sense to fetch it again when upgrading the chart with the same command.
