exports.onExecutePostLogin = async (event, api) => {
  if(!event.user.app_metadata.ndla_id) {
    const ndla_id = require('uid-safe').sync(18);
    api.user.setAppMetadata("ndla_id", ndla_id);
  }
};
