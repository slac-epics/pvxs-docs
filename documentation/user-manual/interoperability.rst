.. _user_interoperability:

Interoperability and Backwards Compatibility
============================================

SPVA is Secure PVAccess. It secures PVAccess connections with TLS and
X.509 certificates, but it does not change Channel Access and it does not
make plain PVAccess clients magically secure. Mixed deployments are
therefore normal during migration.

What remains compatible
-----------------------

.. list-table::
   :header-rows: 1

   * - Tool or component
     - Compatibility rule
   * - Existing Channel Access clients
     - Continue to use Channel Access. They do not use SPVA certificates.
   * - Existing plain PVAccess clients
     - Can still connect to servers that advertise or allow plain TCP.
   * - SPVA-capable pvxs tools
     - Use TLS when configured with a keychain and when the server offers
       TLS.
   * - IOCs built with pvxs IOC support
     - Can serve securely when configured with a server keychain and SPVA
       options.
   * - Secure PVA Gateway
     - Can bridge networks and enforce access rules using authenticated
       identity.
   * - Phoebus / CS-Studio
     - The Java PVAccess library in Phoebus ``master`` speaks Secure
       PVAccess: TLS, X.509 client certificates read from
       ``EPICS_PVA_TLS_KEYCHAIN``, ``pvas://`` name servers, and
       ``CERT:STATUS`` monitoring.

Mixed secure and plain operation
--------------------------------

SPVA deployments commonly run in one of three modes:

* **Plain compatibility period**: servers still answer plain PVAccess on
  their plain TCP listener, so old clients keep working while certificates
  are rolled out.
* **Server-authenticated TLS**: clients verify the server but do not
  present client certificates. This protects against passive observation
  and server spoofing, but it does not give the server a user identity for
  access security.
* **Mutual TLS**: both sides present certificates. This is the normal
  end state for identity-based authorization.

A server with a keychain listens on both its plain TCP port and its TLS
port, so old clients keep working with no further setting. ``client_cert``
decides only what a TLS connection must present: ``optional``, the default,
accepts a TLS client with no certificate, and ``require`` refuses one.

To serve TLS only, close the plain TCP listener:

.. code-block:: shell

   export EPICS_PVAS_TLS_OPTIONS="client_cert=require"
   export EPICS_PVAS_SERVER_PORT=NO

While the plain listener is open, plain clients connect as ``anonymous`` or
``ca``. If they can write to a process variable, access security must allow
that explicitly.

Gateway deployments
-------------------

The gateway is the preferred compatibility boundary when different
network zones have different trust levels. A common pattern is:

* internal IOCs require SPVA and trust PVACMS;
* the gateway has an IOC certificate and is authorized to reach internal
  process variables;
* external clients connect to the gateway, optionally with their own
  certificates;
* the gateway's PV list decides which PVs external clients can find and
  read, and its access security rules decide who may write.

See :doc:`spvaqsgw` for a worked example: certificates for the gateway,
the IOCs and the users, a workstation outside the laboratory, and the
write checks in the gateway and the IOC.

Phoebus and CS-Studio
---------------------

Phoebus is the current CS-Studio generation and has its own Java PVAccess
implementation. It does not link against the C++ pvxs library. That means
Java-side SPVA support must match the same wire-level protocol, but it is
implemented independently.

Operationally, check three things before relying on a Phoebus deployment
for SPVA:

1. the Phoebus build includes Java PVAccess TLS support;
2. the Java process can read the expected keychain and trust anchor;
3. certificate-status monitoring semantics match the PVACMS deployment.

The central SPVA protocol semantics are in :doc:`/protocol-spec/spva`.
Phoebus documents its own setup in ``core/pva/TLS.md``.

Migration checklist
-------------------

1. Start PVACMS and verify administrator access with ``pvxcert``.
2. Issue certificates for a small client/server pair and test with
   ``pvxinfo`` and ``pvxget``.
3. Enable SPVA on one non-critical IOC or service.
4. Decide how long the plain TCP listener stays open during migration.
5. Move cross-zone access behind the Secure PVA Gateway.
6. Convert access security rules to check authenticated identity where
   writes or administrative operations are involved.
7. Set ``EPICS_PVAS_SERVER_PORT=NO`` once all required clients have a secure
   path.
