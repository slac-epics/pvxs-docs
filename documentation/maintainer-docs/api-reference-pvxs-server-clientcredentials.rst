.. _maintainer_api_reference_pvxs_server_clientcredentials:

pvxs::server::ClientCredentials
===============================

``pvxs::server::ClientCredentials`` describes the client of an operation;
every operation handle returns it from ``credentials()``. ``method`` is
``x509`` for a client that presented a certificate over TLS, ``ca`` for a
client that sent an account name, or ``anonymous``. ``account`` is the
certificate CN or the name sent. For ``x509``, ``authority`` holds the CNs of
the certificate authorities in the client's chain and ``subject`` the
certificate subject. ``roles()`` looks up the groups of ``account`` on the
server host.

.. doxygenstruct:: pvxs::server::ClientCredentials
   :members:
   :no-link:
