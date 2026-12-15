.. _secure_pvaccess_detail:

|security| Secure PVAccess
============================

.. _transport_layer_security:

Transport Layer Security
------------------------

SPVA secures PVAccess connections using TLS 1.3. Both peers may authenticate via X.509 certificates.
TLS 1.3 enforces a minimum protocol version (``SSL_CTX_set_min_proto_version(TLS1_3_VERSION)``) and
deprecates connection renegotiation. pvxs closes a TLS connection rather than renegotiating it when a
certificate's status becomes ``REVOKED``, ``EXPIRED`` or ``AUTHORITY_REVOKED``.

Three connection modes are supported:

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Mode
     - Description
   * - Plain TCP
     - No TLS.  Legacy ``ca``/``anonymous`` credentials only.
       Neither peer presents a certificate.
   * - TLS, server-authenticated
     - The connection is fully encrypted with TLS 1.3.  The server
       presents a certificate; the client verifies it but presents no
       certificate of its own.  The client's identity is
       ``anonymous`` or ``ca``; only the server's identity is
       cryptographically established.
   * - TLS, mutually authenticated (mTLS)
     - The connection is fully encrypted with TLS 1.3.  Both peers
       present and verify X.509 certificates.  Both identities are
       cryptographically established.  ``METHOD`` is ``x509`` on
       both sides.  This is the recommended mode for production
       deployments.

Supported Keychain-File Formats
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

+-----------+----------------------+-----------+-------------------------+------------------------------+-------------------------+
| File Type | Extension            | Encoding  | Includes Private Key?   | Includes Certificate Chain?  |     Common Usage        |
+===========+======================+===========+=========================+==============================+=========================+
|| PKCS#12  || ``.p12``, ``.pfx``  || Binary   || Optional (password)    || Yes                         || Distributing cert key  |
+-----------+----------------------+-----------+-------------------------+------------------------------+-------------------------+

Unsupported Certificate Formats
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

+-----------+----------------------+-----------+-------------------------+------------------------------+-------------------------+
| File Type | Extension            | Encoding  | Includes Private Key?   | Includes Certificate Chain?  |     Common Usage        |
+===========+======================+===========+=========================+==============================+=========================+
|| PEM      || ``.pem``, ``.crt``, || Base64   || Optional               || Optional (concatenated)     || Web servers, OpenSSL   |
||          || ``.cer``, ``.key``  ||          ||                        ||                             ||                        |
+-----------+----------------------+-----------+-------------------------+------------------------------+-------------------------+
|| JKS      || ``.jks``            || Binary   || Optional               || Yes                         || Java applications      |
+-----------+----------------------+-----------+-------------------------+------------------------------+-------------------------+

TLS Encapsulation
^^^^^^^^^^^^^^^^^

PVAccess messages are encapsulated within TLS 1.3 records. Each record carries a content type,
protocol version, length header, and the encrypted PVAccess payload.

.. image:: pvaencapsulation.png
   :alt: TLS Encapsulation of PVAccess
   :align: center

.. _protocol_operation:

Protocol Operation
------------------

.. _connection_establishment:

Connection Establishment
^^^^^^^^^^^^^^^^^^^^^^^^

A connection uses TLS when the client has a keychain, holding at least a trust anchor, and the
server has a keychain holding its certificate. The client then lists ``tls`` as well as ``tcp`` in
its searches, a server that can accept TLS answers with its TLS port, and the client connects
there. ``EPICS_PVAS_TLS_PORT`` sets the server's TLS port, default ``5076``; see
:ref:`environment_variables`.

To make a connection use TLS, provide a PKCS#12 keychain file via an environment variable or
programmatic configuration.  The keychain must contain the entity certificate, the private key,
and the CA chain back to the Root CA.  pvxs checks the certificate's extended key usage (TLS
client authentication for a client, TLS server authentication for a server) and verifies the CA
chain.

The keychain path is controlled by:

- ``EPICS_PVA_TLS_KEYCHAIN``: client-side keychain path
- ``EPICS_PVAS_TLS_KEYCHAIN``: server-side keychain path (overrides the client variable for
  server processes)

If a password was set when writing the P12 file, append it to the keychain path after a
semicolon:

- ``EPICS_PVA_TLS_KEYCHAIN=/path/to/client.p12;password``
- ``EPICS_PVAS_TLS_KEYCHAIN=/path/to/server.p12;password``

