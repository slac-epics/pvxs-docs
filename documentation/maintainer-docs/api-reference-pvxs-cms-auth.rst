.. _maintainer_api_reference_pvxs_cms_auth:

cms::auth::Auth
===============

``cms::auth::Auth`` is the base class of the authenticators ``std``, ``krb``
and ``ldap`` (``AuthNStd``, ``AuthNKrb``, ``AuthNLdap``). Each registers itself
with ``AuthRegistry``; ``Auth::getAuth()`` returns the one for a type and
throws ``std::logic_error`` for an unknown type. In an ``authn*`` tool, an
authenticator gathers credentials (``getCredentials()``), builds a certificate
creation request (``createCertCreationRequest()``) and sends it to PVACMS
(``processCertificateCreationRequest()``). Inside PVACMS, ``verify()`` checks
each request of its type.

.. doxygenclass:: cms::auth::Auth
   :project: PVXS_CMS
   :members:
   :no-link:
