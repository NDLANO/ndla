exports.onExecutePreUserRegistration = async (event, api) => {
  const ndla_id = require('uid-safe').sync(18);
  api.user.setAppMetadata("ndla_id", ndla_id);
};