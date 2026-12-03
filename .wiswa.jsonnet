local utils = import 'utils.libsonnet';

{
  uses_user_defaults: true,
  description: 'Keyring backend for systemd service credentials.',
  keywords: ['credentials', 'keyring', 'secrets', 'systemd', 'systemd-creds'],
  project_name: 'systemd-creds-keyring',
  version: '0.1.0',
  want_main: false,
  security_policy_supported_versions: { '0.1.x': ':white_check_mark:' },
  pyproject+: {
    project+: {
      'entry-points'+: {
        'keyring.backends': { 'systemd-creds': 'systemd_creds_keyring' },
      },
    },
    tool+: {
      poetry+: {
        dependencies+: {
          'jaraco.classes': utils.latestPypiPackageVersionCaret('jaraco.classes'),
          keyring: utils.latestPypiPackageVersionCaret('keyring'),
        },
      },
    },
  },
}
