# Create new environment in separate account
This guide is for creating a new environment in a separate account. Typically used for long-lived environments like production and staging. For more short-lived environments just run the NDLA-scripts in the existing test environment.
### Details
...
### Billing
The production environment (***REMOVED***) should send an invitation to get the new environment into consolidated billing. This is done from this page in the `amazonprod` account: https://console.aws.amazon.com/billing/home?region=eu-central-1#/consolidatedbilling

The invitation has to be accepted typically using the link in the mail received, making sure that you are logged into the newly created environment. 

## Creating a role to let existing users access the new environment

This has to be done manually because... just because! Catch22 and stuff. 

Use the description in http://docs.aws.amazon.com/IAM/latest/UserGuide/tutorial_cross-account-with-roles.html with the following modifications:

* The account ID referred to as the `Development account` is the accountID for the existing account where the users are already defined.
* The account ID referred to as the `Production account` is the accountID for the newly created account.
* **Don't** create a special policy. We're using the existing `AdministratorAccess`.
* Call the role `adminAccess` instead of for the role name, and then choose `Next Step`.
* Note the field `Display Name` when switching roles in the GUI for the first time. You do want to set something more friendly than the default here.

# Using an environment someone else has created

Use the same description as you do when creating a role above, but skip down to the section called `Switch Roles Using th AWS Management Console`. You need the accountID of the newly created environment.

_Note: Switching roles using the CLI should already be taken care of using the scripts, as long as you know the name of the new environment_

# Enable access to shared resources from the new environment
## Insert accountId in settings for python scripts
...
## Insert accountId in Packer-script for generating AMI's
...