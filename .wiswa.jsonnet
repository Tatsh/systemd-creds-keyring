local utils = import 'utils.libsonnet';

{
  uses_user_defaults: true,
  description: 'Read-only keyring backend for systemd service credentials.',
  keywords: ['credentials', 'keyring', 'secrets', 'systemd', 'systemd-creds'],
  project_name: 'keyrings-systemd-creds',
  version: '0.0.0',
  want_main: false,
  primary_module: 'keyrings',
  primary_module_qualified: 'keyrings.systemd_creds',
  pyproject+: {
    project+: {
      'entry-points'+: {
        'keyring.backends': { 'systemd-creds': 'keyrings.systemd_creds' },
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
