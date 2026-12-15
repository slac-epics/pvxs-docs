.. _authorization:
.. _spvaauthorization:

|security| Authorization
=========================

:ref:`Authentication and Authorization<glossary_auth_vs_authz>` with Secure PVAccess.

- **Authentication** (AuthN) determines and verifies the identity of a client or server.
- **Authorization** (AuthZ) defines and enforces access rights to PV resources.

Secure PVAccess extends EPICS access security with access control based on authentication method,
certifying authority, and transport protocol.

Reading the peer identity in server code
-----------------------------------------

Each Secure PVAccess implementation exposes the authenticated peer identity
through its own server-side API, and each exposes a different part of it:

- pvxs gives the authentication method (``anonymous``, ``ca``, or ``x509``),
  the account name, the certificate authorities, the peer address, and
  whether the connection is over TLS.
- P4P gives the peer address, and the method and account name together in
  one string.
- Phoebus gives the method, the user name, and the client host.

**C++**

pvxs delivers the identity through
:doc:`pvxs::server::ClientCredentials </maintainer-docs/api-reference-pvxs-server-clientcredentials>`,
available from any operation callback:

.. code-block:: c++

   #include <pvxs/nt.h>
   #include <pvxs/server.h>
   #include <pvxs/sharedpv.h>

   auto pv(pvxs::server::SharedPV::buildMailbox());
   pv.onPut([](pvxs::server::SharedPV& pv,
               std::unique_ptr<pvxs::server::ExecOp>&& op,
               pvxs::Value&& value) {
       const auto& creds = op->credentials();

       if (creds->method == "x509") {
           // Mutual TLS: creds->account is the peer's certificate CN
           // creds->isTLS is true
           // creds->roles() looks up the account's groups on this host
           if (creds->account != "alice") {
               op->error("not authorized");
               return;
           }
       } else if (creds->isTLS) {
           // Server-only TLS: encrypted, and the client presents no certificate
       } else {
           // Plain TCP
       }

       pv.post(value);
       op->reply();
   });
   pv.open(pvxs::nt::NTScalar{pvxs::TypeCode::Float64}.create());

   auto serv(pvxs::server::Config::fromEnv().build());
   serv.addSource("mysrc", pvxs::server::StaticSource::build().add("MY:PV", pv).source());
   serv.run();

**Python (P4P)**

P4P delivers the identity through the ``op`` argument passed to put and
RPC handler functions:

.. code-block:: python

   from p4p.nt import NTScalar
   from p4p.server import Server
   from p4p.server.thread import SharedPV

   pv = SharedPV(nt=NTScalar('d'), initial=0.0)

   @pv.put
   def handle(pv, op):
       account = op.account()   # str: method and identity, for example "x509/alice"
       peer    = op.peer()      # str: "ip:port"
       roles   = op.roles()     # set of str: group memberships

       if 'engineers' not in roles:
           op.done(error='access denied')
           return
       pv.post(op.value())
       op.done()

   Server.forever(providers=[{'MY:PV': pv}])

``op.account()`` returns the method and the identity together:

- ``x509``: ``x509/`` followed by the certificate's common name, as in
  ``x509/alice``.
- ``ca``: the user name the client sent, with no prefix.
- ``anonymous``: ``anonymous/anonymous``.

The method is the part before the first ``/``, and only ``ca`` has no
prefix. The server operation object has no accessor for the authorities or
the transport. Only the P4P gateway's own channel objects carry them, as
``authority`` and ``protocol`` (``TLS`` or ``TCP``), beside ``method``.

**Java (Phoebus core-pva)**

Phoebus delivers the identity through ``ClientAuthentication``, passed to
``ServerAuthorization.hasWriteAccess()`` and available from
``PVAServer.getClientInfos()``:

- ``getType()`` returns ``PVAAuth.anonymous``, ``PVAAuth.ca``, or
  ``PVAAuth.x509``.
- ``getUser()`` returns the certificate CN for ``x509``, the user name the
  client sent for ``ca``, and ``nobody`` for ``anonymous``.
- ``getHost()`` returns the client's address, or for ``ca`` the address of
  the host name the client sent.

