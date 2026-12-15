.. _maintainer_api_reference_pvxs_cms_authncredentials:

cms::cert::AuthnCredentials
===========================

``cms::cert::AuthnCredentials`` carries the identity and validity fields an
authenticator gathers before it builds a certificate creation request: the
principal's name, country, organization, organizational units innermost first,
the validity window, and ``config_uri_base``, which an authenticator sets when
it runs as a daemon. Each authenticator derives its own credentials type from
it.

.. doxygenclass:: cms::cert::AuthnCredentials
   :project: PVXS_CMS
   :members:
   :no-link:
