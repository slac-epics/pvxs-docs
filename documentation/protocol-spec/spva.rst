.. _spva_protocol_spec:

================================================
Secure PVAccess (SPVA) Protocol Specification
================================================

:Status: Draft
:Protocol version: none of its own; PVAccess carried in TLS 1.3 (Section 16)
:Default TLS port: 5076 (TCP)
:Default PVACMS ports: 5075 (TCP) and 5076 (TLS), the pvxs server defaults

.. note::

   This document specifies Secure PVAccess as pvxs, pvxs-cms, and Phoebus
   implement it (Section 19.2). Where the implementations differ, the text
   says which one it describes.

   Secure PVAccess adds TLS 1.3 transport, X.509 certificate
   authentication, certificate status monitoring, and certificate issuance
   to PVAccess. The PVAccess specification (:doc:`/protocol-spec/pva`)
   covers everything else. The cryptographic protocols are referenced where
   they are used, chiefly :rfc:`8446` (TLS 1.3), :rfc:`5280` (X.509
   certificates), and :rfc:`6960` (Online Certificate Status Protocol).

Abstract
========

Secure PVAccess runs PVAccess over TLS 1.3. Servers authenticate with X.509
certificates, and so do clients that hold one. PVACMS, the certificate
management service in pvxs-cms, issues certificates and publishes the status
of each one as a PV that endpoints monitor, so that endpoints stop trusting a
certificate that is revoked or has expired. The EPICS access security file can
match the certificate identity of a peer. PVAccess messages, data types,
search, and beacons are unchanged.

Status of this document
=======================

This document describes what Secure PVAccess adds to PVAccess. Where it is
silent on a wire-format detail, the PVAccess specification applies.

It describes pvxs (repository ``slac-epics/pvxs-tls``), pvxs-cms, and
Phoebus. The programmer's reference describes the pvxs and pvxs-cms
programming interfaces: :doc:`/programmers-ref/spva-tls`,
:doc:`/programmers-ref/spva-authentication`,
:doc:`/programmers-ref/spva-authorization`, and
:doc:`/programmers-ref/cert-management`.

Conventions used in this document
=================================

The key words "MUST", "MUST NOT", "REQUIRED", "SHALL", "SHALL NOT",
"SHOULD", "SHOULD NOT", "RECOMMENDED", "MAY", and "OPTIONAL" in this
document are to be interpreted as described in :rfc:`2119` and
:rfc:`8174`. This document uses them only for behavior that pvxs,
pvxs-cms, and Phoebus follow, or that another implementation needs in order
to work with them.

A PVAccess message name, such as ``CMD_SEARCH``, refers to the section of
the same name, such as "CMD_SEARCH (0x03)", in the
`protocol messages <https://docs.epics-controls.org/en/latest/pv-access/Protocol-Messages.html>`__
part of the PVAccess specification. Sizes, strings, structures, and
``Status`` are encoded as its
`data encoding <https://docs.epics-controls.org/en/latest/pv-access/Protocol-Encoding.html>`__
part describes.

Structures are written in the notation that ``pvxinfo`` uses, with the
types ``int8_t``, ``int32_t``, ``int64_t``, ``uint8_t``, ``uint16_t``,
``uint64_t``, ``bool``, and ``string``, ``[]`` for an array, and
``struct "<type ID>" { ... } <name>`` for a structure. Times are seconds
since 1970-01-01 00:00:00 UTC.

Table of contents
=================

1. Introduction
2. Protocol overview
3. Transport layer
4. X.509 certificates and trust
5. Connection validation with TLS
6. Authentication
7. Certificate status monitoring
8. Certificate status values
9. Certificate creation request
10. PVACMS
11. Authorization
12. Discovery and search with TLS
13. OCSP stapling
14. Keychain reconfiguration
15. Error handling
16. Version negotiation
17. Security considerations
18. Internet Assigned Numbers Authority considerations
19. References

----

1. Introduction
===============

1.1. Purpose
------------

Secure PVAccess gives a PVAccess connection the following properties:

- **Server authentication.** The client validates the server's X.509
  certificate chain against its trust anchors.
- **Client authentication, when the client holds a certificate.** The server
  requests a client certificate and validates any it receives. A server
  configured with ``client_cert=require`` in ``EPICS_PVAS_TLS_OPTIONS``
  refuses a client that sends none.
- **Confidentiality and integrity** of all PVAccess traffic on the
  connection, through TLS 1.3 record protection.
- **Identity for authorization.** The CN of a verified client certificate
  becomes the account that access security rules match, with the method
  ``x509`` (Section 11).
- **Certificate status.** Endpoints monitor the status that PVACMS publishes
  for a certificate (Sections 7 and 8). A pvxs endpoint closes the
  affected TLS connections when its own certificate or its peer's is
  revoked or expires.
  A Phoebus server treats a client whose certificate is not ``VALID`` as
  anonymous.

Secure PVAccess does not change PVAccess messages, data types, or beacons.
An endpoint runs PVAccess inside the TLS record layer and uses the
authentication method ``x509`` in ``CMD_CONNECTION_VALIDATION``.

1.2. Design
-----------

- **PVAccess unchanged.** Every PVAccess message works inside TLS without
  modification.
- **TLS chosen per channel.** A server accepts plain TCP and TLS
  connections side by side. A client that can use TLS lists it in its
  searches, and each search reply tells the client which transport to use
  for that channel (Section 12).
- **Any X.509 certificate authority.** pvxs accepts a certificate from any
  certificate authority that chains to a trust anchor in its keychain. A
  certificate without the status extension works without status monitoring
  (Section 4.3).
- **Certificate issuance.** PVACMS issues certificates to clients and
  servers that do not yet have one. A certificate creation request carries
  the proof of an authenticator: a Kerberos token, a signature made after a
  Lightweight Directory Access Protocol (LDAP) bind, or nothing, in which
  case an administrator approves the request unless PVACMS waives approval
  (Sections 6.2 and 9).

1.3. Scope
----------

This specification covers:

- the TLS 1.3 profile (Section 3);
- the X.509 certificate profile, the PKCS#12 keychain layout, and the
  Secure PVAccess certificate extensions (Section 4);
- the additions to connection validation and authentication (Sections 5
  and 6);
- certificate status: the status PVs, their structure, the signed
  responses, the status values, and their effect on connections (Sections 7
  and 8);
- the certificate creation request and the PVs that PVACMS serves
  (Sections 9 and 10);
- the peer credentials available for authorization (Section 11);
- search with TLS, OCSP stapling, and keychain reconfiguration (Sections 12
  to 14).

It does not cover:

- the PVAccess wire format and operations (:doc:`/protocol-spec/pva`);
- the pvxs and pvxs-cms programming interfaces
  (:doc:`/programmers-ref/index`);
- deploying and running PVACMS (:doc:`/user-manual/pvacms`);
- site policy for certificate authorities and names.

1.4. Terminology
----------------

PVACMS
   The PVAccess Certificate Management Service in pvxs-cms. It is a
   PVAccess server that issues certificates, publishes the status of each
   certificate it issues, and accepts the decisions of administrators
   (Section 10).

Authenticator
   The means by which a requester proves its identity to PVACMS to obtain a
   certificate. The pvxs-cms tools ``authnstd``, ``authnkrb``, and
   ``authnldap`` implement the authenticator types ``std`` (administrator
   approval), ``krb`` (Kerberos), and ``ldap`` (LDAP bind and key
   signature).

Certificate creation request
   The structure that a requester sends to PVACMS to obtain a certificate
   (Section 9). It carries the public key, the requested subject, the
   authenticator type, and the authenticator's proof.

Status PV
   The PV that PVACMS publishes for one certificate, named
   ``<prefix>:STATUS:<issuer>:<serial>`` (Section 7).

Status
   One of ``UNKNOWN``, ``VALID``, ``PENDING``, ``PENDING_APPROVAL``,
   ``PENDING_RENEWAL``, ``EXPIRED``, ``REVOKED``, ``AUTHORITY_REVOKED``, and
   ``AUTHORITY_EXPIRED`` (Section 8.1). Each status falls into one of the
   status classes ``GOOD``, ``UNKNOWN``, and ``BAD`` (Section 8.3).

Trust anchor
   A certificate authority certificate in an endpoint's keychain to which
   the endpoint validates peer certificate chains (Section 4.6).

Keychain
   A PKCS#12 file that holds an endpoint's private key, its certificate,
   the certificate authority chain, and its trust anchors (Section 4.1.1).
   A client names it in ``EPICS_PVA_TLS_KEYCHAIN`` and a server in
   ``EPICS_PVAS_TLS_KEYCHAIN``, optionally followed by ``;`` and the
   password. When the variable is not defined, pvxs and Phoebus use
   ``${XDG_CONFIG_HOME}/pva/1.5/client.p12`` for a client and
   ``${XDG_CONFIG_HOME}/pva/1.5/server.p12`` for a server, if the file
   exists. A pvxs server whose variable is not defined uses
   ``EPICS_PVA_TLS_KEYCHAIN`` instead, if that is defined. A Phoebus client
   whose variable is empty or not defined uses the server keychain instead,
   if there is one.

----

2. Protocol overview
====================

2.1. Layering
-------------

Secure PVAccess puts a TLS 1.3 record layer between PVAccess and TCP:

::

    +-------------------+ +-------------------+
    |   PVA Search /    | |   PVA Operations  |
    |   Beacon          | |   on a Channel    |
    +-------------------+ +-------------------+
    |        UDP        | |        TLS 1.3    |
    +-------------------+ +-------------------+
                          |        TCP        |
                          +-------------------+
    |               IPv4 / IPv6                |
    +------------------------------------------+

Search and beacon messages stay plain UDP. A client that can use TLS lists
``tls`` beside ``tcp`` in the protocols of its ``CMD_SEARCH``, and a server
that answers with TLS names ``tls`` in its ``CMD_SEARCH_RESPONSE``
(Section 12). pvxs beacons always name ``tcp``.

Inside the TLS record layer, the byte stream is the PVAccess TCP byte
stream, with no additional framing.

2.2. A typical exchange
-----------------------

A pvxs client connects to a pvxs server and reads a PV as follows:

1. The client sends ``CMD_SEARCH`` listing the protocols ``tls`` and
   ``tcp``.
2. The server sends ``CMD_SEARCH_RESPONSE`` with the protocol ``tls`` and
   its TLS port, 5076 by default.
3. The client opens a TCP connection to that address and port.
4. The client starts the TLS 1.3 handshake. Its ClientHello offers the
   Application-Layer Protocol Negotiation identifier ``pva/1``
   (Section 3.7) and, unless stapling is turned off, the ``status_request``
   extension (Section 13). It carries no ``server_name`` extension
   (Section 3.4).
5. The server sends its certificate chain and, when it holds a current
   status for its own certificate, staples the signed OCSP response
   (Section 13.1).
6. The server requests a client certificate.
7. The client sends its certificate chain, if it holds a certificate.
8. Each side validates the other's chain against its trust anchors
   (Section 4.6). A failure ends the handshake.
9. After the handshake, each side subscribes to the status PV named in the
   other's certificate, when the certificate carries the status extension
   (Section 7.4).
10. The server sends ``CMD_CONNECTION_VALIDATION`` listing ``anonymous``,
    ``ca``, and ``x509``. The client selects ``x509`` (Section 5.2).
11. The server sends ``CMD_CONNECTION_VALIDATED`` once the client's
    certificate status is ``GOOD``. The client creates its channels with
    ``CMD_CREATE_CHANNEL`` once its own certificate status and the server's
    are ``GOOD``, and PVAccess continues as usual.
12. For the life of the connection, a change in either certificate's status
    class takes effect as Section 8.3 describes.

2.3. What Secure PVAccess adds
------------------------------

- Authentication of the server, and of the client when it holds a
  certificate.
- Encryption and integrity protection of all traffic on the connection.
- Certificate status monitoring that acts on established connections.
- Certificate issuance and renewal through RPCs to PVACMS.
- A certificate identity for access security: the method ``x509``, the
  account taken from the CN, and the names of the certificate authorities
  that vouch for it.

2.4. What Secure PVAccess does not change
-----------------------------------------

- Beacon and search formats, command codes, subcommands, the type system,
  request identifiers, and segmentation.
- The default UDP port, 5076.
- PV names: a server serves the same PVs over TLS as over plain TCP.

----

3. Transport layer
==================

3.1. TLS version
----------------

Endpoints MUST use TLS 1.3 (:rfc:`8446`). pvxs sets TLS 1.3 as its minimum
version and Phoebus enables only TLS 1.3, so neither accepts an earlier
version.

3.2. Ports
----------

A server listens for TLS on TCP port 5076 by default, beside its plain TCP
port 5075. pvxs servers take the TLS port from ``EPICS_PVAS_TLS_PORT`` or
``EPICS_PVA_TLS_PORT``, and Phoebus servers from ``EPICS_PVAS_TLS_PORT``.
The TLS port shares its number with the default UDP search port; TCP and
UDP port numbers are separate. A client takes the TLS port of a server from
the server's search reply.

A pvxs server with ``EPICS_PVAS_TLS_PORT=NO`` has no TLS listener, and one
with ``EPICS_PVAS_SERVER_PORT=NO`` has no plain TCP listener
(Section 12.3).

3.3. Cipher suites, groups, and signature algorithms
----------------------------------------------------

Neither pvxs nor Phoebus configures TLS 1.3 cipher suites, key exchange
groups, or signature algorithms: each uses the defaults of its TLS library,
OpenSSL for pvxs and the Java runtime for Phoebus. pvxs loads the OpenSSL
configuration file that ``OPENSSL_CONF`` names, or the system default, under
the application name ``pvxs``. :rfc:`8446`, Section 9.1, lists the cipher
suites, groups, and signature algorithms that every TLS 1.3 implementation
supports.

PVACMS signs certificates with SHA-256 and the key of its certificate
authority. When PVACMS creates that key itself, the key is a 2048-bit RSA
key, so its certificates carry ``sha256WithRSAEncryption`` signatures, which
TLS 1.3 calls ``rsa_pkcs1_sha256``. An implementation MUST accept
``rsa_pkcs1_sha256`` signatures in certificates, as :rfc:`8446`, Section
9.1, requires. TLS 1.3 signs the handshake itself with an
``rsa_pss_rsae_*`` algorithm for RSA keys.

3.4. Server names
-----------------

pvxs clients do not send the Server Name Indication extension
(``server_name``), and pvxs servers ignore it. A client connects to the
address in the search reply and does not compare the server's certificate
with a host name or address. A client authenticates a server only by the
server's certificate chain to a trust anchor (Section 4.6) and, when it
monitors the server's certificate, by its status (Section 7).

3.5. Session resumption
-----------------------

A pvxs client does not resume TLS sessions: it makes a full handshake on
every connection.

3.6. Early data
---------------

Endpoints MUST NOT send TLS 1.3 early data (:rfc:`8446`, Section 2.3).
PVAccess put, RPC, and process requests change state, and early data can be
replayed. pvxs does not enable early data, and Phoebus does not use it.

3.7. Application-Layer Protocol Negotiation
-------------------------------------------

A pvxs client offers the Application-Layer Protocol Negotiation
(:rfc:`7301`) identifier ``pva/1``. A pvxs server selects ``pva/1``, and
ends the handshake with a fatal alert when a client offers identifiers that
do not include it. A client that offers no identifier is accepted. Phoebus
neither offers nor selects an identifier.

----

4. X.509 certificates and trust
===============================

4.1. Certificate format
-----------------------

Endpoints use X.509 version 3 certificates (:rfc:`5280`). Section 4.2
lists the standard extensions that PVACMS writes, and Section 4.3 the two
Secure PVAccess extensions.

4.1.1. PKCS#12 keychain profile
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Endpoints read their identity and trust anchors from a PKCS#12 keychain
file (:rfc:`7292`). pvxs reads only files with the extension ``.p12`` or
``.pfx``. pvxs-cms writes keychains with the following profile, and pvxs,
pvxs-cms, and Phoebus read them:

- The private key is in a ``pkcs8ShroudedKeyBag``.
- The endpoint's certificate, the leaf, is in a ``certBag``.
- The key bag and the leaf certificate bag carry the same ``localKeyId``
  attribute.
- The certificate authority chain follows in further ``certBag`` entries,
  in issuing order: the leaf's issuer first, then any further intermediate
  certificate authority, then the trust anchors. pvxs-cms takes the first
  chain certificate as the issuer of the leaf.
- The keychain holds at least one self-signed certificate authority
  certificate. pvxs treats every self-signed certificate in it as a trust
  anchor (Section 4.6).
- Each certificate bag without a ``localKeyId``, that is, the bag of each
  certificate authority certificate, carries the Java attribute
  ``oracle-jdk-trustedkeyusage`` (``2.16.840.1.113894.746875.1.1``) with
  the value ``anyExtendedKeyUsage``, when pvxs-cms is built with OpenSSL
  3.2 or later. Phoebus trusts a certificate authority outside the chain of
  its own certificate only when its bag carries this attribute
  (Section 4.6).

A keychain that holds only trust anchors has certificate bags and no key
bag. A pvxs client with such a keychain makes TLS connections without a
client certificate. A pvxs server needs a certificate.

pvxs-cms writes the layout that OpenSSL produces:

.. code-block:: text

   PKCS#12 file, with a password-based integrity check over its contents
   └── AuthenticatedSafe
       ├── EncryptedData, encrypted with the password
       │   ├── certBag    leaf certificate
       │   │     localKeyId   = SHA-1 digest of the leaf certificate
       │   │     friendlyName = one-line subject, such as /CN=alice/O=example.org/C=US
       │   └── certBag    one for each certificate authority, issuer of the leaf first
       │         oracle-jdk-trustedkeyusage = anyExtendedKeyUsage
       └── Data, not encrypted
           └── pkcs8ShroudedKeyBag    private key, encrypted with the password
                 localKeyId   = the same digest
                 friendlyName = the same subject