.. code-block:: java

   import org.epics.pva.common.PVAAuth;
   import org.epics.pva.data.PVADouble;
   import org.epics.pva.data.PVAStructure;
   import org.epics.pva.server.ClientAuthentication;
   import org.epics.pva.server.PVAServer;
   import org.epics.pva.server.ServerAuthorization;

   try (PVAServer server = new PVAServer()) {
       // Install a custom authorization handler
       server.configureAuthorization(new ServerAuthorization() {
           @Override
           public boolean hasWriteAccess(String pv_name,
                                         ClientAuthentication auth) {
               if (auth.getType() == PVAAuth.x509) {
                   return auth.getUser().equals("alice");
               }
               // Deny anonymous and ca writes
               return false;
           }
       });

       PVAStructure data = new PVAStructure("demo", "demo_t",
                                            new PVADouble("value", 0.0));
       server.createPV("MY:PV", data, (tcp, pv, changes, written) -> {
           pv.update(written);
       });

       Thread.sleep(Long.MAX_VALUE);
   }

To list the connected clients and their identities:

.. code-block:: java

   for (PVAServer.ClientInfo info : server.getClientInfos()) {
       System.out.printf("  %s  auth=%s%n",
           info.address(), info.authentication());
   }

.. _site_authentication_methods:

Authentication Method
-----------------------

anonymous Method
^^^^^^^^^^^^^^^^^^

No credentials are supplied.

ca Method
^^^^^^^^^^

The client sends a user name and a host name in its connection validation
message. The server does not verify them.

x509 Method
^^^^^^^^^^^^

The ``x509`` method authenticates clients using an X.509 certificate. Clients may obtain
certificates from site authenticators (Kerberos, LDAP, or a standard username/organization
authenticator). The x509 method integrates with Secure PVAccess via a PKCS#12 keychain file.


Certifying Authority
--------------------

The Certifying Authority (Certificate Authority or Trust Anchor) attests to the identity of
EPICS agents. A client and server must share a common trust anchor. Certificates issued by
the PVACMS service are signed by a common CA, so clients and servers agree implicitly. When
providing your own certificates, the trust anchor certificate must be distributed to all
communicating clients and servers.


Protocol
--------

- ``TLS`` - Transport Layer Security (Secure PVAccess)
- ``TCP`` - Transmission Control Protocol (legacy)

The TLS protocol is negotiated during the TLS handshake using the X.509 certificate provided
by the server and, optionally, by the client.


Access Control
--------------

Secure PVAccess extends the EPICS Access Control File (ACF) syntax with three rule predicates,
``METHOD``, ``AUTHORITY``, and ``PROTOCOL``, and an ``RPC`` permission. A rule that uses none of
them matches clients as it does in any EPICS ACF.

.. _acf_implementation_coverage:

ACF implementation coverage by language
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The three implementations parse and evaluate ACF files independently. They
differ in the predicates they support and in the operations they check:

.. list-table::
   :widths: 20 18 62
   :header-rows: 1

   * - Implementation
     - ``METHOD``, ``AUTHORITY``, ``PROTOCOL``
     - Notes
   * - **C++ pvxs / pvxsIoc**
     - Supported
     - Evaluated by epics-base ``asLib``. Build pvxs against a base that
       defines ``EPICS_ASLIB_HAS_IDENTITY``, such as
       ``slac-epics/epics-base-tls`` branch ``7.0-secure-pvaccess``. UAG
       subject entries also need ``EPICS_ASLIB_HAS_SUBJECT_UAG``. Against
       another base, pvxs passes an ``x509`` client to access security as
       the user ``x509/<CN>``. pvxsIoc checks the rules before each put
       (``asCheckPut()``) and does not check reads. A pvxs server that calls
       ``asLib`` itself can also check reads (``asCheckGet()``) and RPC
       (``asCheckRPC()``).
   * - **Python P4P gateway**
     - Supported
     - P4P has its own ACF parser (``p4p.asLib``, written in Python with
       PLY), used by the ``pvagw`` gateway. It evaluates ``METHOD``,
       ``AUTHORITY``, and ``PROTOCOL`` against the method, authorities, and
       protocol of each client when a channel opens. It matches an
       ``AUTHORITY`` predicate when any authority in the client's chain has
       a common name declared with a listed name, wherever that authority
       sits in the chain. It matches no UAG subject entry. It disables a rule
       that contains a predicate other than ``UAG``, ``HAG``, ``CALC``,
       ``METHOD``, ``AUTHORITY``, or ``PROTOCOL``. The gateway checks puts
       and RPC, not reads: its pvlist file decides which PVs each host can
       reach.
   * - **Java Phoebus core-pva**
     - Not supported
     - ``FileBasedServerAuthorization`` reads a pvlist file and an ACF file.
       Its parser accepts only ``UAG``, ``HAG``, ``ASG``, and ``RULE`` with
       ``READ`` or ``WRITE``; anything else fails the load. It checks writes
       only, and refuses anonymous clients. Without it, a Phoebus server lets
       every client that is not anonymous write. For other policies, subclass
       ``ServerAuthorization`` and override
       ``hasWriteAccess(pv_name, client_auth)``.

