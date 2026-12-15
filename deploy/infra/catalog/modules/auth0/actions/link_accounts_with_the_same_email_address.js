exports.onExecutePostLogin = async (event, api) => {
  // Check if email is verified, we shouldn't automatically merge accounts if this is not the case.
  if(!event.user.email_verified) return;

  const ManagementClient = require('auth0').ManagementClient;
  const management = new ManagementClient({
    domain: event.secrets.domain,
    clientId: event.secrets.management_client_id,
    clientSecret: event.secrets.management_client_secret,
  });

  const params = {
    search_engine: 'v3',
    q: 'email:"' + event.user.email + '" -user_id:"' + event.user.user_id + '"'
  };
  const users = await management.getUsers(params);
  if(users.length < 1) return;

  // In a rare case where there are several users returned by the query, we assume that the first user is the PrimaryUser
  // and all other users will be connected to that account.
  const primaryUser = users.shift();
  const usersToMerge = [...users, event.user];
  usersToMerge.map(user => {
    if(user.email_verified) {
      const primaryUserId = primaryUser.user_id;
      const [secondaryProvider, secondaryUserId] = user.user_id.split("|");

      const secondaryUserPayload = {
        "provider" : secondaryProvider,
        "user_id" : secondaryUserId
      }
      try {
        management.linkUsers(primaryUserId, secondaryUserPayload);
      } catch (e) {
        console.log(`Failed to link accounts ${primaryUserId.split("|")[0]} and ${secondaryProvider} `, e)
      }
    }
  })
}