``friendlyName`` is the alias that Java tools show; Secure PVAccess gives
it no meaning.

Phoebus loads its keys and its trust anchors from the same keychain, and
passes an empty password, not ``null``, when the keychain setting names
none.

4.2. Standard extensions
------------------------

PVACMS writes these extensions on every certificate it issues:

- **Subject Key Identifier**: the SHA-1 hash of the certificate's public
  key.
- **Authority Key Identifier**: the issuer's key identifier, name, and
  serial number.
- **Basic Constraints**, **Key Usage**, and **Extended Key Usage**, by the
  certificate's usage (Section 9.3):

.. list-table::
   :widths: 25 20 25 30
   :header-rows: 1

   * - Certificate
     - Basic Constraints
     - Key Usage
     - Extended Key Usage
   * - Client (``0x01``)
     - ``CA:FALSE``
     - ``digitalSignature``
     - ``clientAuth``
   * - Server (``0x02``)
     - ``CA:FALSE``
     - ``digitalSignature``, ``keyEncipherment``
     - ``serverAuth``
   * - IOC (``0x03``)
     - ``CA:FALSE``
     - ``digitalSignature``, ``keyEncipherment``
     - ``clientAuth``, ``serverAuth``
   * - PVACMS
     - ``CA:FALSE``
     - ``digitalSignature``, ``keyEncipherment``
     - ``serverAuth``, ``clientAuth``, ``OCSPSigning``
   * - Certificate authority
     - ``CA:TRUE``, critical
     - ``cRLSign``, ``keyCertSign``
     - none

pvxs relies on some of these:

- A certificate that carries the status extension MUST carry an Authority
  Key Identifier with a key identifier: pvxs derives the certificate's
  status identifier from it (Section 7.3), and closes a connection to a
  peer whose certificate lacks it.
- The certificate of an issuing certificate authority MUST carry a Subject
  Key Identifier: pvxs reads it for the issuer identifier of a peer, and
  PVACMS reads its own to name status PVs.
- pvxs refuses to use, as its own certificate, a certificate authority
  certificate, or a certificate whose Extended Key Usage, when present,
  does not allow its role: ``clientAuth`` for a client and ``serverAuth``
  for a server.
- During the handshake, OpenSSL checks that the peer certificate allows
  server authentication, on a client, or client authentication, on a
  server.

4.3. Secure PVAccess extensions
-------------------------------

PVACMS writes two private extensions. Each is non-critical, and its value
is an ``IA5String`` that holds a PV name, encoded with the Distinguished
Encoding Rules:

.. list-table::
   :widths: 22 24 54
   :header-rows: 1

   * - Name
     - Object identifier
     - Value
   * - ``SPvaCertStatusURI``
     - ``1.3.6.1.4.1.37427.1``
     - ``<prefix>:STATUS:<issuer>:<serial>``, the certificate's status PV
       (Section 7.1)
   * - ``SPvaCertConfigURI``
     - ``1.3.6.1.4.1.72473.1``
     - ``<prefix>:CONFIG:<issuer>:<skid>``, the PV of an authenticator
       daemon

``<issuer>`` is the first eight hexadecimal digits of the issuing
certificate authority's SKID, ``<serial>`` is the certificate's serial
number in decimal, padded with zeros to 20 digits, and ``<skid>`` is the
first eight hexadecimal digits of the certificate's own SKID.

**Status extension.** PVACMS writes it on every certificate except its own
server certificate, unless the creation request sets ``no_status``
(Section 9.3). PVACMS can be configured to override ``no_status`` in either
direction. Endpoints read the status PV name from this extension rather
than build it. A certificate without the extension is not monitored:
endpoints use it without status checks, and its status in PVACMS has no
effect on connections.

**Configuration extension.** PVACMS writes it when the creation request
carries a non-empty ``config_uri_base``, which the pvxs-cms authenticators
send with ``--add-config-uri`` or when they run as a daemon (``-D`` or
``--daemon``). The authenticator
daemon serves the named PV over plain TCP. Endpoints do not read this
extension when they connect.

Software that does not know these extensions can ignore them: a
certificate that carries them remains an :rfc:`5280` certificate.

4.4. Subject
------------

PVACMS writes the subject with each attribute as its own relative
distinguished name, in this order, which OpenSSL prints in its one-line
form as:

::

    /CN=<name>/OU=<unit>/O=<organization>/C=<country>

It writes one ``OU`` for each organizational unit, innermost first, and
leaves out ``O`` and ``C`` when they are empty. The pvxs-cms tool
``authnstd`` uses the logged-in user name as the CN and the host name as
the organization unless options or environment variables set them.

pvxs uses the first CN as the account of an ``x509`` peer, and builds the
peer's subject identity from its ``CN``, ``OU``, ``O``, and ``C``
attributes, ignoring any other (Section 5.3).

4.5. Subject Alternative Name
-----------------------------

Secure PVAccess does not use the Subject Alternative Name extension.
PVACMS does not write it, and pvxs ignores it.

4.6. Trust anchors and path validation
--------------------------------------

pvxs trusts every self-signed certificate in its keychain, and sends its
certificate with the chain up to its trust anchor. pvxs refuses a keychain
that holds no self-signed certificate, and the endpoint then runs without
TLS. Phoebus trusts each certificate authority in the chain of its own
certificate, and each certificate whose bag carries
``oracle-jdk-trustedkeyusage`` (Section 4.1.1).

Each side validates the peer's certificate chain to a trust anchor as
:rfc:`5280`, Section 6, describes, checking signatures and validity
periods. A failure ends the handshake. Path validation does not check
revocation: the status PVs report it, including the revocation of a
certificate authority above the peer (``AUTHORITY_REVOKED``, Section 8.1).

4.7. Validity period and certificate status
-------------------------------------------

An endpoint accepts a certificate only inside its validity period, and
then acts on the status that PVACMS publishes for it.

4.7.1. Validity period
~~~~~~~~~~~~~~~~~~~~~~

TLS path validation rejects a certificate outside its ``notBefore`` to
``notAfter`` period, whatever its status. PVACMS takes ``notBefore`` from
the creation request, and ``notAfter`` from the request or from its default
lifetime for the certificate's usage (Section 9.5). It never sets a
``notAfter`` later than that of its own certificate authority. The protocol
sets no upper limit on ``notAfter``.

4.7.2. Certificate status
~~~~~~~~~~~~~~~~~~~~~~~~~

Inside the validity period, an endpoint uses the most recent status update
for the certificate (Section 7), classified as ``GOOD``, ``UNKNOWN``, or
``BAD`` (Section 8.3). A status stays current until the ``nextUpdate`` time
of its signed OCSP response (Section 7.3). After that time, pvxs treats the
certificate as ``UNKNOWN`` until a newer update arrives, except that a
``BAD`` status stays ``BAD``. PVACMS sets ``nextUpdate`` 30 minutes after
the status by default, and republishes the status when half of that time
has passed (Section 7.5).

For example, a client receives ``VALID`` with a response that is current
for 30 minutes, and then loses contact with PVACMS. For those 30 minutes
the certificate stays ``GOOD``. After that, the client treats it as
``UNKNOWN`` until contact returns and a new update arrives. Section 8.3
gives the effect on connections.

4.8. Key algorithms
-------------------

The pvxs-cms authenticators generate 2048-bit RSA keys for requesters, and
PVACMS generates 2048-bit RSA keys for its own certificate authority and
server certificate. PVACMS signs certificates and OCSP responses with
SHA-256, and accepts a creation request for any public key type that
OpenSSL can read. pvxs and Phoebus accept the key types that their TLS
libraries support. Neither sets a minimum key size of its own.

----

5. Connection validation with TLS
=================================

5.1. Order of operations
------------------------

When a client connects to a server over TLS:

1. The client opens a TCP connection to the address and port from the
   search reply.
2. The two sides make the TLS 1.3 handshake, and each validates the
   other's certificate chain (Section 4.6). A failure ends the handshake
   with a TLS alert.
3. Inside TLS, the server sends its byte order message and
   ``CMD_CONNECTION_VALIDATION``, and the client answers (Section 5.2).

After the handshake, a pvxs endpoint subscribes to the status PV named in
the peer's certificate, when the certificate carries the status extension
(Section 7.4). A Phoebus server does the same for a client's certificate.
Status updates arrive asynchronously and take effect as Section 8.3
describes.

5.2. Authentication methods
---------------------------

On a TLS connection, a pvxs server's ``CMD_CONNECTION_VALIDATION`` lists
the methods ``anonymous``, ``ca``, and ``x509``, in that order. On a plain
TCP connection, it lists ``anonymous`` and ``ca``. A Phoebus server lists
``x509`` only when the client presented a certificate.

A pvxs client on a TLS connection selects ``x509``. A Phoebus client
selects ``x509`` when the server lists it and the client presented a
certificate with a CN in the handshake. Otherwise it selects ``ca`` when
the server lists it, and ``anonymous`` when not. After the method name, an
``x509`` client sends a null type description, the single byte ``0xFF``,
and no data: the certificate from the handshake carries the identity.

A pvxs server accepts any of the three methods and answers any other with
an error status. When the client's certificate carries the status
extension, the server sends ``CMD_CONNECTION_VALIDATED`` only after that
certificate's status is ``GOOD`` (Section 8.3). It grants or refuses
access to PVs through authorization (Section 11). A Phoebus server sends
``CMD_CONNECTION_VALIDATED`` without waiting for the status, and treats the
client as anonymous until the status is ``VALID`` (Section 8.3).

5.3. Peer identity
------------------

After the handshake, pvxs reads the peer's identity from the verified
certificate chain:

- the account: the first CN in the subject of the peer certificate;
- the authority: the CN of each certificate authority in the verified
  chain, from the root down to the issuer, separated by newlines;
- the subject: the peer's ``CN``, ``OU``, ``O``, and ``C`` attributes,
  written as key and value pairs, for example
  ``CN=alice,OU=staff,OU=beamline,O='Acme, Inc.',C=US``, with a value in
  single quotes when it contains a comma, an equals sign, a space, or a
  tab;
- the issuer identifier and serial number, which pvxs uses in logs.

A pvxs server records a client that selects ``x509`` but presented no
certificate with a CN as ``anonymous``. Section 11.1 describes how these
values reach access security.

----

6. Authentication
=================

6.1. The x509 method
--------------------

Secure PVAccess adds one authentication method, ``x509``, in which the
client certificate from the TLS handshake identifies the client. The
methods ``anonymous`` and ``ca`` remain available on TLS connections.

Secure PVAccess does not use ``CMD_AUTHNZ``. pvxs ignores it when it
receives one.

6.2. Certificate issuance authenticators
----------------------------------------

Before an endpoint can use ``x509``, PVACMS issues its certificate in
answer to a certificate creation request (Section 9). The request's
``type`` selects an authenticator, and its ``verifier`` structure carries
that authenticator's proof:

- ``std`` (``authnstd``): no proof, and ``verifier`` is empty. PVACMS
  issues the certificate as ``PENDING_APPROVAL`` unless its settings waive
  approval for the certificate's usage, or the certificate for the same
  subject whose status PVACMS last changed or republished was approved
  (Section 9.5). An administrator approves the request with a put to the
  certificate's status PV (Section 10.3). The reply carries a request
  identifier that the requester passes to the administrator (Section 9.4).
- ``krb`` (``authnkrb``): Kerberos. ``verifier.token`` holds the context
  token that ``gss_init_sec_context`` produces for the PVACMS service
  principal, ``pvacms/cluster@<realm>`` by default. ``verifier.mic`` holds
  the message integrity code that ``gss_get_mic`` computes over the
  ``pub_key`` text. PVACMS accepts the token with its keytab
  (``gss_accept_sec_context``), checks that the Kerberos principal is
  ``<name>@<organization>`` from the request and that the request names no
  organizational unit and no country, and verifies the integrity code.
- ``ldap`` (``authnldap``): LDAP. Before it sends the request, the
  authenticator binds to the LDAP server as
  ``uid=<name>,ou=People,dc=...``, where the ``dc`` components come from
  ``organization``, and writes its public key to that entry's
  ``epicsPublicKey`` attribute. The directory must let users write that
  attribute. ``verifier.signature`` holds a base64 SHA-256 signature, made
  with the requester's private key, over the request text (Section 9.3).
  PVACMS reads ``epicsPublicKey`` from the same entry with an anonymous
  bind and verifies the signature.

These proofs are fields of the creation request, not separate Secure
PVAccess messages.

----

7. Certificate status monitoring
================================

7.1. Status PV names
--------------------

PVACMS publishes one status PV for each certificate it issues, named:

::

    <prefix>:STATUS:<issuer>:<serial>

where:

- ``<prefix>`` is PVACMS's PV prefix, ``CERT`` by default. PVACMS takes it
  from ``--cert-pv-prefix``, ``EPICS_PVAS_CERT_PV_PREFIX``, or
  ``EPICS_PVA_CERT_PV_PREFIX``.
- ``<issuer>`` is the first eight hexadecimal digits, in lowercase, of the
  SKID of the issuing certificate authority. This truncated form names an
  issuer but does not identify it securely (Section 17.5).
- ``<serial>`` is the certificate's serial number in decimal, padded with
  zeros to 20 digits.

Endpoints take the name from the certificate's status extension
(Section 4.3).

7.2. Status PV structure
------------------------

A status PV has this structure, as ``pvxinfo`` prints it:

.. code-block:: text

   struct "epics:nt/NTEnum:1.0" {
       struct "enum_t" {
           int32_t index
           string[] choices
       } value
       struct "alarm_t" {
           int32_t severity
           int32_t status
           string message
       } alarm
       struct "time_t" {
           int64_t secondsPastEpoch
           int32_t nanoseconds
           int32_t userTag
       } timeStamp
       struct {
           string description
       } display
       uint64_t serial
       string state
       uint64_t renew_by
       bool renewal_due
       struct "epics:nt/NTEnum:1.0" {
           struct "enum_t" {
               int32_t index
               string[] choices
           } value
           struct "alarm_t" {
               int32_t severity
               int32_t status
               string message
           } alarm
           struct "time_t" {
               int64_t secondsPastEpoch
               int32_t nanoseconds
               int32_t userTag
           } timeStamp
           struct {
               string description
           } display
       } ocsp_status
       string ocsp_state
       string ocsp_status_date
       string ocsp_certified_until
       string ocsp_revocation_date
       uint8_t[] ocsp_response
   }

PVACMS sets these fields:

- ``value``: the status. ``value.choices`` lists the nine statuses in the
  order of Section 8.1, so that ``value.index`` is the status's number.
- ``timeStamp``: the time of the update.
- ``serial``: the certificate's serial number.
- ``state``: the name of the status.
- ``renew_by``: the time by which the holder must renew the certificate.
  For a certificate without an earlier renew-by time, it equals
  ``notAfter``.
- ``renewal_due``: true when PVACMS asks the holder to renew.
- ``ocsp_status``: the certificate status in the signed response, with the
  choices ``OCSP_CERTSTATUS_GOOD``, ``OCSP_CERTSTATUS_REVOKED``, and
  ``OCSP_CERTSTATUS_UNKNOWN`` (indexes 0 to 2). ``ocsp_state`` holds its
  name.
- ``ocsp_status_date``, ``ocsp_certified_until``, and
  ``ocsp_revocation_date``: the response's ``thisUpdate``, ``nextUpdate``,
  and revocation time, as text such as ``2026-08-01 10:31:21 UTC``. The
  signature does not cover them; they are for display.
- ``ocsp_response``: the signed OCSP response (Section 7.3).

pvxs reads ``value.index`` and ``ocsp_response``. Phoebus reads the status
name from ``value`` and ``ocsp_response``.

7.3. Signed status responses
----------------------------

``ocsp_response`` holds an OCSP response (:rfc:`6960`), encoded with the
Distinguished Encoding Rules, with the response status ``successful``. The
issuing certificate authority signs it with SHA-256, and the response
carries the certificate authority's certificate and chain. It holds one
``SingleResponse``:

- ``certID``: SHA-1 hashes of the issuer's name and public key, and the
  certificate's serial number.
- ``certStatus``: ``good`` for ``VALID``; ``revoked``, with the revocation
  time, for ``REVOKED`` and ``AUTHORITY_REVOKED``; ``unknown`` for every
  other status.
- ``thisUpdate``: the time of the status.
- ``nextUpdate``: ``thisUpdate`` plus PVACMS's status validity period,
  ``EPICS_PVACMS_CERT_STATUS_VALIDITY_MINS``, 30 minutes by default.

A pvxs endpoint checks that the response:

- verifies against the endpoint's trust anchors;
- contains a ``SingleResponse`` whose issuer key hash begins with the same
  eight hexadecimal digits as the certificate's Authority Key Identifier,
  and whose serial number is the certificate's. The two agree when the
  issuer's key identifier is the SHA-1 hash of its public key, as PVACMS
  writes it;
- is current: the time lies between ``thisUpdate`` and ``nextUpdate``,
  with five minutes of allowed clock difference or, for a response without
  ``nextUpdate``, ``thisUpdate`` is at most 30 minutes old;
- agrees with ``value.index`` as the list above maps them.

pvxs ignores an update whose response fails a check, and keeps the status
it had. A Phoebus server checks that the response's signature verifies
with the public key of a certificate in its keychains, that a
``SingleResponse`` matches the certificate's issuer name, its whole
Authority Key Identifier, and its serial number, and that ``thisUpdate``
is not in the future and ``nextUpdate``, when present, has not passed. It
allows no clock difference.

7.4. Subscriptions
------------------

A pvxs endpoint subscribes with ``CMD_MONITOR``:

- to the status of its own certificate, when it loads its keychain;
- to the status of each peer certificate, after the TLS handshake.

It subscribes only to a certificate that carries the status extension,
and it subscribes over plain TCP through a separate client context. Within
one client or server, it keeps one subscription for each peer certificate
serial number, shared by the connections that present that certificate,
and ends it when the last of those connections closes.

