# NDLA

Monorepo for [NDLA](https://ndla.no) — the Norwegian Digital Learning Arena
(_Nasjonal digital læringsarena_), a platform for open educational resources.

## Backend (`backend/`)

JVM services built with [Mill](https://mill-build.org).

See [`backend/README.md`](backend/README.md)

## Frontend (`frontend/`)

Typescript / React applications in a workspace.

See [`frontend/README.md`](frontend/README.md)

## Deploy (`deploy/`)

The `ndla` CLI that releases and deploys the components.

See [`deploy/README.md`](deploy/README.md)

## Infrastructure (`infra/`)

The infrastructure, defined with OpenTofu and Terragrunt.

See [`infra/README.md`](infra/README.md)

## Toolchain

Language, runtime and tool versions are pinned in one file for each part of the repository, so you don't have to guess:
[`mise/config.backend.toml`](mise/config.backend.toml), [`mise/config.deploy.toml`](mise/config.deploy.toml) and
[`mise/config.frontend.toml`](mise/config.frontend.toml).

Using [mise](https://mise.jdx.dev) is the easiest way to get the right versions;
`mise install` anywhere in the repository sets them up. [`.miserc.toml`](.miserc.toml) selects all of them by default.
To only get some of them, list those in `.miserc.local.toml` in the repository root. The tasks in
[`mise/config.toml`](mise/config.toml) need `frontend`:

```toml
env = ["backend", "frontend"]
```

## License

[GPL-3.0](LICENSE)
