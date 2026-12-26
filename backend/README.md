# NDLA backend

This is a [mill multi-file project](https://mill-build.org/mill/large/multi-file-builds.html) repository for NDLA scala backend projects.

This means this contains all scala backend components for the NDLA project.
There will be more detailed README's in the respective subdirectories.

## Developer documentation

Substitute `article-api` below with the subproject you want to work on.

**Compile subproject**: `./mill article-api.compile`

**Run tests:** `./mill article-api.test`

**Create Docker Image:** `MODULE=article-api docker buildx bake backend` (from the repository root)

**Check code formatting:** `./checkfmt.sh`

**Automatically format code files:** `./fmt.sh`

**Generate typescript files:** `mill article-api.generateTypescript`

You could run the tasks directly to execute the tasks for _all_ subprojects (IE: `./mill _.test`), this however can take a long time and in some cases even fail because of dependencies or jvm memory problems. We should improve upon this in the future, but for now it imposes no real problems.

### IntelliJ jvm options

When using IntelliJ it is useful to setup required [jvmoptions](.jvmopts) in templates for `scalatest` under
run/debug configurations.

## Monolith mode

`monolith` runs every Scala service, and taxonomy-api, in one JVM. A local stack then needs a fraction of the memory a
JVM per service takes. The services call each other in-process instead of over HTTP (see
[`monolith/src/main/scala/no/ndla/monolith/adapters`](monolith/src/main/scala/no/ndla/monolith/adapters)).
taxonomy-api runs in a class loader of its own, so Spring Boot's dependency versions never meet the Scala services'
versions, and the services keep calling it over HTTP.

**Run it:** `mise run dev monolith` (or `./mill monolith.run`)

| Service          | Port                   |
| ---------------- | ---------------------- |
| image-api        | 30001                  |
| article-api      | 30002                  |
| learningpath-api | 30008                  |
| oembed-proxy     | 30009                  |
| audio-api        | 30014                  |
| concept-api      | 30018                  |
| search-api       | 30021                  |
| draft-api        | 30022                  |
| frontpage-api    | 30025                  |
| myndla-api       | 30026                  |
| taxonomy-api     | 5000 (management 5001) |
| gateway          | 30080                  |

Every service keeps its own port with all its routes, `/intern` and `/health` included. The gateway serves every
service's public routes and `/taxonomy/*` on one port, like the api-gateway in a cluster, so frontends running on your
machine can point their api host at `localhost:30080`. `/health/readiness` on the gateway covers every service.

**Configuration:** a property scoped to a service, like `ARTICLE_API__META_SCHEMA`, wins over the unscoped
`META_SCHEMA`. That way services that share a JVM can still be configured differently.
- The monolith reads `backend/.env`, `backend/.env.monolith` and `backend/monolith/.env` as they are.
- It also reads each service's own `backend/.env.<service>` and `backend/<service>/.env`, with every key scoped to that
  service, so the env files you use for running one service work unchanged.
- taxonomy-api's env files stay unscoped, since Spring reads them from the environment.
- Unless set, each service gets its port from the table above and the schema `<service>` with `_` for `-`
  (`article_api`). Set `<SERVICE>__APPLICATION_PORT` or `<SERVICE>__META_SCHEMA` to change them.

To run against the k3d cluster's databases, put its node ports in `backend/.env.monolith`:

```sh
META_SERVER=localhost
META_PORT=31020
META_RESOURCE=postgres
META_USER_NAME=postgres
META_PASSWORD=hemmelig
SEARCH_SERVER=http://localhost:31022
REDIS_HOST=localhost
REDIS_PORT=31021
SPRING_DATASOURCE_URL=jdbc:postgresql://localhost:31020/postgres
SPRING_DATASOURCE_USERNAME=postgres
SPRING_DATASOURCE_PASSWORD=hemmelig
SPRING_DATASOURCE_HIKARI_SCHEMA=taxonomy_api
```

**Run some of the services:** `MONOLITH_APPS=article-api,draft-api,taxonomy-api mise run dev monolith`. A service left
out is called over HTTP at its `*_API_HOST`, as usual.

**In k3d:** see [`infra/live/local/README.md`](../infra/live/local/README.md#run-the-apis-as-one-monolith).