.. warning::

   Each implementation reads ACF files with its own parser. An ACF file that pvxsIoc loads can
   fail to load in Phoebus, and P4P matches ``AUTHORITY`` predicates differently and matches no
   subject entry. Check an ACF file with the implementation you deploy.

EPICS Security Access Control File (ACF) Extensions
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

METHOD
~~~~~~~

The ``METHOD`` predicate restricts access based on authentication method:

- ``x509``: Certificate-based authentication
- ``ca``: A user name the client sends, which the server does not verify
- ``anonymous``: Access without a specified name

Values may be quoted or unquoted strings, and case is ignored.

Example:

.. code-block:: text

   RULE(1,READ) {
       METHOD("x509")
   }

This rule matches any client that presents an X.509 certificate to assert its identity.

AUTHORITY
~~~~~~~~~

``AUTHORITY`` serves two roles in ACF files.

**1. Top-level declaration**

Declares the hierarchy of Certificate Authorities, tracing back to the root CA. Intermediate
nodes need not be named. The ``CN`` field of each CA certificate's subject provides the name.

Example:

.. code-block:: text

    AUTHORITY(AUTH_EPICS_ROOT, "EPICS Root Certificate Authority") {
        AUTHORITY("SNS Intermediate CA") {
            AUTHORITY(AUTH_SNS_CTRL, "SNS Control Systems CA")
            AUTHORITY(AUTH_BEAMLINE, "SNS Beamline Operations CA")
        }
    }

    AUTHORITY(AUTH_EPICS_IT_ROOT, "EPICS IT Root Certificate Authority") {
        AUTHORITY(AUTH_EPICS_USERS, "EPICS Users Certificate Authority")
    }

**2. Rule predicate**

References a top-level ``AUTHORITY`` declaration to constrain a rule. Applicable only for
x509 authentication. Multiple authorities may be listed; any one match is sufficient.

A listed authority matches a certificate issued by that authority or by any authority below it:
asLib compares the declared chain of common names, from the root down, with the start of the
client's chain. Declare every authority a rule names; asLib skips the rule when it reaches an
undeclared name, and logs ``Certificate Authority Not Defined``.

Example:

.. code-block:: text

   RULE(1,READ) {
       AUTHORITY(AUTH_EPICS_USERS, AUTH_EPICS_ROOT)
   }

This rule matches a client whose certificate comes from the EPICS Users Certificate Authority,
the EPICS Root Certificate Authority, or any authority below either of them.

.. code-block:: text

   RULE(1,WRITE) {
       AUTHORITY(AUTH_SNS_CTRL)
   }

This rule matches a client whose certificate comes from the SNS Control Systems CA, under the SNS
Intermediate CA and the EPICS Root Certificate Authority, or from any authority below it.

PROTOCOL
~~~~~~~~

The ``PROTOCOL`` predicate restricts access based on transport:

- ``TCP``: Unencrypted connection
- ``TLS``: Encrypted connection

Values may be quoted or unquoted strings, upper or lower case. A rule without ``PROTOCOL``
matches both. asLib disables a rule whose ``PROTOCOL`` names anything else, with a warning.

Example:

