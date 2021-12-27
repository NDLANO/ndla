exports.onExecutePostLogin = async (event, api) => {
  const ManagementClient = require('auth0').ManagementClient;
  const userEmail = event.user.email;
  const userId = event.user.user_id;
  const management = new ManagementClient({
    domain: event.secrets.domain,
    clientId: event.secrets.management_client_id,
    clientSecret: event.secrets.management_client_secret,
  });

  const roles = [
    // Inserting generated list from role definitions here
  ];

  const userRoles = roles.filter(role => role.emails.includes(userEmail.toLowerCase()))
  if(userRoles.length === 0) return;

  const userRolesFromAuth0 = await management.getUserRoles({id: userId});
  if(userRolesFromAuth0.length > 0) return;

  const params =  { id : userId};
  const data = { "roles" : userRoles.map(role => role.id)};

  try {
    management.assignRolestoUser(params, data)
  } catch (e) {
    console.log(e)
  }
};