The first semicolon separates the keychain path from the password; all later characters remain
part of the password.  Separate keychain password-file environment variables are not supported.

To set the password from code, use ``ConfigCommon::setKeychainPassword()`` from the EXPERT API
(see :doc:`expert-api`).

When no environment variable is set, pvxs uses these keychain files if they exist:

- ``${XDG_CONFIG_HOME}/pva/1.5/client.p12`` for clients
- ``${XDG_CONFIG_HOME}/pva/1.5/server.p12`` for servers

For server-only authenticated TLS:

- The server accepts clients without a certificate unless ``EPICS_PVAS_TLS_OPTIONS`` contains
  ``client_cert=require``.
- The client must have a keychain file containing a trust anchor at ``EPICS_PVA_TLS_KEYCHAIN``.
  This file can be created using ``authnstd --trust-anchor --issuer <Issuer SKID>``.

Before any handshake, each agent loads its keychain and verifies the chain. When status checking
is on and its certificate carries a status extension, it subscribes to that certificate's status.
During the handshake, both peers verify each other's chain against their trust anchors, and a
server staples its own current status, which the client checks, ending the handshake if it does
not verify. After the handshake, each peer subscribes in the same way to the status of the
other's certificate, and waits for ``VALID`` before using the connection.

.. _spva_tls_across_implementations:

Configuring TLS across implementations
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

pvxs, p4p and Phoebus read the same keychain variables. Their defaults differ in Phoebus:

- When ``EPICS_PVAS_TLS_KEYCHAIN`` is not defined, a Phoebus server uses
  ``${XDG_CONFIG_HOME}/pva/1.5/server.p12`` if that file exists.
- A Phoebus client with ``EPICS_PVA_TLS_KEYCHAIN`` empty uses the server keychain, including
  that ``server.p12``. With neither, and ``EPICS_PVA_TLS_KEYCHAIN`` not defined, it uses
  ``${XDG_CONFIG_HOME}/pva/1.5/client.p12`` if that file exists.
- Defining a variable as empty turns off the file it would otherwise find.

``XDG_CONFIG_HOME`` defaults to ``~/.config``.
The table below shows how to pass them programmatically when you cannot or do not want to use the
shell environment.

.. list-table::
   :widths: 20 80
   :header-rows: 1

   * - Language
     - Programmatic TLS configuration
   * - **C++**
     - Set fields on ``pvxs::client::Config`` or ``pvxs::server::Config``
       before calling ``.build()``. Use ``setKeychainPassword()`` from the
       EXPERT API for passwords (see :doc:`expert-api`). Example::

         auto conf = pvxs::client::Config::fromEnv();
         conf.tls_keychain_file = "/path/to/client.p12";
         auto cli = conf.build();

   * - **Python (P4P)**
     - Pass a ``conf=`` dict with the same env-var names to
       ``Context()`` or ``Server()``. Example::

         from p4p.client.thread import Context
         ctxt = Context('pva', conf={
             'EPICS_PVA_TLS_KEYCHAIN': '/path/to/client.p12',
         }, useenv=False)

        The ``p4p`` package does **not** have a Python-level password API;
        embed the password in the path as ``/path/to/file.p12;password``
        (the same format accepted by the C++ library and Phoebus).

   * - **Java (Phoebus)**
     - Set Java system properties before constructing ``PVAClient`` or
       ``PVAServer``, or use environment variables.  System properties
       take precedence::

         System.setProperty("EPICS_PVA_TLS_KEYCHAIN",
                            "/path/to/client.p12");
         System.setProperty("EPICS_PVAS_TLS_KEYCHAIN",
                            "/path/to/server.p12");

        Embed the password in the path as ``/path/to/file.p12;password``.

.. note::

   A client without a keychain connects over plain TCP to any server that keeps its plain TCP
   listener; ``client_cert`` affects only TLS clients. A pvxs server started with
   ``EPICS_PVAS_SERVER_PORT=NO`` has no plain TCP listener and accepts only TLS. pvxs itself
   reads certificate status from PVACMS over plain TCP.

.. _state_machines:

State Machines
^^^^^^^^^^^^^^

*Server TLS Context State Machine:*

States: ``Init``, ``DegradedMode``, ``TcpReady``, ``TlsReady``.

- ``Init``: the context is being created. Creation ends in ``TlsReady`` when status checking is
  off (``no_revocation_check``), the certificate has no status extension, or its status is
  already ``VALID``; in ``DegradedMode`` when the certificate's status extension cannot be read;
  and in ``TcpReady`` otherwise. A keychain that cannot be used leaves the process with plain
  TCP only.
- ``TcpReady``: the certificate's status is not known to be good: it has not arrived, it is out
  of date, or it is a status such as ``PENDING_RENEWAL``. Plain TCP works. A server answers TLS
  searches and accepts TLS connections; a client makes TLS connections but creates no channels
  on them until ``TlsReady``, unless ``no_own_cert_status_check`` applies (see
  :ref:`environment_variables`). A ``VALID`` status moves the context to ``TlsReady``, and a
  ``TlsReady`` context returns here when its status stops being good.
- ``TlsReady``: certificate status is ``GOOD``; both TCP and TLS protocol requests are served.
- ``DegradedMode``: only TCP is permitted. The context also enters it when the certificate's
  status becomes ``REVOKED``, ``EXPIRED`` or ``AUTHORITY_REVOKED``: pvxs then closes the
  context's live TLS connections, and a server stops accepting TLS connections. A client leaves
  ``DegradedMode`` when it reloads its keychain, which it does two seconds after its
  certificate expires and on ``Context::reconfigure()``; a server leaves it on
  ``Server::reconfigure()``. No callback reports the teardown to the application; it observes
  its TLS connections dropping.

Transitions are driven by certificate validity, status monitoring results, and :ref:`configuration` options.

.. image:: /_images/spva_server_tls_context.png
   :alt: SPVA Server TLS Context State Machine
   :align: center

*Client TLS Context State Machine:*

States are the same as the server (``Init``, ``DegradedMode``, ``TcpReady``, ``TlsReady``). The
client never exits on TLS configuration issues; trust anchor validation and certificate status
govern initial transitions. A client whose keychain holds only trust anchors starts in
``TlsReady``.

.. image:: /_images/spva_client_tls_context.png
   :alt: SPVA Client TLS Context State Machine
   :align: center

*Peer Certificate Status State Machine:*

Applies to both clients and servers.

Status classes (internal grouping of PVACMS status values):

- ``UNKNOWN``: status not yet received, out of date, or any status not listed below, such as
  ``PENDING`` or ``PENDING_RENEWAL``. Connections wait; operations are not yet permitted. Once
  a peer's status has been good, a later unknown status leaves the connection open.
- ``GOOD``: certificate status is ``VALID``. TLS proceeds normally.
- ``BAD``: certificate status is ``REVOKED``, ``EXPIRED`` or ``AUTHORITY_REVOKED``. Connection
  is torn down immediately; no recovery.

Pseudo-states (terminal or immediate):

- ``STALE``: status validity period has elapsed; transitions immediately to ``UNKNOWN``.

Transitions are driven by status updates from :ref:`pvacms` and PVACMS availability.

Each TLS connection subscribes to its peer's certificate status when status checking is on and
the peer's certificate carries a status extension. Connections to the same peer certificate
share one subscription while any of them is open.

pvxs knows these certificate statuses: ``UNKNOWN``, ``VALID``, ``PENDING``,
``PENDING_APPROVAL``, ``PENDING_RENEWAL``, ``EXPIRED``, ``REVOKED`` and ``AUTHORITY_REVOKED``.
PVACMS can also send ``AUTHORITY_EXPIRED``, which pvxs treats as unknown.
OCSP status values: ``GOOD``, ``REVOKED``, ``UNKNOWN``.

.. image:: /_images/spva_peer_certificate_status.png
   :alt: SPVA Peer Certificate Status State Machine
   :align: center

.. _tls_handshake:

PVAccess Sequence Diagram
~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: /_images/pva_seq.png
   :alt: PVA Sequence Diagram
   :align: center

Secure PVAccess Sequence Diagram
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: /_images/spva_simple_seq.png
   :alt: SPVA Sequence Diagram
   :align: center

Download the detailed sequence diagrams :download:`with status monitoring </_images/spva_seq.png>`
and :download:`without status monitoring </_images/tls_seq.png>`.

Each agent presents an X.509 certificate verified against its own trust anchor (stored in the same
keychain file). Verification covers signature, expiration, usage flags, and up to 5 chain levels.
If the certificate carries a status monitoring extension, the agent subscribes to status updates
from :ref:`pvacms` and caches the result. During the handshake, peer certificates undergo the same
verification. A server staples its current status and the client checks it; each peer then
subscribes to the other's status. A ``GOOD`` status from PVACMS is required before trust is
granted.

