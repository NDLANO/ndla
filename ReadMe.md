# Deploy
Scripts and environment setup for NDLA-components

## Scripts
Contains scripts used for administrative tasks for the ndla components.  
The scripts follows the [sub pattern from 37 signals](https://github.com/basecamp/sub) 

### Setup environment 
The following needs to be added to your `~/.bash_profile`

    # Path to where NDLA-repos are located. E.g:
    export NDLA_HOME=/home/user/sandboxes/ndla
    
    # Path to the deploy repo. E.g:
    export NDLA_DEPLOY=$NDLA_HOME/deploy
    
    # Your AWS_ACCESS_KEY_ID
    export AWS_ACCESS_KEY_ID=<your aws key here>
    
    # Your AWS_SECRET_ACCESS_KEY
    export AWS_SECRET_ACCESS_KEY=<your secret aws key here>
    
    # Setup script tab-completion for ndla-scripts
    eval "$($NDLA_DEPLOY/scripts/bin/ndla init -)"

### Run a ndla-script

    # Deploy image-api to the test environment 
    ndla deploy test image-api
    
    # Log on to EC2-container where image-api is running
    ndla login test image-api

### Folder structure
**bin/**  
Contains the ndla executable. Is part of the sub-pattern. 

**completions/**  
Contains logic related to autocompleting and finding scripts. Is part of the sub-pattern.

**libexec/**  
The actual scripts. These scripts are maintained by the ndla-developers.  
New scripts should be put here and should be name `ndla-<name-of-script>`

**share/**  
Data or script-fragments that are shared between scripts should be placed here.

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
Contains configuration files for components per environment.  
It is expected that each component has exactly one configuration file.  
E.g for the image-api component there should be the following files:
    
    local/image-api.properties
    test/image-api.properties
    prod/image-api.properties

### Example configuration for image-api.properties

    APPLICATION_PORT=80
    HOST_LOG_VOLUME=$NDLA_HOME/log
    DOCKER_LOG_VOLUME=/log
    HOST_BIND_PORT=5000
