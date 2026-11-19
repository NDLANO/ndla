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

**Change embed tag rules:** `frontend/packages/types-embed/rules/embed-tag-rules.json` is generated. Edit `frontend/packages/types-embed/src/embedTagRules.ts` and run `pnpm --filter @ndla/types-embed generate` (from `frontend/`)

You could run the tasks directly to execute the tasks for _all_ subprojects (IE: `./mill _.test`), this however can take a long time and in some cases even fail because of dependencies or jvm memory problems. We should improve upon this in the future, but for now it imposes no real problems.

### IntelliJ jvm options

When using IntelliJ it is useful to setup required [jvmoptions](.jvmopts) in templates for `scalatest` under
run/debug configurations.