If the status extension of a peer certificate cannot be decoded, or its
Authority Key Identifier or serial number cannot be read, pvxs closes the
connection. If its own certificate has either problem, pvxs stops using
TLS.

With ``no_revocation_check`` in ``EPICS_PVA_TLS_OPTIONS`` or
``EPICS_PVAS_TLS_OPTIONS``, a pvxs endpoint makes no subscriptions: it
treats its own certificate as ``GOOD`` and does not monitor its peers.

A Phoebus server subscribes to the status of each client certificate that
carries the status extension, with one subscription for each status PV in
the process. It subscribes through a client that lists ``tls`` in its
searches when the process is configured with a client keychain
(Section 12.1). A Phoebus client does not monitor certificate status.

7.5. Freshness
--------------

A status is current until the ``nextUpdate`` time of its response. pvxs
sets a timer for that time. If the timer expires before a newer update
arrives, the certificate's status class becomes ``UNKNOWN``, unless it is
``BAD`` (Section 8.3). While a peer's status is ``GOOD``, pvxs ignores an
update in the class ``UNKNOWN`` for that peer, so the peer's status becomes
``UNKNOWN`` only when its ``GOOD`` response stops being current.

A Phoebus server checks the validity times of a response only when the
update arrives, and sets no timer. The status it holds for a client
certificate becomes ``UNKNOWN`` when it loses its connection to the status
PV.

PVACMS posts a status update:

- when a client first connects to the status PV;
- when a status changes: on approval, denial, revocation, renewal, and the
  time-driven changes of Section 8.2;
- for each certificate inside its validity period, when half of the status
  validity period has passed since PVACMS last changed or republished its
  status, so that subscribers receive a new response before the old one
  stops being current;
- when the status of a certificate authority above the certificates
  changes.

----

8. Certificate status values
============================

8.1. Status values
------------------

.. list-table::
   :widths: 8 25 67
   :header-rows: 1

   * - Index
     - Status
     - Meaning
   * - 0
     - ``UNKNOWN``
     - PVACMS cannot determine the status, for example of a certificate
       authority above the certificate. pvxs also uses it for a
       certificate whose status it has not received.
   * - 1
     - ``VALID``
     - Issued, approved, inside its validity period, and not revoked.
   * - 2
     - ``PENDING``
     - Issued and approved, before ``notBefore``.
   * - 3
     - ``PENDING_APPROVAL``
     - Waiting for an administrator to approve or deny it.
   * - 4
     - ``PENDING_RENEWAL``
     - Past its renew-by time and not yet renewed.
   * - 5
     - ``EXPIRED``
     - Past ``notAfter``.
   * - 6
     - ``REVOKED``
     - Revoked by an administrator or by its holder, or denied by an
       administrator.
   * - 7
     - ``AUTHORITY_REVOKED``
     - A certificate authority above the certificate is revoked.
   * - 8
     - ``AUTHORITY_EXPIRED``
     - A certificate authority above the certificate has expired. pvxs does
       not know this value.

PVACMS reports ``AUTHORITY_REVOKED`` and ``AUTHORITY_EXPIRED`` in place of
a certificate's own status, unless that status is ``REVOKED`` or
``EXPIRED``.

8.2. Transitions
----------------

When PVACMS issues a certificate, it sets the first status:

- ``PENDING_APPROVAL`` for a ``std`` request that needs approval
  (Section 9.5);
- otherwise ``PENDING`` before ``notBefore``, ``EXPIRED`` from
  ``notAfter``, and ``VALID`` in between.

PVACMS then changes the status as follows:

.. list-table::
   :widths: 30 30 40
   :header-rows: 1

   * - From
     - To
     - When
   * - ``PENDING_APPROVAL``
     - ``PENDING``, ``VALID``, ``PENDING_RENEWAL``, or ``EXPIRED``, by the
       time of approval
     - An administrator approves it (Section 10.3).
   * - ``PENDING_APPROVAL``
     - ``REVOKED``
     - An administrator denies it.
   * - ``PENDING``
     - ``VALID``
     - ``notBefore`` passes.
   * - ``VALID``
     - ``PENDING_RENEWAL``
     - Its renew-by time passes, for a certificate whose renew-by time is
       before ``notAfter``.
   * - ``PENDING_RENEWAL``
     - ``VALID``
     - The holder renews it (Section 9.4).
   * - ``VALID``, ``PENDING``, ``PENDING_APPROVAL``, or
       ``PENDING_RENEWAL``
     - ``EXPIRED``
     - ``notAfter`` passes.
   * - ``VALID``, ``PENDING``, ``PENDING_APPROVAL``, or ``PENDING_RENEWAL``
     - ``REVOKED``
     - An administrator, or the holder, revokes it (Section 10.3).

``REVOKED`` and ``EXPIRED`` are final.

8.3. Status classes and their effect on connections
---------------------------------------------------

Each status falls into a status class:

.. list-table::
   :widths: 50 50
   :header-rows: 1

   * - Status
     - Class
   * - ``VALID``
     - ``GOOD``
   * - ``UNKNOWN``, ``PENDING``, ``PENDING_APPROVAL``, ``PENDING_RENEWAL``
     - ``UNKNOWN``
   * - ``REVOKED``, ``EXPIRED``, ``AUTHORITY_REVOKED``
     - ``BAD``
   * - ``AUTHORITY_EXPIRED``
     - ``BAD``. pvxs, which does not know this value, treats it as
       ``UNKNOWN``.

A status whose response is not current (Section 7.5) is in the class
``UNKNOWN``, unless it is in the class ``BAD``. The class ``UNKNOWN`` has
no timeout: an endpoint waits until a ``GOOD`` or ``BAD`` status arrives.

A pvxs endpoint acts on the class of its own certificate and of its
peer's:

.. list-table::
   :widths: 14 43 43
   :header-rows: 1

   * - Class
     - Own certificate
     - Peer certificate
   * - ``GOOD``
     - TLS is ready. A client creates channels on its TLS connections.
     - A client creates channels on the connection. A server sends
       ``CMD_CONNECTION_VALIDATED``.
   * - ``UNKNOWN``
     - A client still lists ``tls`` in its searches and still connects over
       TLS, but creates no channels on a TLS connection that it opens until
       its own status is ``GOOD``. Its existing connections continue. A
       server keeps accepting TLS connections and answering ``tls``
       searches.
     - Before the connection is admitted, the endpoint waits: a client
       creates no channels, and a server does not send
       ``CMD_CONNECTION_VALIDATED``. After admission, the connection stays
       open and existing channels continue, but a client creates no further
       channels on it until the status is ``GOOD``.
   * - ``BAD``
     - The endpoint stops using TLS: it closes all its TLS connections, a
       server stops its TLS listener, searches list only ``tcp``, and a
       server replies only ``tcp``. The endpoint uses TLS again only after
       it is reconfigured with a new keychain (Section 14).
     - The endpoint closes the connection, before or after admission. A
       client's channels return to searching.

With ``no_own_cert_status_check`` in ``EPICS_PVA_TLS_OPTIONS``, a pvxs
client that has a ``pvas://`` name server (Section 12.4) creates channels
on its TLS connections without waiting for the status of its own
certificate.

A Phoebus server treats a client whose certificate status is not ``VALID``
as anonymous in access decisions, and sends ``CMD_ACL_CHANGE`` with the
client's recomputed write permission for each of its channels
(Section 11.2). It does not close the connection.

----

9. Certificate creation request
===============================

9.1. Establishing the issuing authority
---------------------------------------

A requester sends its first certificate creation request before it holds a
certificate, so the exchange cannot authenticate PVACMS, and PVACMS returns
the certificate authority in the reply. An adversary able to answer the
request could substitute its own authority and so compromise every later
operation.

An endpoint therefore MUST decide, before it sends the request, which
certificate authority it requires, and MUST reject a reply that carries any
other. The pvxs-cms authenticators decide as follows:

- If an issuer identifier is supplied, with ``--issuer`` or
  ``EPICS_PVA_AUTH_ISSUER``, and it matches a certificate authority that
  the keychain already holds, the endpoint requires that authority.
- If an issuer identifier is supplied that matches no authority in the
  keychain, the identifier MUST be the whole 40-digit SKID. The endpoint
  requires that authority, and adds its root to the keychain's trust
  anchors beside those already held.
- If no identifier is supplied, the endpoint requires the authority that
  the keychain already holds: the issuer of its certificate or, in a
  keychain without a certificate, its first trust anchor.
- With neither an identifier nor an authority in the keychain, the endpoint
  MUST refuse to send the request.

The comparison runs over as many digits as were supplied, ignores case, and
ignores the separators ``:``, ``-``, space, and tab. At least eight digits
are needed. An identifier of eight digits, the length used in PV names
(Section 7.1), constrains only 32 bits, which does not identify an
authority (Section 17.5).

