# Deploy
Scripts and environment setup for NDLA-components

## Scripts
Contains scripts used for administrative tasks for the ndla components.
The scripts follows the [sub pattern from 37 signals](https://github.com/basecamp/sub)

### Setup environment

For sbt to work as expected with nexus etc. use Java 8.

The following needs to be added to your `~/.bash_profile`.  
IDs and keys must be generated / obtained by someone with access.  
(*Note: For some set-ups (e.g. `bash` in `gnome-terminal`), `.bash_profile` isn't automatically read. For cases like this, add `. ~/.bash_profile` at the bottom of your `~/.bashrc`*)

    # Path to where NDLA-repos are located. E.g:
    export NDLA_HOME=/home/user/sandboxes/ndla

    # Path to the deploy repo. E.g:
    export NDLA_DEPLOY=$NDLA_HOME/deploy

    # Your AWS_ACCESS_KEY_ID
    export AWS_ACCESS_KEY_ID=<your aws key here>

    # Your AWS_SECRET_ACCESS_KEY
    export AWS_SECRET_ACCESS_KEY=<your secret aws key here>

    # The default region for amazone
    export AWS_DEFAULT_REGION=eu-central-1

    # Setup script tab-completion for ndla-scripts
    eval "$($NDLA_DEPLOY/scripts/bin/ndla init -)"

    # Set the url to artifact manager
    export NEXUS_HOST=https://nexus.knowit.no/nexus/

    export NDLA_LISTING_CLIENT_ID=<your id here>
    export NDLA_LISTING_CLIENT_SECRET=<your secret here>

    export AUTH0_DOMAIN=ndla.eu.auth0.com
    export AUTH0_CLIENT_ID=<your id here>

    export NDLA_ENVIRONMENT=test

Some functionality depends on a Personal Access Token from GitHub. You can create one [here](https://github.com/settings/tokens).  
Copy the new token, and add it to your `~./bash_profile`

    export GITHUB_NDLANO_TOKEN=<your token here>

Download and install sbt

    # http://www.scala-sbt.org/download.html


Create the sbt-repositories file: ~/.sbt/repositories

    [repositories]
      local
      ndla-snapshots: https://nexus.knowit.no/nexus/content/repositories/ndla-snapshots/
      ndla-releases: https://nexus.knowit.no/nexus/content/repositories/ndla-releases/
      other: https://nexus.knowit.no/nexus/content/groups/public/
      sbt: https://repo.typesafe.com/typesafe/ivy-releases/, [organization]/[module]/(scala_[scalaVersion]/)(sbt_[sbtVersion]/)[revision]/[type]s/[artifact](-[classifier]).[ext]
      maven-central: http://repo1.maven.org/maven2/

Create the credentials file for sbt: ~/.sbt/.credentials

    realm=Sonatype Nexus Repository Manager
    host=nexus.knowit.no
    user=ndla
    password=***REMOVED***

Tell sbt to use the credentials file: ~/.sbt/0.13/plugins/credentials.sbt

    credentials += Credentials(Path.userHome / ".sbt" / ".credentials")

Remember to use correct License-header for every source file
The following header should be present in the top of all source-code files:
(The snippet is a Copyright-profile for IntelliJ)

    Part of NDLA $module.name.
    Copyright (C) $today.year NDLA

    See LICENSE

Install terraform

    # OSX
    brew install terraform

    # Linux
    # Download .zip file from https://www.terraform.io/downloads.html
    # Unpack and install (/usr/local/, maybe?)
    # Update PATH    

Install packer

    # OSX
    brew install packer

    # Linux
    # Download .zip file from https://www.packer.io/downloads.html
    # Unpack and install (/usr/local/, maybe?)
    # Update PATH

### Run a ndla-script

    # Deploy image-api to the test environment
    ndla deploy test image-api

### Release a component

    # Release image api
    ndla release ndla/image-api

### Set up local database
    ndla deploy local postgres
    psql --host localhost --port 5432 --username "postgres" --password -d postgres -f <directory-for-component>/src/test/db/local_testdata.sql

### Deploy a component

    # Deploy to local
    ndla deploy local postgres
    ndla deploy local mashape/kong
    ndla deploy local ndla/search-engine
    ndla deploy local ndla/image-api

    # Deploy to test
    ndla deploy test ndla/image-api
    ndla deploy test ndla/image-api <version>

    # Deploy to production
    ndla deploy prod ndla/image-api <version>

### Index the search-engine for a component

    ndla index <environment> ndla/<component>

### Folder structure
**bin/**
Contains the ndla executable. Is part of the sub-pattern.

**completions/**
Contains logic related to autocompleting and finding scripts. Is part of the sub-pattern.

**libexec/**
The actual scripts. These scripts are maintained by the ndla-developers.
New scripts should be put here and should be name `ndla-<name-of-script>`
For python scripts, only a wrapper is placed here, and the actual contents are placed in pyshare/ to have testability

**pyshare/**
The actual python scripts, as well as shared data or script fragments.

**pyshare/test**
Tests for the python scripts in pyshare. Using the pytest framework (http://docs.pytest.org/en/latest/) and run by typing `py.test` in the terminal.  
_Note: It may be run from any folder as it will search for tests recursively in all subfolders and run the ones found)._

### How to tab-complete
In order to get tab-completion for arguments in your script, handling of the parameter `--complete` is necessary.
The following is an example for how this is done in the `ndla-deploy` script:

    if [ "$1" = "--complete" ]; then                                                    # Check if --complete is given to script
      if [ "$#" = "1" ]; then                                                           # If only 1 argument is given, we should ..
        echo `ls -d $NDLA_DEPLOY/environments/*/ | rev | cut -d'/' -f2 | rev`           # .. list the available environments
      elif [ "$#" = "2" ]; then                                                         # If two arguments is given, the environment is complete, and we should..
        echo "$components"                                                              # .. list the available components
      fi
      exit 0                                                                            # Exit the script (do not run actual script until all arguments are completed)
    fi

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
1. If the environment is supposed to run in a separate account follow the steps specified in `CreateNewEnvironmentInSeparateAccoutnHowto.md`


### How to set up a new Amazon environment (old version - keeping it until new version is up and running)

1. Make sure you have configured these environment variables `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` og `AWS_DEFAULT_REGION`
2. Create a new directory in `deploy/environments` with the name of the new environment: `$ mkdir new_env`
3. Set up the configuration files for the new environment. f.ex: `$ cp -r test/ndla new_env/`
4. Create an entry for the new environment in `deploy/environments/komponenter.yml`
5. `$ ndla aws plan new_env`
6. `$ ndla aws apply new_env`
7. Append output from `$ ndla sshconfig new_env` to `~/.ssh/config`
8. Add the NDLA key if not already added: `$ ssh-add deploy/general_environment/NDLA.pem`. To add this permanently (in Linux)  `IdentityFile  ~/path/to/deploy/general_environment/NDLA.pem` can be added to `~/.ssh/config`
9. Deploy something to the new Amazon environment: `$ ndla deploy new_env ndla/search-engine`

To terminate the environment: `$ ndla aws destroy new_env`

### Things to rememeber when re-establishing a new environment

1. Make sure the correct IP-address to the API-server is set in `environments/{environment}/proxy.yml`
2. A proposed order of components to deploy are logged in `component_order_proposal.txt`
3. Make sure the curl-commands in `kong.txt` are run
4. Make sure the frontend projects have a setup for the project. (In particular `learningpath-frontend/htdocs/index.XXX.html`, `learningpath-frontend/nginx-default.conf`)


### Secrets
Some secrets like global access keys are encrypted in this repo using blackbox (https://github.com/StackExchange/blackbox). These files normally ends in .gpg.

In order to decrypt these you need to run `blackbox_edit FILENAME`. If you make any changes, you need to commit the reencrypted file. (See https://github.com/StackExchange/blackbox#what-does-this-look-like-to-the-typical-user for more details).

The first time you use blackbox, you need to be enrolled as a user:

1. Install blackbox (https://github.com/StackExchange/blackbox#installation-instructions)
2. Generate a gpg-key if you don't have any.
    * On mac install gpg (`brew cask install gpgtools`, `brew install gpg`), run `gpg --gen-key`
3. Follow the rest of the steps in the documentation: (https://github.com/StackExchange/blackbox#how-to-indoctrinate-a-new-user-into-the-system)
4. To test the installation you can decrypt the file `general_environment\blackbox-test.txt.gpg`

### API Gateway
The system uses Kong as an API Gateway.
The file routing.yml defines which APIs that are accessible through the gateway.
An example configuration is the following:

    taksonomi:
      name: taksonomi-nodoc
      request-path: /taksonomi
      strip-request-path: true
      upstream-url: http://ndla-taxonomy-dev.eu-central-1.elasticbeanstalk.com/
      prod-enabled: false

    article-api:
      request-path: /article-api
      prod-enabled: false

The outer level names the component. This name must match the component name in terraform.
* name (optional): This can be used to override the component name. If this ends with -nodoc, the component will not be listed at the documentation page.
* request-path (required): The path that is used to identify which component the request should be routed to
* strip-request-path (optional): If the request-path should be removed from the url before proxying the request to the upstream. Default = false
* upstream-url (optional): The upstream to proxy to. If not set, it is assumed that the upstream can be found in the terraform output (e.g: article-api.endpoint)
* prod-enabled (optional): Indicates if the component is enabled in the production environment. Default = true

To set up the API Gateway locally run the following command `ndla gateway routing local`
