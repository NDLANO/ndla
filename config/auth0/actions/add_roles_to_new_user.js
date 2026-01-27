exports.onExecutePostLogin = async (event, api) => {
  const ManagementClient = require('auth0').ManagementClient;
  const userEmail = event.user.email.toLowerCase();
  const userId = event.user.user_id;
  const management = new ManagementClient({
    domain: event.secrets.domain,
    clientId: event.secrets.management_client_id,
    clientSecret: event.secrets.management_client_secret,
  });

  const roleNameToId = // {{roleNameToId}}

  const roles = Object.entries(roleNameToId).filter(([_, roleData]) => {
    return !!roleData.emails.includes(userEmail);
  });

  const rolePermissions = roles.flatMap(([_, roleData]) => roleData.permissions);
  const userPermissions = [...new Set(rolePermissions)];
  const hasPermissions = userPermissions.length > 0;
  const wasEdUser = event.user.isOrWasEdUser;
  api.user.setAppMetadata("isOrWasEdUser", hasPermissions || wasEdUser);
  api.user.setAppMetadata("permissions", userPermissions);

  try {
    const preExistingRoles = await management.users.getRoles({id: userId});
    const preExistingRoleIds = new Set(preExistingRoles.data.map(r => r.id));
    const wantedRoles = new Set(roles.map(([_, roleData]) => roleData.id));

    const missingRoleIds = [...wantedRoles].filter(roleId => !preExistingRoleIds.has(roleId));
    const surplusRoleIds = [...preExistingRoleIds].filter(roleId => !wantedRoles.has(roleId));
    const promises = [];

    if (missingRoleIds.length > 0) {
      console.log("Assigning roles to user:", userId, missingRoleIds);
      const promise = management.users.assignRoles({id: userId}, {roles: missingRoleIds})
      promises.push(promise);
    }

    if (surplusRoleIds.length > 0) {
      console.log("Deleting roles from user:", userId, missingRoleIds);
      const promise = management.users.deleteRoles({id: userId}, {roles: surplusRoleIds})
      promises.push(promise);
    }

    await Promise.all(promises);
  } catch (e) {
    console.log(e)
  }
};