The endpoint MUST compute the identifier of the authority in the reply from
its public key, as :rfc:`5280`, Section 4.2.1.2, method (1), describes, and
MUST NOT read it from the certificate's ``id-ce-subjectKeyIdentifier``
extension. Whoever issued that certificate wrote that extension and could
have written any value; an identifier computed from the key forces a
substitute authority to find a matching key rather than claim a match.

9.2. Trust anchor retrieval
---------------------------

An endpoint can obtain a certificate authority without requesting a
certificate of its own, so that it establishes trust once and verifies
later replies against the pinned authority. It sends a creation request
whose ``pub_key`` is empty, and PVACMS replies with its certificate
authority's certificate, followed by the chain above it, in ``cert``.

The requirements of Section 9.1 apply. ``authnstd --trust-anchor``
requires an issuer identifier and exits with status 14 without one. The
identifier MUST be the whole SKID unless the keychain already holds that
authority. The endpoint verifies that the identifier of the delivered
authority, computed from its public key, matches. It then writes the root
of each named authority as the keychain's trust anchors, and keeps any
identity that the keychain holds.

9.3. Request structure
----------------------

A requester sends the request as an RPC (``CMD_RPC``) to
``<prefix>:CREATE``, or to ``<prefix>:CREATE:<issuer>`` to address the
PVACMS of one issuer, with ``<issuer>`` as in Section 7.1. When several
PVACMS instances on one network answer the unqualified name, the client
uses the first reply, which can come from an unintended issuer. A requester
that needs a particular issuer SHOULD use the qualified name.

The RPC argument is an ``epics:nt/NTURI:1.0`` whose ``path`` is the PV
name and whose ``query`` is the request:

.. code-block:: text

   struct "epics:nt/NTURI:1.0" {
       string scheme
       string authority
       string path
       struct {
           string type
           string name
           string country
           string organization
           string organization_unit
           string[] organization_units
           uint16_t usage
           uint64_t not_before
           uint64_t not_after
           string pub_key
           string config_uri_base
           bool no_status
           struct {
               ...
           } verifier
       } query
   }

The fields of ``query`` are:

- ``type``: the authenticator type, ``std``, ``krb``, or ``ldap``. PVACMS
  refuses a type it does not know.
- ``name``: the CN.
- ``country``: the two-letter country code, ``C``.
- ``organization``: ``O``.
- ``organization_unit``: the innermost organizational unit, or empty.
- ``organization_units``: every organizational unit, innermost first. When
  it is present, its first entry MUST equal ``organization_unit``, or
  PVACMS refuses the request.
- ``usage``: ``0x01`` for a client, ``0x02`` for a server, or ``0x03``
  for an IOC, which is both. PVACMS uses other values only for the
  certificates it makes for itself.
- ``not_before``, ``not_after``: the requested validity period.
  ``not_after`` 0 asks for PVACMS's default lifetime (Section 9.5).
- ``pub_key``: the requester's public key as Privacy-Enhanced Mail text,
  beginning ``-----BEGIN PUBLIC KEY-----``. An empty ``pub_key``
  requests the certificate authority instead (Section 9.2).
- ``config_uri_base``: a non-empty value asks for the configuration
  extension (Section 4.3).
- ``no_status``: true asks PVACMS to leave out the status extension
  (Section 4.3).
- ``verifier``: the authenticator's proof (Section 6.2): empty for
  ``std``; ``int8_t[] token`` and ``int8_t[] mic`` for ``krb``; ``string
  signature`` for ``ldap``.

For ``ldap``, the signed request text is the concatenation, without
separators, of ``type``, ``name``, ``country``, ``organization``, the
organizational units joined by ``;`` innermost first, ``not_before`` and
``not_after`` in decimal, ``config_uri_base``, and ``usage`` in decimal.

9.4. Reply structure
--------------------

On success, PVACMS replies with:

.. code-block:: text

   struct "epics:nt/NTEnum:1.0" {
       struct "enum_t" {
           int32_t index
           string[] choices
       } value
       struct "alarm_t" {
           int32_t severity
           int32_t status
           string message
       } alarm
       struct "time_t" {
           int64_t secondsPastEpoch
           int32_t nanoseconds
           int32_t userTag
       } timeStamp
       struct {
           string description
       } display
       string issuer
       uint64_t serial
       string state
       string cert_id
       string status_pv
       uint64_t renew_by
       uint64_t expiration
       string cert
       struct {
           uint8_t[] request_id
           uint8_t[] signature
       } authenticator
   }

- ``value.index`` and ``state``: the certificate's status, such as
  ``VALID`` or ``PENDING_APPROVAL``.
- ``issuer``: the eight-digit issuer identifier.
- ``serial``: the certificate's serial number.
- ``cert_id``: ``<issuer>:<serial>``, with the serial number padded with
  zeros to 20 digits.
- ``status_pv``: the certificate's status PV.
- ``expiration``: the certificate's ``notAfter``.
- ``renew_by``: the renew-by time, set when the certificate has one before
  ``notAfter``.
- ``cert``: the issued certificate, followed by the certificate authority
  chain, as Privacy-Enhanced Mail text.
- ``authenticator``: present only for an authenticator that adds fields.
  For a ``std`` request that waits for approval, ``request_id`` holds a
  request identifier encrypted to the requester's public key, and
  ``signature`` holds the certificate authority's signature over that
  ciphertext, the certificate identifier, and a digest of the public key.
  The requester decrypts the identifier and passes it to the
  administrator, who compares it with the identifier that PVACMS shows
  before approving.

If the request uses the key of the subject's existing certificate, and that
certificate is due for renewal or ``PENDING_RENEWAL`` with a renew-by time
before its ``notAfter``, PVACMS renews it instead of issuing a new one: the certificate keeps its serial number, its
status returns to ``VALID``, and it gets a new renew-by time. The reply
then names that certificate, and ``cert`` is empty.

9.5. Issuance policy
--------------------

PVACMS applies this policy:

- A ``std`` request waits for approval as ``PENDING_APPROVAL`` unless
  approval is waived for its usage (``EPICS_PVACMS_REQUIRE_CLIENT_APPROVAL``,
  ``EPICS_PVACMS_REQUIRE_SERVER_APPROVAL``, or
  ``EPICS_PVACMS_REQUIRE_IOC_APPROVAL``), or, of the certificates PVACMS
  issued for the same subject, the one whose status it last changed or
  republished (Section 7.5) was approved.
- PVACMS refuses a ``std`` request for a subject that already has a
  certificate in ``VALID``, ``PENDING``, ``PENDING_APPROVAL``, or
  ``PENDING_RENEWAL``, unless it renews that certificate (Section 9.4).
- A ``krb`` or ``ldap`` request is issued without approval when its proof
  verifies, and refused otherwise.
- The certificate's ``notAfter`` is the requested one, or PVACMS's default
  lifetime for the usage when the request asks for 0 or PVACMS disallows
  custom lifetimes for that usage. It is never later than the ``notAfter``
  of PVACMS's certificate authority.

:doc:`/user-manual/pvacms` describes the settings.

----

10. PVACMS
==========

10.1. PVACMS as a PVAccess server
---------------------------------

PVACMS is a PVAccess server. It serves its PVs over plain TCP and over TLS
with its own server certificate (Section 10.4). pvxs endpoints read status
PVs over plain TCP (Section 7.4). The pvxs-cms authenticators send a
creation request over TLS when the keychain already holds a certificate
authority and TLS is configured, and over plain TCP otherwise or when the
TLS attempt fails.

10.2. PV names
--------------

PVACMS serves these PVs, with the prefix ``CERT`` by default (Section 7.1):

.. list-table::
   :widths: 38 17 45
   :header-rows: 1

   * - PV name
     - Operations
     - Purpose
   * - ``<prefix>:STATUS:<issuer>:<serial>``
     - GET, MONITOR, PUT
     - The status of one certificate (Section 7). A put changes it
       (Section 10.3).
   * - ``<prefix>:CREATE``, ``<prefix>:CREATE:<issuer>``
     - RPC
     - Certificate creation requests (Section 9).
   * - ``<prefix>:LIST``, ``<prefix>:LIST:<issuer>``
     - RPC
     - One listing of certificates, as an ``epics:nt/NTTable:1.0``.
       ``query.where`` filters the rows, and ``query.view`` selects ``ALL``,
       ``PENDING_APPROVAL``, or ``EXPIRING``.
   * - ``<prefix>:LIST:ALL``, ``<prefix>:LIST:PENDING_APPROVAL``,
       ``<prefix>:LIST:EXPIRING``, and each with ``:<issuer>`` before the
       view name
     - GET, MONITOR
     - Listings of every certificate, of certificates waiting for approval,
       and of certificates that expire soon, as an
       ``epics:nt/NTTable:1.0``. Only administrators can open the
       ``PENDING_APPROVAL`` views.
   * - ``<prefix>:ISSUER``, ``<prefix>:ISSUER:<issuer>``
     - GET, MONITOR
     - The issuing certificate authority: ``issuer``, ``serial``, ``name``,
       ``org``, ``org_unit``, and ``cert``, which holds the certificate
       authority's certificate, followed by its chain, as Privacy-Enhanced
       Mail text.
   * - ``<prefix>:ROOT``, ``<prefix>:ROOT:<issuer>``
     - GET, MONITOR
     - The root certificate authority, with the same fields; ``cert`` holds
       the root certificate alone.

