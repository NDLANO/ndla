exports.onExecutePostLogin = async (event, api) => {
  const ndla_id = event.user.app_metadata.ndla_id;

  api.accessToken.setCustomClaim('https://ndla.no/user_name', event.user.name);
  api.accessToken.setCustomClaim('https://ndla.no/user_email', event.user.email);
  api.accessToken.setCustomClaim('https://ndla.no/client_id', event.client.client_id);
  api.accessToken.setCustomClaim('https://ndla.no/ndla_id', ndla_id);

  event.secrets.asd;

};