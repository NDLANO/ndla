# Deploy

Scripts and environment setup for NDLA-components.
Windows users, see bottom of page.

## Scripts

Contains scripts used for administrative tasks for the ndla components.

## New developer

### Add AWS user

1. Someone with administrative access adds a new username in the file [account/test/main.tf](/infra/catalog/modules/account/test/main.tf) and [auth_config.tf](/infra/catalog/modules/platform/auth_config.tf)
2. Run `ndla aws plan test`
3. Run `ndla aws apply test`
4. Give new user a password in iam-console [IAM Console](https://us-east-1.console.aws.amazon.com/iamv2/home?region=eu-west-1#/users).

   - ![Fill out the form like the following](/img/add_pwd_to_user.png)

5. Tell user to create access-keys in the IAM Console for use as environment variables

### Setup environment

### Install tools

All tools are managed by [mise](https://mise.jdx.dev). Install it by following the [getting started guide](https://mise.jdx.dev/getting-started.html), then run the following in the repository to install the versions from `mise/config.deploy.toml` (OpenTofu, kubectl, helm, uv, argcomplete, the AWS CLI and the 1Password CLI):

```sh
mise trust
mise install
```

Python and the python dependencies are downloaded by `uv` the first time you run `ndla`.
The `ndla` command runs through mise, so it always uses the tools from `mise/config.deploy.toml`, regardless of which directory you run it from.

### Setup docker

Setup docker:

<details>
   <summary>Linux</summary>
   Follow the regular install guide at https://docs.docker.com/install/
</details>

<details>
   <summary>MacOS</summary>
   To avoid paying for docker-desktop licenses we recommend using [rancher](https://rancherdesktop.io/) or [colima](https://github.com/abiosoft/colima) as a virtual machine manager.
   Install rancher and the docker-cli with:

Open the "Rancher Desktop" program and use the `dockerd` runtime (Others may also work, but `dockerd` is tested).

```sh
brew install --cask rancher
brew install docker
```

</details>

<details>
   <summary>Windows</summary>
   For windows we recommend to use WSL2 and follow the regular install guide for linux.
   You can point the windows-cli to the WSL virtual machine with the `DOCKER_HOST` environment variable if you need it to work.
</details>

And docker compose (Only required for deploying natively):
https://docs.docker.com/compose/install/

#### Setup

The following needs to be added to your `~/.bash_profile`.
IDs and keys must be generated / obtained by someone with access.
(_Note: For some set-ups (e.g. `bash` in `gnome-terminal`), `.bash_profile` isn't automatically read. For cases like this, add `. ~/.bash_profile` at the bottom of your `~/.bashrc`_)

    # Path to where NDLA-repos are located, with the monorepo (NDLANO/ndla) checked out as `ndla`. E.g:
    export NDLA_HOME=/home/user/sandboxes/ndla

    # Path to deploy/ in the monorepo. E.g:
    export NDLA_DEPLOY=$NDLA_HOME/ndla/deploy

    # Your AWS_ACCESS_KEY_ID
    export AWS_ACCESS_KEY_ID=<your aws key here>

    # Your AWS_SECRET_ACCESS_KEY
    export AWS_SECRET_ACCESS_KEY=<your secret aws key here>

    # The default region for amazon
    export AWS_DEFAULT_REGION=eu-west-1

    # Setup `ndla` command alias and tab-completion
    # For fish: $NDLA_DEPLOY/scripts/bin/ndla init fish | source
    eval "$($NDLA_DEPLOY/scripts/bin/ndla init -)"

    # Tell OpenTofu which 1password account to use, if you already use the 1password cli for other things
    # you might have to set this differently
    OP_ACCOUNT=knowit.1password.eu

Remember to use correct License-header for every source file
The following header should be present in the top of all source-code files:
(The snippet is a Copyright-profile for IntelliJ)

    Part of NDLA $module.name.
    Copyright (C) $today.year NDLA

    See LICENSE

### Configure kubectl

To be able to release and deploy components to the kubernetes environments you need a [kubectl](https://kubernetes.io/docs/reference/kubectl/kubectl/) configuration. Set it up with:

```sh
ndla env kubeconfig
```

The tools from `mise/config.deploy.toml` are only active inside the repository. To use `kubectl` and `helm` from other directories, install them globally as well: `mise use -g kubectl helm aws-cli`.

### Common commands

<details>
  <summary>Common commands</summary>

### Release a component (This should automatically happen when pushed to main)

    # Release image api
    ndla release image-api

### Set up local database

    ndla deploy local postgres

    # Increase number of connections
    docker exec -it postgres bash
    # edit /var/lib/postgresql/data/postgresql.conf and set max connections to 1000
    docker restart postgres

### Deploy a component

    # Deply all to local
    ndla deploy local all

    # Deploy snapshots to local
    ndla deploy local api-gateway
    ndla deploy local search-engine
    ndla deploy local image-api

    # Deploy to <environment>
    ndla deploy <environment> image-api <version/latest>

    # Deploy to production
    ndla deploy prod image-api <version>

`<version>` is the commit the image was released from. Images are tagged with the full hash, but you can abbreviate it to 7 characters or more.

#### Automatic deploys to test

Every push to `main` releases the affected components and deploys them to `test` with `ndla deploy --fast-forward`. It only replaces the running version if that version is an ancestor of the new one, so what you deploy to `test` yourself is handled like this:

- A build from another branch is kept for 4 days after you deployed it. The job summary in GitHub Actions says when a deploy was skipped.
- A build from `main` is replaced the next time the component is released, even if you deployed an older version on purpose.

To go back to `main` before the 4 days have passed, run `ndla deploy test <component> latest`. A component that was skipped is not deployed when the 4 days are over, but the next time it's released.

Breaking changes and deploy notices are printed in the job log, but don't stop automatic deploys.

#### Breaking changes and deploy notices

`ndla deploy` and `ndla migrate deployments` look up the commits between the running version and the one being deployed in your local checkout of the monorepo (`NDLA_MONOREPO` if it's set, otherwise the checkout `NDLA_DEPLOY` is in), fetching `origin` there if a commit is missing. Commits that touch the component, code shared on its side of the monorepo or files at the repository root are listed before deploying, and you are asked to confirm, if they:

- are marked breaking in a conventional commit header (`feat!:`, `fix(article-api)!:`), or
- have a line starting with `BREAKING CHANGE:`, `BREAKING:` or `DEPLOY NOTICE:` in the commit message.

Pass `--yes`/`-y` to skip the confirmation. Without a checkout the check is skipped with a warning.

### Index the search-engine for a component

    ndla index build <environment> <component>

### Copying remote database to local (requires `pg_dump`, `pg_restore` and a local postgres running)

    ndla migrate db test local -c article-api -c draft-api # Use -c for each component you want to copy database from

</details>

### Test your local API in the test environment

`ndla dev tunnel` sends a component's traffic in test to a server on your laptop, for everyone, until you stop it.
Your server uses test's database, search index and other APIs.

    # From your ndla checkout: build and start article-api and graphql-api with test's configuration, send their
    # traffic in test to them, and start ndla-frontend on localhost:3001 against your graphql-api.
    cd ~/dev/ndla/ndla
    ndla dev tunnel article-api graphql-api --frontend

    # Also start editorial-frontend on localhost:3000 against test, linking to your ndla-frontend.
    ndla dev tunnel draft-api graphql-api --frontend --editorial

    # Start draft-api yourself (e.g. in IntelliJ with a debugger) on localhost:30022.
    ndla dev tunnel draft-api:30022 --attach

    ndla dev list
    ndla dev stop --mine

- Scala APIs are built in one `./mill` call and run from their launchers; graphql-api runs `pnpm dev`. Each server's
  output is shown with a `[component]` prefix and written to `~/.cache/ndla/dev-tunnel/<session>.<component>.log`.
  Ports are free ones unless you give them (`article-api:30002`), except graphql-api, which uses 4000.
- ndla-frontend and editorial-frontend run in one `nx run-many -t dev`, which also builds and watches the packages
  they use, so they start in a fresh checkout. They get the env from `frontend/.mise.toml` (logins and other
  secrets), read with `mise env`. The file is ignored by git, so a jj workspace or git worktree uses the one in its main checkout.
  They run against the tunnel's environment (`NDLA_ENVIRONMENT`), whatever the file says.
- `--attach` starts nothing: it writes the env files and waits for your servers. `--run COMMAND` starts one
  component with your own command.

- The component's Service is pointed at a tunnel pod, which forwards to your laptop over SSH. That covers all
  of its traffic: both gateways (`api.test.ndla.no`, graphql-api) and services calling it directly (`*_API_HOST`).
  The component's own pods are left alone and keep running.
- Test only switches to your server once it answers on the local port, and switches back to the component's own
  pods while it doesn't (after 10 seconds), so restarting your server doesn't break test for everyone else.
- A component can only be tunnelled by one session at a time. `--replace` takes over someone else's session.
- The servers get the component's test configuration, with database, search and API hosts pointing at forwards
  through the tunnel. It's also written to `~/.cache/ndla/dev-tunnel/<session>.<component>.env`.
- It refuses to start if your checkout has database migrations the test database hasn't run, since your server
  would run them against the shared database (`--allow-migrations` to override).
- Cleanup is automatic: Ctrl+C points the Services back at once. If the command dies or your laptop sleeps, the
  tunnel pod notices within about a minute, points them back and ends the session. If the tunnel pod itself is
  lost, a janitor CronJob does it within a minute. Sessions also end after `--max-hours` (default 12).
- Needs `enable_dev_tunnel` in the environment's tofu, which installs the tunnel pods' service account and the
  janitor. A `tofu apply` during a session points the Services back at the components' own pods.

### Folder structure

**bin/**
Contains the ndla executable.

**pyshare/**
The actual python scripts, as well as shared data or script fragments.

**pyshare/test**
Tests for the python scripts in pyshare. Using the pytest framework (http://docs.pytest.org/en/latest/) and run by typing `py.test` in the terminal.
_Note: It may be run from any folder as it will search for tests recursively in all subfolders and run the ones found)._

## Environments

Contains configuration files for each environment. One folder per environment.
Each environment folder is expected to contain a folder called 'amazon/' containing a file called aws-information.yml.
This file is maintained by the 'ndla-aws-verify' script and should normally not be edited manually.
Additionaly each environment folder contains configurationfiles for components.
It is expected that each component has exactly one configuration file.

### Example configuration for image-api.properties

    APPLICATION_PORT=80
    HOST_LOG_VOLUME=$NDLA_HOME/log
    DOCKER_LOG_VOLUME=/log
    HOST_BIND_PORT=5000

### How to set up a new Amazon environment

1. If the environment is supposed to run in a separate account follow the steps specified in `CreateNewEnvironmentInSeparateAccountHowto.md`

### Secrets

Secrets such as shared AWS credentials and API tokens live in the NDLA 1Password vault. Nothing is encrypted directly in git anymore, so you need the 1Password CLI available locally to fetch or update any of these values.

1. Ask the team for access to the relevant vault(s) in 1Password (320-NDLA).
2. Add the knowit account once by running `op signin` inside the repository (the 1Password CLI is installed by `mise install`).
3. Add the `OP_ACCOUNT=knowit.1password.eu` environment variable to your environment variables.
4. It should now magically work since the `ndla` tool uses the 1Password CLI under the hood to fetch secrets as needed.

### Auth0

The system uses Auth0 as an authentication service (online).
The configuration of the authentication service is defined in `infra/catalog/modules/auth0/`.

The configuration is applied with the rest of the environment by `ndla aws apply <env>`. To only apply the Auth0 configuration, run `ndla aws apply <env> -u auth0`.

#### New OpenTofu infrastructure documentation

See [infra/README.md](./infra/README.md)

## Windows setup

All configuration above applies, but here are some tips for windows users.

### Use Bash for Windows, or any linux distro available on the windows store!

The code in this repo will not work on regular windows. You even have to check out this repository using bash to get the
scripts to work, because of a symlink in the scripts/bin directory. It is recommended to use vscode if you are using WSL.

### Symlink your code from windows to linux

If you create a symlink to your code repository in the windows filesystem from the linux filesystem, you can use your favourite
programming tools in windows, but still use the scripts in this repository from bash.

### Install Docker for windows.

The docker daemon does not run inside bash, but have to run as a service in windows. Configure your environment using
[this page](https://blog.jayway.com/2017/04/19/running-docker-on-bash-on-windows/)
