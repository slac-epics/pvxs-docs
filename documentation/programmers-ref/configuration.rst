.. _spva_configuration:

|guide| Configuration
======================

.. _environment_variables:

Environment Variables
---------------------

The following environment variables control SPVA behavior.

A server reads the ``PVAS`` form of a variable and falls back to the ``PVA``
form; a client reads only the ``PVA`` form. ``EPICS_PVA_SERVER_PORT`` is the
exception: a client reads it first and falls back to the ``PVAS`` form.

.. list-table::
   :widths: 28 24 48
   :header-rows: 1

   * - Variable
     - Value
     - Meaning
   * - ``EPICS_PVA_TLS_KEYCHAIN``, ``EPICS_PVAS_TLS_KEYCHAIN``
     - Path to a keychain file. Append ``;<password>`` if the file is encrypted.
     - The keychain holding this process's certificate, private key, and trust
       anchors. When unset, a client uses ``${XDG_CONFIG_HOME}/pva/1.5/client.p12``
       and a server ``${XDG_CONFIG_HOME}/pva/1.5/server.p12`` if that file
       exists. With no keychain a process uses plain TCP only. A client whose
       keychain holds trust anchors but no certificate connects over TLS
       without presenting one. A keychain with no trust anchor is refused.
   * - ``EPICS_PVA_TLS_OPTIONS``, ``EPICS_PVAS_TLS_OPTIONS``
     - Space-separated tokens, listed below.
     - TLS behavior. The server reads ``EPICS_PVAS_TLS_OPTIONS`` whole, so it
       replaces the client variable rather than adding to it.
   * - ``EPICS_PVA_CERT_PV_PREFIX``, ``EPICS_PVAS_CERT_PV_PREFIX``
     - Prefix, such as ``ORNL_CERTS``. Default ``CERT``.
     - Read by PVACMS and the authenticators only: the prefix PVACMS publishes
       under. Clients and servers read the status PV name from the
       certificate, not from this variable.
   * - ``EPICS_PVA_TLS_PORT``, ``EPICS_PVAS_TLS_PORT``
     - Port number, default ``5076``; or ``NO``, ``FALSE``, ``OFF``,
       ``DISABLED`` (case ignored).
     - The Secure PVAccess port: for a client, the server port to connect to;
       for a server, the local port to listen on. On a server a disable token
       stops the TLS listener. A client ignores a disable token and keeps the
       default port.
   * - ``EPICS_PVA_SERVER_PORT``, ``EPICS_PVAS_SERVER_PORT``
     - Port number, default ``5075``; or a disable token.
     - The plaintext PVAccess port. On a server a disable token stops the
       plaintext TCP listener. A client ignores a disable token and keeps the
       default port.
   * - ``EPICS_PVA_NAME_SERVERS``
     - Space-separated ``host[:port]`` entries. Prefix an entry with ``pvas://``
       for TLS; ``pva://`` or no prefix means plain TCP.
     - Client only: servers the client sends its searches to over TCP, as
       well as searching by UDP. A ``pvas://`` entry defaults to the TLS port,
       any other entry to the plaintext port.
   * - ``EPICS_PVA_BROADCAST_PORT``, ``EPICS_PVAS_BROADCAST_PORT``
     - Port number, default ``5076``; or a disable token.
     - UDP port for search requests and beacons. On a server a disable token
       stops the UDP search listeners and the beacons, so the server can only
       be found through a name server. A client reads only
       ``EPICS_PVA_BROADCAST_PORT`` and ignores a disable token.
   * - ``SSLKEYLOGFILE``
     - Path to a key log file.
     - When set, TLS session keys are written to this file. Compiled in by
       default; a build with ``PVXS_ENABLE_SSLKEYLOGFILE=NO`` ignores it.

The TLS option tokens:

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Token
     - Meaning
   * - ``client_cert=optional``
     - Default. A server lets a TLS handshake continue when the client
       presents no certificate. A certificate that is presented is validated,
       and an invalid one fails the handshake.
   * - ``client_cert=require``
     - A server fails any TLS handshake in which the client presents no valid
       certificate. Plain TCP connections are not affected.
   * - ``no_revocation_check``
     - This process does not monitor certificate status. PVACMS can still
       revoke the certificate; this process does not learn of it.
   * - ``no_stapling``
     - Servers do not staple certificate status, and clients do not request it.
       Takes no value; a value makes the token ignored, with a warning.
   * - ``no_own_cert_status_check``
     - See the note below.
   * - ``on_expiration=...``
     - Accepted and printed, but has no effect. When a process's own
       certificate becomes ``EXPIRED`` or ``REVOKED``, it stops using TLS and
       tears down its live TLS connections; a client reloads its keychain
       after the certificate's expiry.

.. note::

   Disabling both the plaintext TCP listener and the TLS listener leaves a server with no
   transport. ``Server`` construction throws ``std::runtime_error`` and ``reconfigure()``
   throws ``std::invalid_argument``, both with the message ``TCP disabled with TLS disabled
   or unavailable: no transport left to serve``. A build without OpenSSL has the TLS
   listener off already, so disabling the plaintext listener there throws as well.

.. note::

   A client can skip the check on its own certificate with the
   ``no_own_cert_status_check`` token in ``EPICS_PVA_TLS_OPTIONS``, or
   ``Config::disableOwnCertStatusCheck()`` in code. The check runs by default.

   The skip applies to a connection only when it is TLS and at least one configured name server
   is ``pvas://``. One TLS name server is enough, and the setting is per context, so a plain
   name server alongside a TLS one is relaxed as well. The client then treats its own
   certificate as settled when the context is created and is ready over TLS at once, rather than
   holding on plain TCP for a status answer that cannot arrive when the only route to the
   certificate manager is TLS only. The token appears in the printed TLS options when set.

.. _configuration:

API Configuration Options
-------------------------

The following configuration options are available in both
:doc:`pvxs::server::Config </maintainer-docs/api-reference-pvxs-server-config>` and
:doc:`pvxs::client::Config </maintainer-docs/api-reference-pvxs-client-config>`
via their public base class
:doc:`pvxs::impl::ConfigCommon </maintainer-docs/api-reference-pvxs-configcommon>`:

- `pvxs::impl::ConfigCommon::tls_keychain_file` - Set keychain file path
- `pvxs::impl::ConfigCommon::tls_client_cert_required` - Control client certificate requirements
- `pvxs::impl::ConfigCommon::tls_port` - Set TLS port number