The names with ``:<issuer>`` address the PVACMS of one issuer. Several
PVACMS instances on one network all answer the unqualified names, and a
client uses the first reply, so a client that needs a particular issuer
SHOULD use the qualified names.

PVACMS serves ``<prefix>:STATUS:<issuer>:*`` as one wildcard PV for its own
issuer, which provides a channel for any serial number.

10.3. Approving, denying, and revoking certificates
---------------------------------------------------

An administrator changes a certificate's status with a put of the field
``state`` to its status PV:

- ``APPROVED`` approves a ``PENDING_APPROVAL`` certificate.
- ``DENIED`` denies a ``PENDING_APPROVAL`` certificate; its status becomes
  ``REVOKED``.
- ``REVOKED`` revokes a certificate that is ``VALID``, ``PENDING``,
  ``PENDING_APPROVAL``, or ``PENDING_RENEWAL``.

PVACMS ignores the case of the value, refuses any other value, and refuses
a change that the current status does not allow (Section 8.2).

An administrator is a peer that PVACMS's access security file allows to
write at access security level 1 in the access security group ``DEFAULT``.
The file that PVACMS writes when it first starts grants this to the user
access group ``CMS_ADMIN``, which holds ``admin``, when the peer uses the
method ``x509`` and its authority is PVACMS's certificate authority, which
the file names by its CN. No certificate marks its holder as an
administrator; the access security rules decide.

A peer that is not an administrator, connected over TLS with the method
``x509``, may revoke a certificate whose recorded CN equals its own
account. An administrator cannot revoke a certificate whose recorded CN
equals its own account.

10.4. PVACMS identity
---------------------

PVACMS presents its own server certificate, which its certificate
authority issues with the PVACMS extensions of Section 4.2 and the CN from
its configuration, ``PVACMS Service`` by default. That certificate carries
neither Secure PVAccess extension, so endpoints do not monitor its status.
A client authenticates PVACMS as it authenticates any server, by its chain
to a trust anchor (Section 4.6).

----

11. Authorization
=================

11.1. Peer credentials
----------------------

A pvxs server keeps these credentials for each client connection:

.. list-table::
   :widths: 18 82
   :header-rows: 1

   * - Field
     - Value
   * - ``method``
     - ``x509``, ``ca``, or ``anonymous`` (Section 5.2).
   * - ``account``
     - For ``x509``, the CN of the client certificate. For ``ca``, the user
       name that the client sent, after the last ``/``. For ``anonymous``,
       ``anonymous``.
   * - ``authority``
     - For ``x509``, the CN of each certificate authority in the verified
       chain, from the root down to the issuer, separated by newlines.
       Empty otherwise.
   * - ``subject``
     - For ``x509``, the subject identity of Section 5.3. Empty otherwise.
   * - ``peer``
     - The client's address and port, in numeric form.
   * - ``iface``
     - The local interface address of the connection, in numeric form. It
       can be a wildcard address.
   * - ``isTLS``
     - True on a TLS connection.

pvxs also keeps the issuer identifier and serial number of the client
certificate for logs, and passes neither to access security.

A pvxs IOC checks access security for each of these identities of a
client, and permits a put when the rules let any of them write:

- the account;
- for ``x509``, the subject identity, when it names more than one
  attribute;
- ``role/<group>``, for each operating system group of the account on the
  IOC's host.

With each identity, it passes the method, the authority, the host (the
peer address without the port), and the protocol, TLS or TCP.
:doc:`/programmers-ref/spva-authorization` describes the access security
file syntax that matches these values.

11.2. Access rights changes
---------------------------

The PVAccess specification lists ``CMD_ACL_CHANGE`` as a placeholder. A
Phoebus server sends it with this 5-octet payload:

.. list-table::
   :widths: 15 85
   :header-rows: 1

   * - Octets
     - Field
   * - 4
     - The client's channel identifier, an ``int32_t``.
   * - 1
     - Access rights: ``0x01`` put, ``0x02`` put-get, ``0x04`` RPC.

A Phoebus server sends it before it confirms the creation of a channel, and
again whenever the client's write permission may have changed, including
on each certificate status update for the client. It sets only the put
bit, and a Phoebus client reads only the put bit.

pvxs neither sends nor handles ``CMD_ACL_CHANGE``: a pvxs client ignores
it.

----

12. Discovery and search with TLS
=================================

12.1. Protocols in a search
---------------------------

A pvxs client lists the protocols ``tls`` and ``tcp`` in its
``CMD_SEARCH`` when its TLS configuration is usable, and only ``tcp``
otherwise. A Phoebus client lists ``tls`` and ``tcp`` when it is
configured with a client keychain (Section 1.4), and only ``tcp``
otherwise. An application can create a Phoebus client with TLS turned off;
that client lists only ``tcp`` and ignores ``tls`` replies. One list
applies to every channel in a search packet.

12.2. Search replies
--------------------

A ``CMD_SEARCH_RESPONSE`` names exactly one protocol. To a search for
channels that it serves, a pvxs server replies:

- ``tls``, with its TLS port, when the search lists ``tls`` and the server
  can accept TLS: it has loaded a certificate and has not stopped using TLS
  (Section 8.3);
- otherwise ``tcp``, with its plain TCP port, when the search lists ``tcp``
  and the server has a plain TCP listener;
- otherwise nothing.

To a server discovery request, which names no channels and asks every
server to reply, a pvxs server with a plain TCP listener replies ``tls``
when the request lists ``tls`` and the server can accept TLS, and ``tcp``
otherwise. Section 12.3 describes a server without one.

A Phoebus server replies ``tls`` when the search lists ``tls`` and the
server is configured with a keychain (Section 1.4), and ``tcp``
otherwise.

12.3. Servers without plain TCP
-------------------------------

A pvxs server with ``EPICS_PVAS_SERVER_PORT=NO`` (or ``FALSE``, ``OFF``, or
``DISABLED``) has no plain TCP listener. It answers a search for channels
that it serves only when the search lists ``tls``, and every reply it
sends, including a reply to a server discovery request, names ``tls``. Its
beacons still name ``tcp``. If its own certificate becomes ``BAD``, it
stops accepting connections.

A Phoebus server always has a plain TCP listener.

12.4. Name servers over TLS
---------------------------

A pvxs client can search through name servers that it lists in
``EPICS_PVA_NAME_SERVERS``. An entry written ``pvas://host[:port]``
connects over TLS, and an entry written ``pva://host[:port]`` or
``host[:port]`` connects over plain TCP. A Phoebus client accepts the
``pvas://host[:port]`` and ``host[:port]`` forms, and takes the default
port of a ``pvas://`` entry from ``EPICS_PVAS_TLS_PORT``.

----

13. OCSP stapling
=================

Stapling is optional. It uses the ``status_request`` extension of
:rfc:`6066`, which TLS 1.3 carries in the server's ``CertificateEntry``
(:rfc:`8446`, Section 4.4.2.1). ``no_stapling`` in
``EPICS_PVA_TLS_OPTIONS`` or ``EPICS_PVAS_TLS_OPTIONS`` turns it off for a
pvxs endpoint.

13.1. Server behavior
---------------------

When a client sends ``status_request``, a pvxs server staples the signed
response from the latest status update for its own certificate
(Section 7.3), while that response is current. It staples nothing when its
status is not current, and when stapling or status checking
(``no_revocation_check``) is turned off.

13.2. Client behavior
---------------------

A pvxs client sends ``status_request``. When the server staples a
response, the client verifies its signature, certificate identifier, and
validity times as Section 7.3 describes, and ends the handshake if a check
fails. When the server staples nothing, the handshake continues.

Whether or not a response was stapled, the client learns the server's
status from its subscription to the server's status PV (Section 7.4) for
the life of the connection.

----

14. Keychain reconfiguration
============================

A pvxs client or server can load a new keychain while it runs. It then
closes all its connections, and its peers see a disconnect. Channels then
reconnect through a new search, a new TCP connection, a full TLS handshake
with the new certificate, and a new ``CMD_CONNECTION_VALIDATION``.

Secure PVAccess has no way to change the certificate of an existing
connection.

----

15. Error handling
==================

15.1. TLS handshake failures
----------------------------

When a handshake fails, for example because chain validation fails, a
stapled response fails its checks, or the client offers no acceptable
Application-Layer Protocol Negotiation identifier, the endpoint that
detects the failure sends a TLS alert (:rfc:`8446`) and the connection
closes. A pvxs client returns the connection's channels to searching.

15.2. Status changes on a connection
------------------------------------

A change in the status class of either certificate takes effect as
Section 8.3 describes. When pvxs closes an established TLS connection, it
closes the socket without sending ``close_notify``, and it accepts a peer
that closes a connection the same way.

15.3. Certificate creation failures
-----------------------------------

PVACMS reports a failed creation request as an RPC error status with a
message for people, such as
``Failed to create certificate for <name>@<organization>: <reason>``. The
text is not part of the protocol.