.. _status_verification:

Certificate Status Verification
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

PVACMS returns ``GOOD`` for a certificate only when the certificate itself is good and every
certificate in its trust anchor chain back to the root is also good. Agents therefore need only
monitor their own entity certificate and their peer's entity certificate.

Status response handling:

- Own status not yet known to be good (``TcpReady``): a server answers TLS searches and accepts
  TLS connections; a client holds the channels on its TLS connections until its status is
  ``VALID``.
- Own status ``BAD`` (``REVOKED``, ``EXPIRED`` or ``AUTHORITY_REVOKED``): the context enters
  ``DegradedMode`` and closes its TLS connections. A server offers only TCP; a client returns
  the channels to searching.
- Own status ``GOOD`` (``VALID``): the server offers both TCP and TLS; the connection proceeds.
- Peer status, when the peer's certificate is monitored: a client creates no channels on a TLS
  connection, and a server does not complete connection validation, until the peer's status is
  ``VALID``. The connection closes when the peer's status becomes ``BAD``.

**Pre-Validated connection give-up.** When a TLS connection has completed the handshake but
has not yet completed secure channel admission (the "pre-Validated" state), the first
authoritative cert-status delivery for either the local cert or the peer cert drives a
deterministic exit:

- ``GOOD``: the admission gate releases and the channel completes over TLS (happy path).
- ``BAD`` class (own cert): the context enters ``DegradedMode``; all pre-Validated TLS
  connections are torn down. Channels fall back to TCP.
- ``BAD`` class (peer cert): the specific pre-Validated connection is torn down. The client
  returns the channel to searching; the server drops the connection.

This ensures no pre-Validated TLS connection waits indefinitely for a status that will not
become ``GOOD`` on the current connection attempt.

.. _status_caching:

Status Caching
^^^^^^^^^^^^^^

Agents subscribe to peer certificate status via :ref:`pvacms`. Status transitions trigger
connection re-evaluation. The most recent status is held in memory for the lifetime of the
subscription and reused within its validity period; connections to the same peer certificate
share it. A server staples its current status during the TLS handshake when stapling and status
checking are both enabled; the client checks the stapled status, then subscribes as usual.

Beacons
^^^^^^^

PVAccess Beacon Messages have not been upgraded to TLS support. Beacons remain unencrypted and
contain no sensitive information. They serve only as a server availability indicator. Clients must
not use beacon ports directly, and must not rely on beacons for secure discovery.

.. _protocol_debugging:

Protocol Debugging
------------------

TLS Packet Inspection
^^^^^^^^^^^^^^^^^^^^^

pvxs writes TLS session keys to the file that ``SSLKEYLOGFILE`` names, unless it was built with
``PVXS_ENABLE_SSLKEYLOGFILE=NO``. At runtime:

.. code-block:: shell

    export SSLKEYLOGFILE=/tmp/sslkeylog.log

In Wireshark: Edit > Preferences > Protocols > TLS, set "(Pre)-Master-Secret log filename" to the
``SSLKEYLOGFILE`` path.

Debug Logging
^^^^^^^^^^^^^

.. code-block:: shell

    export PVXS_LOG="pvxs.stapling*=DEBUG"

Debug log categories.

In the library:

- ``pvxs.ossl.init``           - TLS setup
- ``pvxs.ossl.io``             - TLS input and output
- ``pvxs.stapling``            - OCSP stapling
- ``pvxs.certs.con``           - what a connection decides about a certificate
- ``pvxs.certs.mon``           - certificate status monitoring
- ``pvxs.certs.status``        - certificate status
- ``pvxs.certs.status.setup``  - certificate status subscription setup
- ``pvxs.certs.time``          - certificate date handling
- ``pvxs.p12``                 - reading keychain files
- ``pvxs.st.cli``              - client state changes: TLS context, connections and channels
- ``pvxs.st.svr``              - server state changes: TLS context, server, connections and channels

In the certificate manager and its tools:

