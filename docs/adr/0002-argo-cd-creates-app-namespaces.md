# 2. Argo CD creates the namespaces of the app.* repos

- **Status:** accepted (risk accepted by the owner)
- **Date:** 2026-12-23

## Context

Since the `app.*` migration (2026-11-28) every `app-<product>` AppProject had `clusterResourceWhitelist: []`, so its
Applications could not use `CreateNamespace=true`. The namespaces of the apps migrated that day already existed and
nothing managed them; new apps got theirs from `iac.homelab-live-infra` (`namespaces` in `cluster/argocd`, module
`iac-argocd` up to v0.6.0). That left most app namespaces unowned (a rebuilt cluster would need them created by hand)
and split one app between two pipelines.

## Decision

Argo CD creates each app's namespace:

- Every `app-<product>` AppProject allows exactly one cluster-scoped kind, `Namespace` (`group: ""`). `app-parents`
  still allows none.
- Every Application in `gitops/argocd/` of an `app.*` repo sets `CreateNamespace=true`. The golden path templates
  generate it, and the new-app template no longer adds a namespace to live-infra.
- `iac-argocd` v0.7.0 drops its `namespaces` input; the namespaces it created are removed from the state with
  `destroy = false`, so they stay in the cluster.

## Accepted risk

Argo CD cannot limit a cluster-scoped kind by name: `destinations` only restrict namespaced objects. With `Namespace`
whitelisted, a manifest merged into any `app.*` repo can create, relabel or annotate **any** namespace (for example
remove the Pod Security labels of another app or of `argocd`), and if an Application ever tracked a `Namespace`
object and it is later deleted from git, prune deletes that namespace and everything in it.

Mitigations in place, none of them a hard limit:

- `CreateNamespace=true` creates the namespace without a tracking id, so Argo CD never prunes it.
- `gitops/argocd/` is in `CODEOWNERS` and in `.agents/protected-paths.txt` of every `app.*` repo, and the org ruleset
  `app-repos-main` requires a pull request on `main` (every `app.*` repo except `app.convert-to-3d`). Charts under
  `gitops/helm/` are not protected paths, so a `Namespace` template there gets only the normal review.
- `argocd-project-guard` still ties every Application of `app.<x>` to `app-<x>`.

A stricter fix, if this risk ever needs closing: a ValidatingAdmissionPolicy that refuses `Namespace` writes by the
Argo CD application controller unless the namespace name equals the destination of the Application that owns it.

## Consequences

- An app repo is self-contained: a new app needs no namespace change in live-infra, and a rebuilt cluster gets every
  app namespace from its Applications.
- Namespace labels (Pod Security) are not managed by anyone for now; set them with `managedNamespaceMetadata` in
  the Application when an app needs them.
- A merged `Namespace` manifest in an app repo is a cluster-wide change: reviewers treat it as such.
