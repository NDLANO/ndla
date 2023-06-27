exports.onExecutePostLogin = async (event, api) => {
  const ManagementClient = require('auth0').ManagementClient;
  const userEmail = event.user.email.toLowerCase();
  const userId = event.user.user_id;
  const management = new ManagementClient({
    domain: event.secrets.domain,
    clientId: event.secrets.management_client_id,
    clientSecret: event.secrets.management_client_secret,
  });

  const roles = {
    // Inserting generated role-list from role definitions here
  };

  const users = {
    // Inserting generated user-list from role definitions here
  };

  if(!(userEmail in users)) return;

  const userRolesFromAuth0 = await management.getUserRoles({id: userId});
  if(userRolesFromAuth0.length === 0) return;

  const params = {id : userId};
  const data = {"roles" : users[userEmail]};
  const userPermissions = [...new Set(users[userEmail].flatMap(userRole => roles[userRole]))];
  api.user.setAppMetadata("permissions", userPermissions);

  try {
    // https://auth0.github.io/node-auth0/ManagementClient.html#assignRolestoUser
    // `assignRolestoUser` is correct (with the small `to`)
    management.assignRolestoUser(params, data)
  } catch (e) {
    console.log(e)
  }
};