.. code-block:: text

   RULE(1,READ) {
       PROTOCOL("TLS")
   }

This rule matches any client connecting over TLS. That is always the case when a client
presents an X.509 certificate, and also covers server-only TLS connections, where the method
is ``ca`` or ``anonymous``.

A ``NONE`` rule grants nothing and takes away nothing that another rule grants, so
``RULE(1,NONE) { PROTOCOL("TCP") }`` keeps no client out. To keep plain TCP clients out, add
``PROTOCOL("TLS")`` to every rule that grants access.

UAG Subject Entries
~~~~~~~~~~~~~~~~~~~

An entry in a ``UAG`` is normally a user name, matched whole against the name the connection
presents. Over a TLS connection the peer also holds a certificate whose subject carries more
than a name: the organization it belongs to, the organizational units within that organization,
and the country. An entry may name those fields, so a rule can be written about everyone in one
department rather than about each person. Subject entries need an epics-base that defines
``EPICS_ASLIB_HAS_SUBJECT_UAG``; P4P and Phoebus match no subject entry.

A subject entry is a single double-quoted string of key and value pairs. A comma separates
pairs, an equals sign separates a key from its value, and spaces around either are ignored.
Both kinds of entry may appear in one group:

.. code-block:: text

   UAG(operators) {
       alice,
       "CN=dave,O=acme",
       "OU=beamline,O=lbnl"
   }

The keys are ``CN`` for the common name, ``O`` for the organization, ``OU`` for an
organizational unit, and ``C`` for the country. Case is ignored in a key, so ``cn`` and ``CN``
are the same key. Wrap a value that contains a comma, an equals sign, or a space in single
quotes: ``O='Acme, Inc.'``. No subject entry matches a certificate whose subject contains a
single quote, because pvxs offers no subject for such a certificate.

**Only a certificate matches one**

A subject entry is matched only against a peer that presented a certificate, that is, a
connection whose protocol is ``TLS`` and whose method is ``x509``. The server fills both in from
the transport and the peer chooses neither. Every other identity is a name the client sent, and
is matched whole and exactly. A name is read as a name however it is written,
so a name containing an equals sign matches nothing here: an equals sign is not a name
character, and a quoted entry is a subject entry.

**What makes an entry match**

An entry places a condition on each field it names, and all of its conditions must hold.

- The common name, the organization, and the country match by equality. Each is single-valued,
  so an entry may name each at most once.
- Every organizational unit the entry names must appear among the peer's units in the same
  relative order, though not necessarily next to one another.

Order matters because a subject is written leaf first, so each unit contains the one before it.
``CN=alice, OU=staff, OU=beamline, O=lbnl, C=US`` says alice is in staff, staff is within
beamline, and beamline is within lbnl. ``"OU=staff,OU=beamline"`` therefore asks for staff
within beamline, while ``"OU=beamline,OU=staff"`` asks for the opposite and does not match.

Against that subject:

.. list-table::
   :widths: 30 12 58
   :header-rows: 1

   * - Entry
     - Matches
     - Why
   * - ``alice`` or ``"CN=alice"``
     - yes
     - The common name only.
   * - ``"OU=beamline"``
     - yes
     - Beamline is among her units. This also matches a beamline person at another
       organization, so name the organization when that matters.
   * - ``"OU=beamline,O=lbnl"``
     - yes
     - The unit is present and the organization matches.
   * - ``"OU=staff,OU=beamline"``
     - yes
     - Both units are present, in containment order.
   * - ``"OU=beamline,OU=staff"``
     - no
     - The order asks for beamline inside staff, which is not so.
   * - ``"CN=bob,OU=beamline"``
     - no
     - The common name differs.

Naming a unit twice in one entry requires both, since the conditions combine. To accept either,
write two entries in the same group; entries within a group are alternatives.

A plain name entry matches the peer's common name, whether the connection presents a bare name
or a full subject. pvxs offers the subject only when it names more than the common name, so
``"CN=alice"`` does not match a certificate whose subject is ``CN=alice`` alone; the plain entry
``alice`` does.

**Entries that fail the load**