- ``cms.auth.std``             - standard authenticator
- ``cms.auth.krb``             - Kerberos authenticator
- ``cms.auth.ldap``            - LDAP authenticator
- ``cms.auth.common``          - what the authenticators share
- ``cms.auth.config``          - authenticator configuration
- ``cms.auth.ccr``             - making a certificate creation request
- ``cms``                      - PVACMS itself
- ``cms.certs.cms``            - issuing and signing
- ``cms.certs.cfg``            - PVACMS configuration
- ``cms.certs.status``         - certificate status
- ``cms.certs.status.ocsp``    - the OCSP status monitor
- ``cms.certs.file``           - reading and writing keychain files
- ``cms.p12``                  - PKCS#12 handling
- ``cms.certs.date``           - certificate date handling
- ``cms.certs.tool``           - ``pvxcert``
- ``cms.db.hardening``         - certificate database hardening
- ``cms.mailbox``              - writes to PVACMS PVs
- ``cms.perf``                 - ``pvxperf``
- ``cms.st.cms``               - the state each status PV read returns
- ``cms.svr.init``             - starting and stopping the periodic certificate monitor
- ``cms.svr.io``               - errors in the periodic certificate monitor
- ``cms.svr.pvwild``           - connections and operations on PVACMS PVs
- ``cms.svr.src``              - which PV names PVACMS claims

Each authenticator logs under its own name, so
``PVXS_LOG="cms.auth.ldap=DEBUG"`` raises the LDAP authenticator alone.

.. _network_deployment:

Network Deployment
------------------

Deployment Patterns
^^^^^^^^^^^^^^^^^^^

Three deployment patterns are supported:

- **Standard**: agents on networked hosts with local storage; certificates in local protected directories.
- **Diskless**: agents on hosts without local storage; certificates on network-mounted storage (NFS, SMB/CIFS, AFP) with optional password protection via diskless server.
- **Hybrid**: mix of standard and diskless nodes sharing a common trust anchor with consistent :ref:`cert_management`.

Keychain-File Storage
^^^^^^^^^^^^^^^^^^^^^

Keychain file paths follow the `XDG_CONFIG_HOME <https://specifications.freedesktop.org/basedir-spec/latest/>`_
standard. When ``XDG_CONFIG_HOME`` is unset, it defaults to ``~/.config``. The default directory is
``${XDG_CONFIG_HOME}/pva/1.5/``, with ``client.p12`` for clients and ``server.p12`` for servers.

Each keychain file contains the certificate, private key, and CA chain including the root certificate.
A keychain may hold more than one root, so one identity can be trusted by peers under
authorities that share nothing. One of them is the primary, the authority that issued the
identity; the rest are trusted only. ``pvxcert`` lists them all.
PVACMS and the authenticators write keychain files readable and writable by their owner only
(mode ``600``). Nothing watches a keychain file for changes: a client reloads its keychain two
seconds after its certificate expires, and on ``Context::reconfigure()``; a server reloads it on
``Server::reconfigure()``, which the IOC shell command ``pvxreconfigure`` calls.

Trust Establishment
^^^^^^^^^^^^^^^^^^^

Administrators distribute PKCS#12 files containing the Root CA certificate to all clients, stored at
the path given by ``EPICS_PVA_TLS_KEYCHAIN``. These files are replaced when new entity certificates
are generated, but the trust anchor certificate is preserved. Publicly signed trust anchor certificates
are not supported.

When using authenticators, the trust anchor is delivered with the entity certificate. The
authenticator accepts it only when it matches the authority named with ``--issuer`` or
``EPICS_PVA_AUTH_ISSUER``, or the authority the keychain already holds. With neither, it sends
no request; when the delivered authority does not match, it removes the keychain file it has
just written. The issuer also selects the PVACMS: the request goes to ``CERT:CREATE:<issuer>``,
where ``<issuer>`` is the first eight digits of the Issuer SKID. ``EPICS_PVA_ADDR_LIST`` and
``EPICS_PVA_AUTO_ADDR_LIST`` control where the request is sent.

To retrieve the trust anchor certificate from PVACMS:

.. code-block:: shell

    # Save to the location specified by EPICS_PVA_TLS_KEYCHAIN
    authnstd --trust-anchor --issuer <Issuer SKID>

    # Save to the location specified by EPICS_PVAS_TLS_KEYCHAIN
    authnstd -u server -a --issuer <Issuer SKID>

``<Issuer SKID>`` is the 40-digit identifier PVACMS prints at start-up. Without an issuer,
``authnstd`` exits with status 14. ``--trust-anchor`` replaces the trust anchors the keychain
holds and keeps its certificate, and refuses when the new anchors could not verify that
certificate.

:ref:`pvacms` acts as the site Certificate Authority and trust anchor for all nodes, handling the
full certificate lifecycle.
