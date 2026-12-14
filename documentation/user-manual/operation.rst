.. _user_operation:

Operating Secure PVAccess
=========================

This page is the operator checklist. It tells you what has to be
configured and what has to be running before clients, IOCs, and services
can use Secure PVAccess. The quick-start pages show complete lab
walkthroughs; this page is the shorter day-to-day map.

Minimal deployment pieces
-------------------------

A working SPVA deployment has these pieces:

1. **PVACMS** — the certificate-management service and site certificate
   authority. It publishes certificate creation, status, listing, and
   administration process variables.
2. **A certificate for each identity** — clients use client certificates;
   IOCs and servers use server certificates; gateways usually need IOC
   certificates because they act as both client and server.
3. **A trust anchor** — each participant must trust the PVACMS root
   certificate that signed the peer certificates.
4. **Address-list configuration** — clients and servers must be able to
   find PVACMS for certificate status and, separately, find the process
   variables they use.
5. **Access security rules** — write and administration permissions should
   check authenticated identity, authority, protocol, and method where
   appropriate.

Happy-path build
----------------

If you are trying SPVA rather than developing it, use the prepackaged
container in :doc:`spvaqstart`. For a local build, check the three
repositories out side by side, point pvxs and pvxs-cms at their siblings, and
build in order:

.. code-block:: shell

   printf 'PVXS=$(TOP)/../pvxs\nEPICS_BASE=$(TOP)/../epics-base\n' > RELEASE.local
   make -C epics-base -j
   make -C pvxs -j
   make -C pvxs-cms -j

The tools are then in ``pvxs/bin/<arch>`` and ``pvxs-cms/bin/<arch>``. The
programmer reference has the detailed build variants and link rules:
:doc:`/programmers-ref/building`.

Start PVACMS
------------

PVACMS creates its own root certificate, administrator certificate, server
certificate, database, and access security file on first start:

.. code-block:: shell

   export XDG_CONFIG_HOME=${XDG_CONFIG_HOME:-$HOME/.config}
   export XDG_DATA_HOME=${XDG_DATA_HOME:-$HOME/.local/share}
   pvacms -v

Common files created on first start are:

.. list-table::
   :header-rows: 1

   * - File
     - Purpose
   * - ``$XDG_CONFIG_HOME/pva/1.5/cert_auth.p12``
     - PVACMS root certificate authority keychain.
   * - ``$XDG_CONFIG_HOME/pva/1.5/pvacms.p12``
     - PVACMS server keychain.
   * - ``$XDG_CONFIG_HOME/pva/1.5/admin.p12``
     - Initial administrator client keychain.
   * - ``$XDG_CONFIG_HOME/pva/1.5/pvacms.acf``
     - PVACMS access security file.
   * - ``$XDG_CONFIG_HOME/pva/1.5/trust_anchor.p12``
     - The root certificate alone, to hand to clients and servers.
   * - ``$XDG_DATA_HOME/pva/1.5/certs.db``
     - Certificate database.

The start-up banner reports the ``Issuer SKID``: the subject key identifier of
the certificate authority in full. Give it to everyone who requests a
certificate. See :doc:`pvacms` for full PVACMS configuration.

Create certificates
-------------------

Use the authenticator that matches your site. The first request from a
keychain that holds no certificate authority must name the authority in full,
with ``--issuer`` or ``EPICS_PVA_AUTH_ISSUER``, so a certificate authority
offered over the network is not trusted on its own say-so:

.. code-block:: shell

   export EPICS_PVA_AUTH_ISSUER=<Issuer SKID from the PVACMS banner>

   # Standard authenticator, usually requires administrator approval.
   authnstd -u client
   authnstd -u server
   authnstd -u ioc

   # Kerberos or LDAP sites use their matching tools.
   authnkrb -u client
   authnldap -u client

The resulting keychain is normally written under
``$XDG_CONFIG_HOME/pva/1.5/``. Client tools use ``client.p12`` by default;
servers use ``server.p12`` by default. Use ``pvxcert`` to inspect, approve,
deny, revoke, list, or query certificate status. An authenticator run with
``-D`` stays running and renews its certificate when PVACMS asks. See
:doc:`cli`.

Configure clients
-----------------

For command-line clients such as ``pvxget``, ``pvxput``, ``pvxinfo``, and
``pvxcall``:

.. code-block:: shell

   export EPICS_PVA_TLS_KEYCHAIN=$HOME/.config/pva/1.5/client.p12
   export EPICS_PVA_ADDR_LIST="pvacms-host ioc-host"
   export EPICS_PVA_AUTO_ADDR_LIST=NO

Then use the normal PVAccess commands:

.. code-block:: shell

   pvxinfo test:spec
   pvxget test:spec
   pvxput test:spec 1

Configure IOCs and servers
--------------------------

For an IOC or server process:

.. code-block:: shell

   export EPICS_PVAS_TLS_KEYCHAIN=/path/to/server.p12
   export EPICS_PVAS_TLS_OPTIONS="client_cert=require"
   export EPICS_PVAS_SERVER_PORT=NO
   export EPICS_PVA_ADDR_LIST="pvacms-host"
   export EPICS_PVA_AUTO_ADDR_LIST=NO

``client_cert=require`` makes every TLS connection present a client
certificate. It does not touch the plain TCP listener: a client without a
certificate still connects there, as ``anonymous`` or ``ca``.
``EPICS_PVAS_SERVER_PORT=NO`` closes the plain TCP listener, so the server is
reached over TLS only. Leave it out where plain PVAccess access is an
intentional compatibility choice. When the server's own certificate is revoked
or expires, it stops serving TLS and keeps serving plain TCP if that listener
is open.

Run through a gateway
---------------------

The Secure PVA Gateway bridges networks while preserving identity-based
access control. Use it when clients outside the controls network need
controlled access to internal process variables. The gateway needs its
own certificate, upstream address-list configuration, downstream listener
configuration, and access security rules. The full deployment walkthrough
is :doc:`spvaqsgw`.

Routine checks
--------------

Useful operator checks are:

.. code-block:: shell

   pvxcert -f ~/.config/pva/1.5/client.p12
   pvxcert <certificate-id>
   pvxinfo -v test:spec

Keep a copy of the PVACMS database and of the certificate authority keychain.
Losing the certificate authority keychain means existing trust relationships
cannot be recreated from the database alone.