A malformed entry is an error like any other error in the file: a message naming the line goes
to standard error, the file is rejected, and the configuration already in use is kept. An entry
is rejected when it names a key other than ``CN``, ``O``, ``OU``, or ``C``; when a key or a
value is empty; when a pair has no equals sign; when a quoted value is never closed; when text
other than a comma follows a closing quote; when ``CN``, ``O``, or ``C`` is given more than
once; or when the same key and value are written twice.

RPC Permission
~~~~~~~~~~~~~~~

The ``RPC`` permission type supplements ``NONE``, ``READ`` (GET), and ``WRITE`` (PUT) to
control access to PVAccess RPC messages.

- In asLib the permissions are ordered ``NONE``, ``READ``, ``WRITE``, ``RPC``, and each grants
  the ones before it. A server checks RPC access with ``asCheckRPC()``; pvxsIoc serves no RPC
  on database records.
- In the P4P gateway, ``WRITE`` grants put and RPC, and ``RPC`` grants RPC alone. The gateway
  refuses an RPC that no rule grants, with the error ``RPC permission denied by gateway``.

Example:

.. code-block:: text

   RULE(1,RPC) {
       UAG(admins)
   }

Full ACF Examples
~~~~~~~~~~~~~~~~~

*Authorization based on PROTOCOL, METHOD, and AUTHORITY*

.. code-block:: text

    UAG(operators) {greg, karen, ralph}
    UAG(engineers) {kay, george, michael}
    UAG(admins) {aqeel, earnesto, pierrick}

    AUTHORITY(AUTH_EPICS_ROOT, "EPICS Root Certificate Authority") {
        AUTHORITY("Intermediate CA") {
            AUTHORITY(AUTH_LBNL_CTRL, "LBNL Certificate Authority")
        }
        AUTHORITY(AUTH_SLAC_ROOT, "SLAC Certificate Authority") {
            AUTHORITY(AUTH_EPICS_USERS, "EPICS Users Certificate Authority")
        }
    }


    ASG(DEFAULT) {
    # Default - No access
       RULE(0,NONE)

    # Read access for operators, engineers, and administrators over TLS
       RULE(1,READ) {
           UAG(operators,engineers,admins)
           PROTOCOL(tls)
       }

    # RPC for administrators holding a certificate from the
    # EPICS Root Certificate Authority or any authority below it
       RULE(1,RPC) {
           UAG(admins)
           METHOD("x509")
           AUTHORITY(AUTH_EPICS_ROOT)
       }

    # Write access for engineers and administrators holding a certificate
    # from the LBNL or SLAC authorities, or any authority below them
       RULE(1,WRITE) {
           UAG(engineers,admins)
           METHOD(x509)
           AUTHORITY(AUTH_LBNL_CTRL, AUTH_SLAC_ROOT)
       }
    }

*Legacy compatible with Enhanced Security*

.. code-block:: text

    UAG(operators) {greg, karen, ralph}

    AUTHORITY(AUTH_EPICS_ROOT, "EPICS Root Certificate Authority")

    # Support both plain PVAccess and Secure PVAccess clients
    ASG(backward_compatible) {
       RULE(0,NONE)
       # Legacy access - read only
       RULE(1,READ) {
           METHOD("ca", "anonymous")
           PROTOCOL(tcp)
       }
       # Enhanced access - write with secure authentication
       RULE(1,WRITE) {
           UAG(operators)
           METHOD("x509")
           AUTHORITY(AUTH_EPICS_ROOT)
           PROTOCOL("tls")
       }
    }

pvxsIoc checks only puts, so the ``READ`` rules in these examples take effect in servers that
check reads, such as the Channel Access server of the same IOC. That server gives every client
the method ``ca`` and the protocol ``TCP``.


Identity APIs
-------------

The following structures and functions carry the authenticated peer identity into access
security.

.. _peer_info:

Legacy ``PeerInfo`` Structure
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

pvAccessCPP servers describe a peer with ``epics::pvAccess::PeerInfo``
(``pv/security.h``). Its identity fields are:

.. code-block:: c++

    struct PeerInfo {
        std::string peer;      // network address, for example "192.168.1.1:5075"
        std::string transport; // protocol, for example "pva"
        std::string authority; // authentication mechanism, for example "anonymous"
        std::string realm;     // scope of the authority, for example "mylab.gov"
        std::string account;   // user name
    };