----

16. Version negotiation
=======================

Secure PVAccess has no version of its own and no version negotiation of
its own. PVAccess negotiates its version as the "Protocol Versions" part
of the PVAccess specification describes: pvxs sends version 2 and Phoebus
version 3. TLS negotiates TLS 1.3 (Section 3.1). The Application-Layer
Protocol Negotiation identifier is ``pva/1`` (Section 3.7).

----

17. Security considerations
===========================

17.1. Threat model
------------------

Secure PVAccess assumes that the network can carry active attackers, that
the keys of certificate authorities and endpoints are protected, and that
authenticator credentials, such as Kerberos tickets and LDAP passwords, are
protected by their own mechanisms.

It protects against:

- eavesdropping on, and modification of, a TLS connection;
- impersonation of a server, or of a client that presents a certificate,
  by anyone who has no certificate that chains to a trust anchor;
- use of a revoked certificate against an endpoint that receives the
  revocation (Sections 7 and 8).

It does not protect against:

- compromise of an endpoint's private key, until the certificate is
  revoked and the revocation reaches its peers;
- compromise of a certificate authority, or a dishonest PVACMS operator;
- loss of contact with PVACMS. An established connection stays open while
  a certificate's status is ``UNKNOWN``, so a revocation that does not
  reach an endpoint does not close that endpoint's connections, and new
  pvxs connections wait (Section 8.3);
- denial of service against PVACMS;
- attacks on search and beacons, which stay plain UDP (Section 17.7).

17.2. Server identity
---------------------

A client does not compare a server's certificate with the server's name or
address (Section 3.4). Any certificate that chains to one of the client's
trust anchors and allows server authentication authenticates a server, so
the client trusts every server that holds such a certificate.

17.3. Early data and session resumption
---------------------------------------

Endpoints do not use early data (Section 3.6), which an attacker could
replay. pvxs clients do not resume sessions (Section 3.5).

17.4. Visibility of certificate information
-------------------------------------------

Any client can read every status PV, the ``ALL`` and ``EXPIRING`` views,
and the ``<prefix>:LIST`` RPC with any view, and so learn the subject,
status, and validity period of every certificate that PVACMS has issued.
Only the monitored ``PENDING_APPROVAL`` views and the request identifiers
are limited to administrators (Section 10.2).

17.5. Truncated issuer identifiers
----------------------------------

The ``<issuer>`` component of a status PV name (Section 7.1), and the
issuer selector of ``<prefix>:CREATE:<issuer>`` (Section 9.3), are the
first eight hexadecimal digits, that is 32 bits, of an issuer's SKID. Two
certificate authorities that share one truncated identifier are possible
and inexpensive to produce.

Producing a certificate authority with a chosen truncated identifier needs
neither the key of the authority that the identifier belongs to nor a
second preimage of the whole SKID. It is enough to generate key pairs,
keeping the private key of each, until one has an SKID that begins with
the same 32 bits. The expected work is 2^32, about 4.3 x 10^9, key
generations and digest computations. The work parallelizes without
interaction, and an attacker can do it in advance, because issuer
identifiers are published before use. Comparing the whole 160-bit SKID
raises the expected work by a factor of 2^128.

The attacker is not limited to the key algorithm that a site uses, because
the identifier is computed from the public key of whichever certificate is
presented, and the key algorithm of a certificate authority is independent
of the certificates it signs.

The truncated form names an issuer in two places, the status PV name and
the creation PV name, and neither is a security control. Selecting an
issuer with ``:<issuer>`` narrows which PVACMS answers; it does not
establish which certificate authority is on the other end, and an endpoint
still validates the path to its trust anchors (Section 4.6).

Establishing the issuing authority (Section 9.1) is the one procedure in
this specification that decides to trust a certificate authority on the
strength of an identifier. For an authority that the keychain does not
already hold, that identifier MUST be the whole SKID.

17.6. Cryptographic libraries
-----------------------------

pvxs and pvxs-cms use OpenSSL for TLS, certificates, OCSP responses,
signatures, and encryption. The ``krb`` and ``ldap`` authenticators, and
PVACMS when it verifies them, also use the system Kerberos and LDAP
libraries. Phoebus uses the Java runtime for TLS and Bouncy Castle to read
OCSP responses.

17.7. Downgrade through search
------------------------------

Search requests and replies travel over plain UDP, and a client that lists
``tls`` and ``tcp`` accepts a ``tcp`` reply (Section 12). An active
attacker can therefore suppress a server's ``tls`` reply, or forge a
``tcp`` one, and make the client use plain TCP, to that server or to
another address. pvxs and Phoebus clients have no setting that refuses a
``tcp`` reply. A pvxs server without a plain TCP listener (Section 12.3)
cannot be reached over plain TCP, but a forged ``tcp`` reply can still send
its clients to another server.

----

18. Internet Assigned Numbers Authority considerations
======================================================

- TCP port 5076, the default TLS port, is not registered with the Internet
  Assigned Numbers Authority. The Internet Assigned Numbers Authority
  registers TCP port 5075 as ``pvaccess``.
- The schemes ``pvas`` and ``pva`` that pvxs accepts in
  ``EPICS_PVA_NAME_SERVERS`` are not registered uniform resource identifier
  schemes.
- The Application-Layer Protocol Negotiation identifier ``pva/1`` is not
  registered.
- The certificate extensions use the object identifiers
  ``1.3.6.1.4.1.37427.1`` and ``1.3.6.1.4.1.72473.1`` (Section 4.3), under
  the Private Enterprise Number arc ``1.3.6.1.4.1``. Neither enterprise
  number is assigned to EPICS: the Internet Assigned Numbers Authority
  assigns 37427 to another organization and has not assigned 72473.

----

19. References
==============

19.1. Normative references
--------------------------

- **RFC 2119**: Bradner, S., "Key words for use in RFCs to Indicate
  Requirement Levels", BCP 14, :rfc:`2119`, March 1997.
- **RFC 2578**: McCloghrie, K., et al., "Structure of Management
  Information Version 2 (SMIv2)", :rfc:`2578`, April 1999. It defines the
  Private Enterprise Number arc ``1.3.6.1.4.1`` of the extension object
  identifiers in Section 4.3.
- **RFC 5280**: Cooper, D., et al., "Internet X.509 Public Key
  Infrastructure Certificate and Certificate Revocation List (CRL)
  Profile", :rfc:`5280`, May 2008.
- **RFC 6066**: Eastlake, D., "Transport Layer Security (TLS) Extensions:
  Extension Definitions", :rfc:`6066`, January 2011.
- **RFC 6960**: Santesson, S., et al., "X.509 Internet Public Key
  Infrastructure Online Certificate Status Protocol - OCSP", :rfc:`6960`,
  June 2013.
- **RFC 7292**: Moriarty, K., et al., "PKCS #12: Personal Information
  Exchange Syntax v1.1", :rfc:`7292`, July 2014.
- **RFC 7301**: Friedl, S., et al., "Transport Layer Security (TLS)
  Application-Layer Protocol Negotiation Extension", :rfc:`7301`, July
  2014.
- **RFC 8174**: Leiba, B., "Ambiguity of Uppercase vs Lowercase in RFC
  2119 Key Words", BCP 14, :rfc:`8174`, May 2017.
- **RFC 8446**: Rescorla, E., "The Transport Layer Security (TLS) Protocol
  Version 1.3", :rfc:`8446`, August 2018.
- **PVAccess specification**: :doc:`/protocol-spec/pva`.

19.2. Informative references
----------------------------

- **Channel Access specification**: :doc:`/protocol-spec/ca`.
- **pvxs**: https://github.com/slac-epics/pvxs-tls, in particular
  ``src/openssl.cpp``, ``src/certstatus.cpp``, and ``src/config.cpp``, and
  the TLS fields of
  :doc:`pvxs::impl::ConfigCommon </maintainer-docs/api-reference-pvxs-configcommon>`.
- **pvxs-cms**: https://github.com/slac-epics/pvxs-cms, in particular
  ``src/common/certstatus.h`` (the status PV structure),
  ``src/common/security.h`` (the certificate creation request),
  :doc:`cms::cert::CertFactory </maintainer-docs/api-reference-pvxs-cms-certfactory>`
  (certificate issuance), and ``src/pvacms/opensslgbl.h`` (the extension
  object identifiers).
- **Phoebus**: https://github.com/ControlSystemStudio/phoebus, in
  particular the Java PVAccess implementation in ``core/pva/``.
- :doc:`/programmers-ref/spva-tls`: TLS in pvxs.
- :doc:`/programmers-ref/spva-authentication`: authentication in pvxs.
- :doc:`/programmers-ref/spva-authorization`: authorization in pvxs.
- :doc:`/programmers-ref/cert-management`: certificate management in pvxs
  and pvxs-cms.
- :doc:`/user-manual/pvacms`: deploying and running PVACMS.

----

Authors' addresses
==================

The slac-epics organization maintains this specification at
https://github.com/slac-epics/pvxs-docs. File issues and proposed
clarifications there.
