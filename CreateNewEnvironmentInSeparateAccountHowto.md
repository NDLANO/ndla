# Create new environment in separate account
This guide is for creating a new environment in a separate account. Typically used for long-lived environments like production and staging. For more short-lived environments just run the NDLA-scripts in the existing test environment.
### Details
Create an environment using the management console of AWS. Use a an @ndla.no email address as the account id and make sure you can read the mailbox. (Forwarding the mail to ndla@knowit.no might be a good idea).

### Billing
The production environment (***REMOVED***) should send an invitation to get the new environment into consolidated billing. This is done from this page in the `amazonprod` account: https://console.aws.amazon.com/billing/home?region=eu-central-1#/consolidatedbilling

The invitation has to be accepted typically using the link in the mail received, making sure that you are logged into the newly created environment. 

## Creating a role to let existing users access the new environment

This has to be done manually because... just because! Catch22 and stuff. 

Use the description in http://docs.aws.amazon.com/IAM/latest/UserGuide/tutorial_cross-account-with-roles.html with the following modifications:

* The account ID referred to as the `Development account` is the accountID for the existing account where the users are already defined.
* The account ID referred to as the `Production account` is the accountID for the newly created account.
* **Don't** create a special policy. We're using the existing `AdministratorAccess`.
* Call the role `adminAccess` instead of for the role name.
* Note the field `Display Name` when switching roles in the GUI for the first time. You do want to set something more friendly than the default here.

## Enable access to shared resources from the new environment
### Insert accountId in settings for python scripts
Locate the variable called `aws_accounts` in `ndla_settings.py`. Add the environment to the dict.

### Insert accountId in Packer-script for generating AMI's
Locate the json-templates for packer. (At the time of writing is this `environments/packer/packer_instance-ami.json` and `environments/packer/packer_jumpserver-ami.json`)._ In the `builders` section locate the key `ami_users` and add the accountId for the created account to this list.

### Insert accountId in bucket policy for releases bucket
Locate the terraform config for the bucket containing releases. _(At the time of writing is this `terraform/releases/releases_s3.tf`)._ In in the file . _(At the time of writing is this `environments/packer/packer_instance-ami.json` and `environments/packer/packer_jumpserver-ami.json`)._ In the `policy` section locate the key `Principal` and add the accountId for the created account to the list using the same format as for the rest of the accounts.

# Using an environment someone else has created

Use the same description as you do when creating a role above, but skip down to the section called `Switch Roles Using th AWS Management Console`. You need the accountID of the newly created environment.

_Note: Switching roles using the CLI should already be taken care of using the scripts, as long as you know the name of the new environment_

## Enable monitoring component to access Cloudwatch in other accounts
The monitoring component is deployed in the test account and monitors all environments, including test, staging, and prod.
In order for the monitoring component to monitor services in another account, read-access needs to be enabled for the test account to the new account.
This is done by creating an IAM policy and attaching it to the grafana user; see how this is done for staging and prod in `grafana.tf`.