.. _peer_credentials:

``ClientCredentials`` Structure
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The :doc:`pvxs::server::ClientCredentials </maintainer-docs/api-reference-pvxs-server-clientcredentials>`
delivered by pvxs on each connection provides the authenticated peer
identity used to build an asLib access-security check. Its
authentication-relevant fields, from its base class ``pvxs::PeerCredentials``, are:

.. code-block:: c++

    struct PeerCredentials {
        std::string peer;       // peer network address
        std::string iface;      // local interface the peer reached
        std::string method;     // "anonymous", "ca", or "x509"
        std::string authority;  // authority common names, root first (x509); empty otherwise
        std::string issuer_id;  // first 8 hexadecimal digits of the issuer's SKID (x509)
        std::string serial;     // peer certificate serial number (x509)
        std::string account;    // remote user account name
        std::string subject;    // peer certificate subject (x509)
        std::set<std::string> roles() const; // the account's groups on this host
        bool isTLS = false;     // true if the connection is over TLS (mutual or server-only)
    };

With mutual TLS, ``method`` is ``"x509"``, ``authority`` holds the common names of the
certificate authorities from the root down to the issuer, one per line, and ``isTLS`` is
``true``. In server-only TLS, ``isTLS`` is ``true`` but ``method`` is ``"ca"`` or
``"anonymous"`` and ``authority`` is empty. Over plain TCP, ``isTLS`` is ``false``.

``subject`` holds the common name, the organizational units in the order the
certificate carries them, the organization, and the country, written as key and
value pairs in the form a user access group entry takes, for example
``CN=alice,OU=staff,OU=beamline,O='Acme, Inc.',C=US``. A value containing a
comma, an equals sign, a space, or a tab is wrapped in single quotes. A value
containing a single quote has no defined escape, so such a subject is left
empty. When the subject names more than the common name, pvxs offers it to
access security as a further identity beside the bare common name, which is
how the subject entries described in `UAG Subject Entries`_ are matched.


Enhanced Client Management
^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: c

   long epicsStdCall asAddClientIdentity(
        ASCLIENTPVT *pasClientPvt, ASMEMBERPVT asMemberPvt, int asl,
        ASIDENTITY identity);

   long epicsStdCall asChangeClientIdentity(
        ASCLIENTPVT asClientPvt, int asl,
        ASIDENTITY identity);

pvxsIoc calls ``asAddClientIdentity()`` once for each identity string of a client: the account,
the subject when it names more than the common name, and ``role/<group>`` for each of the
account's groups on the IOC host. It allows a put when any of them has write access.

Enhanced Auditing
^^^^^^^^^^^^^^^^^^

.. code-block:: c

   void * epicsStdCall asTrapWriteBeforeWithIdentityData(
        ASIDENTITY identity,
        struct dbChannel *addr, int dbrType, int no_elements, void *data);

A listener registered with ``asTrapWriteRegisterListener()`` receives the method, authority,
and protocol in its ``asTrapWriteMessage``.

.. _identity_structure:

Identity Structure for APIs
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The ``ASIDENTITY`` structure (``struct asIdentity``, also named ``ASGIDENTITY``) carries the
peer identity to ``asAddClientIdentity()``, ``asChangeClientIdentity()``, and
``asTrapWriteBeforeWithIdentityData()``:

.. code-block:: c

   enum AsProtocol {
       AS_PROTOCOL_NOT_SET = -1,  /* a rule without PROTOCOL */
       AS_PROTOCOL_TCP     =  0,  /* unencrypted plain-TCP connection */
       AS_PROTOCOL_TLS     =  1   /* TLS, server-only or mutual */
   };

   typedef struct asIdentity {
       const char      *user;      /* identity string, such as the account name */
       char            *host;      /* client host; pvxs passes the peer's IP address */
       const char      *method;    /* "anonymous", "ca", or "x509" */
       const char      *authority; /* authority common names, root first (x509) */
       enum AsProtocol  protocol;  /* AS_PROTOCOL_TCP or AS_PROTOCOL_TLS */
   } ASGIDENTITY;
